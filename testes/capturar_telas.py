#!/usr/bin/env python3
"""Captura telas do site montado e compara duas capturas, ponto a ponto (regressão visual para refatorações).

Serve para provar que uma mudança que NÃO deveria alterar o que o site mostra (mover código para módulos, reorganizar o CSS)
não alterou mesmo. Não entra no fluxo do GitHub: é uma ferramenta de quem mexe no código.

  1. Antes de mexer:   git checkout main && python site/gerar_paginas.py --saida /tmp/site_antes
                       python testes/capturar_telas.py /tmp/site_antes /tmp/fotos_antes
  2. Depois de mexer:  python site/gerar_paginas.py --saida /tmp/site_depois
                       python testes/capturar_telas.py /tmp/site_depois /tmp/fotos_depois
  3. Comparar:         python testes/capturar_telas.py --comparar /tmp/fotos_antes /tmp/fotos_depois
     Sai com código 1 se alguma tela mudou de tamanho ou de pixel. Esperado numa refatoração: 0 diferenças.

Captura 8 telas (início, assunto, projeto, deputado, deputados, em números, catálogo, sobre) em português e inglês,
nos modos claro e escuro, a 1280 px, página inteira, sem animações: 32 imagens. Os ids de assunto, projeto e deputado
saem dos próprios dados do site. Precisa de Playwright e Pillow (testes/requirements.txt).

Cuidados: compare capturas do mesmo dia (a etiqueta "Novo" depende da data); se os dados mudarem entre as duas capturas,
as telas com dados mudam; use a mesma pasta de dados nas duas (o gerador copia site/dados/).
"""
import functools
import http.server
import json
import os
import socketserver
import sys
import threading


def ler_json(caminho):
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def rotas(site):
    d = os.path.join(site, "dados")
    assunto = max(ler_json(os.path.join(d, "assuntos.json")), key=lambda a: a.get("n", 0))["slug"]
    projeto = ler_json(os.path.join(d, "projetos.json"))[0]["id"]
    deputado = ler_json(os.path.join(d, "deputados.json"))[0]["id"]
    return [("inicio", ""), ("assunto", f"#/assunto/{assunto}"), ("projeto", f"#/projeto/{projeto}"), ("deputado", f"#/deputado/{deputado}"),
            ("deputados", "#/deputados?q=ana"), ("numeros", "#/em-numeros"), ("catalogo", "#/catalogo"), ("sobre", "#/sobre")]


def capturar(site, saida):
    from playwright.sync_api import sync_playwright

    class Quieto(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    socketserver.TCPServer.allow_reuse_address = True
    servidor = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Quieto, directory=site))
    servidor.handle_error = lambda *a: None  # o navegador fecha conexões no meio; não precisa do aviso
    porta = servidor.server_address[1]
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    os.makedirs(saida, exist_ok=True)
    lista = rotas(site)
    erros_total = []
    with sync_playwright() as p:
        navegador = p.chromium.launch()
        for lang, base in (("pt", ""), ("en", "en/")):
            for tema in ("light", "dark"):
                ctx = navegador.new_context(viewport={"width": 1280, "height": 900}, device_scale_factor=1, reduced_motion="reduce")
                ctx.add_init_script("try{localStorage.setItem('tema','%s')}catch(e){}" % tema)
                pg = ctx.new_page()
                erros = []
                pg.on("console", lambda m: erros.append(m.text) if m.type == "error" else None)
                pg.on("pageerror", lambda e: erros.append(str(e)))
                for nome, rota in lista:
                    pg.goto(f"http://127.0.0.1:{porta}/{base}{rota}")
                    if rota:
                        pg.reload()  # mudar só o #hash não recarrega a página: recarrega para valer
                    pg.wait_for_selector("#conteudo > *", timeout=20000)
                    pg.wait_for_load_state("networkidle")
                    pg.wait_for_timeout(400)
                    pg.screenshot(path=os.path.join(saida, f"{lang}-{tema}-{nome}.png"), full_page=True)
                erros_total += [f"{lang}/{tema}: {e}" for e in erros]
                ctx.close()
        navegador.close()
    servidor.shutdown()
    print(f"{len(lista) * 4} telas em {saida}")
    if erros_total:
        print("Erros no console durante a captura:")
        for e in erros_total:
            print("  ", e)
        return 1
    return 0


def comparar(a, b):
    from PIL import Image, ImageChops

    nomes_a, nomes_b = sorted(n for n in os.listdir(a) if n.endswith(".png")), sorted(n for n in os.listdir(b) if n.endswith(".png"))
    if nomes_a != nomes_b:
        print(f"As pastas não têm as mesmas imagens: só em {a}: {sorted(set(nomes_a) - set(nomes_b))}; só em {b}: {sorted(set(nomes_b) - set(nomes_a))}")
        return 1
    diferentes = 0
    for nome in nomes_a:
        ia, ib = Image.open(os.path.join(a, nome)).convert("RGB"), Image.open(os.path.join(b, nome)).convert("RGB")
        if ia.size != ib.size:
            print(f"TAMANHO DIFERENTE {nome}: {ia.size} -> {ib.size}")
            diferentes += 1
            continue
        caixa = ImageChops.difference(ia, ib).getbbox()
        if caixa:
            print(f"DIFERE {nome}: região {caixa}")
            diferentes += 1
    print(f"{len(nomes_a)} telas comparadas, {diferentes} com diferença.")
    return 1 if diferentes else 0


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--comparar":
        sys.exit(comparar(sys.argv[2], sys.argv[3]))
    if len(sys.argv) == 3 and not sys.argv[1].startswith("-"):
        sys.exit(capturar(os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])))
    print(__doc__)
    sys.exit(2)
