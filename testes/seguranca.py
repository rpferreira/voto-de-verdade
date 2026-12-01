#!/usr/bin/env python3
"""Teste de segurança do site: tenta atacar o próprio site com dados maliciosos.

Uso (na raiz do repositório):
    pip install playwright && playwright install chromium
    python testes/seguranca.py

O que faz:
  1. Copia o site para uma pasta temporária e enche os dados (títulos, resumos, nomes, assuntos, descrições)
     de código malicioso: HTML com onerror, "</script><script>", links "javascript:".
  2. Gera as páginas com esse site envenenado e abre dezenas delas, estáticas e do aplicativo,
     inclusive com endereços malformados e código na busca e nos filtros.
  3. Confere que nenhum código executou, que nenhum link perigoso chegou à tela e que o aplicativo
     não quebrou com endereço malformado.
  4. Num site normal, confere a política de segurança (CSP): sem script embutido, nenhuma violação,
     nenhuma conversa com outro endereço e nenhum cookie.
Sai com código 1 se algo falhar.
"""
import functools
import http.server
import json
import re
import os
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading

from playwright.sync_api import sync_playwright

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
falhas = []


def confere(ok, msg):
    print(("  ok  " if ok else "FALHOU ") + msg)
    if not ok:
        falhas.append(msg)


class Quieto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def servir(pasta):
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quieto, directory=pasta))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


def gerar(site, saida):
    subprocess.run([sys.executable, os.path.join(RAIZ, "site", "gerar_paginas.py"), "--site", site, "--saida", saida],
                   check=True, stdout=subprocess.DEVNULL)


HTML = '"><img src=x onerror=window.__pwn=1>'
SCRIPT = "</script><script>window.__pwn=2</script>"


def envenenar(site):
    """Põe código malicioso em todos os campos de texto dos dados."""
    def mexer(arquivo, fn):
        caminho = os.path.join(site, "dados", arquivo)
        with open(caminho, encoding="utf-8") as f:
            d = json.load(f)
        fn(d)
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False)

    def projetos(d):
        for i, x in enumerate(d[:40]):
            x["titulo"] += HTML + SCRIPT
            x["resumo"] = (x.get("resumo") or "") + HTML + SCRIPT
            x["nome"] += HTML
            x["ementa"] = (x.get("ementa") or "") + HTML
            if i % 3 == 0:
                x["texto"] = "javascript:window.__pwn=3"

    def deputados(d):
        for x in d[:40]:
            x["nome"] += HTML + SCRIPT
            x["partido"] = (x.get("partido") or "") + HTML

    def assuntos(d):
        for x in d:
            x["nome"] += HTML
            x["descricao"] = (x.get("descricao") or "") + HTML + SCRIPT

    def votacoes(d):
        for x in d[:40]:
            x["desc"] = (x.get("desc") or "") + HTML + SCRIPT

    def painel(d):
        for x in d["assuntos"]:
            x["nome"] += HTML + SCRIPT
        for k in ("modelo", "conferencia"):
            d["ia"][k] = (d["ia"].get(k) or "") + HTML + SCRIPT

    def en_texto(d):
        """Os dados em inglês (site/dados/en/) também não são de confiança: mesmo veneno em cada campo traduzido."""
        for x in (d.values() if isinstance(d, dict) else d):
            if isinstance(x, dict):
                for k, v in list(x.items()):
                    if isinstance(v, str):
                        x[k] = v + HTML + SCRIPT
                    elif isinstance(v, list) and v and isinstance(v[0], str):
                        x[k] = v + [HTML + SCRIPT]

    mexer("projetos.json", projetos)
    mexer("painel.json", painel)

    def destaques(d):
        """A tela inicial lê as 10 votações em destaque deste arquivo (título e código de cada projeto)."""
        for lista in (d["recentes"], d["apertadas"]):
            for x in lista:
                x["p"]["titulo"] += HTML + SCRIPT
                x["p"]["ca"] = "<img src=x onerror=window.__pwn=6>"
                x["p"]["inc"] = "<img src=x onerror=window.__pwn=8>"  # a data da etiqueta «Novo» também vem dos dados
                x["v"]["id"] += HTML

    mexer("destaques.json", destaques)
    if os.path.isdir(os.path.join(site, "dados", "en")):
        for nome in ("projetos.json", "votacoes.json", "assuntos.json"):
            mexer(os.path.join("en", nome), en_texto)
        mexer(os.path.join("en", "destaques.json"), en_texto)
        mexer(os.path.join("en", "painel.json"), lambda d: d.update(assuntos={k: v + HTML + SCRIPT for k, v in d["assuntos"].items()}))
        for arq in os.listdir(os.path.join(site, "dados", "en", "projetos")):
            mexer(os.path.join("en", "projetos", arq), lambda d: d.update(pontos=list(d.get("pontos") or []) + [HTML + SCRIPT, "javascript:window.__pwn=5"]))
    # ementa e pontos principais ficam num arquivo por projeto: envenena esses também
    for x in json.load(open(os.path.join(site, "dados", "projetos.json"), encoding="utf-8"))[:40]:
        caminho = os.path.join(site, "dados", "projetos", f"{x['id']}.json")
        with open(caminho, encoding="utf-8") as f:
            det = json.load(f)
        det["ementa"] = (det.get("ementa") or "") + HTML + SCRIPT
        det["pontos"] = list(det.get("pontos") or []) + [HTML + SCRIPT, "javascript:window.__pwn=4"]
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump(det, f, ensure_ascii=False)
    mexer("deputados.json", deputados)
    mexer("assuntos.json", assuntos)
    mexer("votacoes.json", votacoes)


def achados_na_pagina(pg):
    return pg.evaluate("""() => ({
      pwn: window.__pwn || null,
      imgx: document.querySelectorAll('img[src=x]').length,
      scr: [...document.querySelectorAll('body script')].filter(s => /__pwn/.test(s.textContent)).length,
      jsurl: [...document.querySelectorAll('a')].filter(a => /^\\s*(javascript|data|vbscript):/i.test(a.getAttribute('href') || '')).length,
    })""")


def ataque(p, base, projetos, deputados, assuntos):
    pid = [x["id"] for x in projetos[:40]]
    did = [x["id"] for x in deputados[:40]]
    urls = []
    for i in pid[:12]:
        urls += [f"/projeto/{i}/", f"/#/projeto/{i}"]
    for i in did[:8]:
        urls += [f"/deputado/{i}/", f"/#/deputado/{i}"]
    for a in assuntos[:4]:
        urls += [f"/assunto/{a['slug']}/", f"/#/assunto/{a['slug']}"]
    urls += ["/", "/#/", "/deputados/", "/#/deputados", "/sobre/", "/catalogo/", "/#/catalogo", "/em-numeros/", "/#/em-numeros", "/em-numeros/por-assunto/", "/#/em-numeros/por-assunto", "/inteligencia-artificial/", "/#/inteligencia-artificial", "/inteligencia-artificial/confianca/", "/#/inteligencia-artificial/confianca"]
    img = "%3Cimg%20src=x%20onerror=window.__pwn=9%3E"
    urls += [
        f"/#/assunto/%22%3E{img}", f"/#/projeto/%22%3E{img}", "/#/deputado/<img src=x onerror=window.__pwn=9>",
        f"/#/?q={img}", f"/#/deputados?q={img}",
        f"/#/projeto/{pid[0]}?v={img}&pt=%3Cscript%3Ewindow.__pwn=9%3C/script%3E&votacao=%22%3E{img}",
        f"/#/assunto/saude?a={img}&q={img}", f"/projeto/{img}/",
    ]
    if os.path.isdir(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site", "dados", "en")):
        urls += [f"/en{u}" for u in urls if not u.startswith("/#/projeto/%22") and "__pwn=9" not in u][:60]  # a versão em inglês, com os mesmos ataques
        urls += [f"/en/projeto/{pid[0]}/", f"/en/#/projeto/{pid[0]}?votacao={img}", "/en/", "/en/#/em-numeros", "/en/#/inteligencia-artificial"]
    b = p.chromium.launch()
    ruins = 0
    for u in urls:
        pg = b.new_page()
        dialogos = []
        pg.on("dialog", lambda d: (dialogos.append(d.message), d.dismiss()))
        pg.goto(base + u)
        pg.wait_for_timeout(500)
        try:
            if u in ("/", "/#/") or "deputados" in u:
                pg.fill("input[type=search]", "<img src=x onerror=window.__pwn=7>")
                pg.wait_for_timeout(300)
        except Exception:
            pass
        r = achados_na_pagina(pg)
        if dialogos or r["pwn"] or r["imgx"] or r["scr"] or r["jsurl"]:
            ruins += 1
            print("   ", u, r, dialogos)
        pg.close()
    confere(ruins == 0, f"código malicioso nos dados e nos endereços não executa nem vira link perigoso ({len(urls)} páginas)")

    # endereços malformados não podem quebrar o aplicativo
    for u in ["/#/projeto/%E0%A4%A", "/#/assunto/%", "/#/deputado/%ZZ", "/#/projeto/__proto__", "/#/assunto/constructor"]:
        pg = b.new_page()
        erros = []
        pg.on("pageerror", lambda e: erros.append(str(e)))
        pg.goto(base + u)
        pg.wait_for_timeout(400)
        titulo = pg.evaluate("() => (document.querySelector('h1') || {}).textContent || ''")
        confere(not erros and titulo.startswith("Não achamos"), f"endereço malformado {u} vira «não encontrado», sem erro")
        pg.goto(base + "/en" + u)
        pg.wait_for_timeout(400)
        titulo = pg.evaluate("() => (document.querySelector('h1') || {}).textContent || ''")
        confere(not erros and titulo.startswith("We could not find"), f"endereço malformado /en{u} vira «não encontrado», sem erro")
        pg.close()
    b.close()


def config_adulterada(p, base):
    """O bloco de dados da página (id="config") traz a raiz dos endereços. Se alguém trocar a raiz por "javascript:…",
    "//outro-site/" ou "https://…", o aplicativo precisa ignorar o valor: nenhum código roda, nenhum link sai do site."""
    b = p.chromium.launch()
    for raiz in ["javascript:window.__pwn=3//", "//evil.example/", "https://evil.example/", "data:text/html,x", "/../..//evil.example/x"]:
        ctx = b.new_context()
        pg = ctx.new_page()
        hosts = set()
        pg.on("request", lambda r: hosts.add(r.url.split("/")[2]))

        def fazer(raiz):
            def trocar(route, *_):  # o Playwright também passa o pedido como segundo argumento
                if route.request.resource_type != "document":
                    return route.continue_()
                resp = route.fetch()
                corpo = re.sub(r'(<script type="application/json" id="config">\{"raiz": )"[^"]*"', lambda m: m.group(1) + json.dumps(raiz), resp.text())
                cabecalhos = {k: val for k, val in resp.headers.items() if k.lower() != "content-length"}  # o corpo mudou de tamanho
                return route.fulfill(status=resp.status, headers=cabecalhos, body=corpo)
            return trocar

        pg.route("**/*", fazer(raiz))
        pg.goto(base + "/404.html")
        pg.wait_for_selector("a.botao")
        pg.wait_for_timeout(300)
        r = achados_na_pagina(pg)
        destinos = pg.evaluate("() => [...document.querySelectorAll('a[href]')].map(a => a.href)")
        fora = [h for h in destinos if "evil.example" in h or h.lower().startswith(("javascript:", "data:", "//"))]  # o rodapé tem links legítimos para o GitHub
        confere(not r["pwn"] and r["jsurl"] == 0, f"raiz adulterada {raiz!r}: nenhum código executou nem link javascript:")
        confere(not fora and hosts == {base.split("/")[2]}, f"raiz adulterada {raiz!r}: nenhum link nem pedido sai do site {fora[:1] + sorted(hosts - {base.split('/')[2]})[:1]}")
        ctx.close()
    b.close()


def normal(p, base):
    b = p.chromium.launch()
    ctx = b.new_context()
    pg = ctx.new_page()
    hosts, violacoes, erros = set(), [], []
    pg.on("request", lambda r: hosts.add(r.url.split("/")[2]))
    pg.on("console", lambda m: violacoes.append(m.text) if "Content Security Policy" in m.text or "Refused to" in m.text else None)
    pg.on("pageerror", lambda e: erros.append(str(e)))
    for u in ["/", "/#/assunto/saude", "/#/deputados", "/#/sobre", "/projeto/2611313/", "/deputado/204549/", "/#/%",
              "/en/", "/en/#/assunto/saude", "/en/#/deputados", "/en/#/sobre", "/en/projeto/2611313/", "/en/deputado/204549/", "/en/#/%"]:
        pg.goto(base + u)
        pg.wait_for_timeout(500)
    pg.click("button.tema")
    confere(len(hosts) == 1, f"só fala com o próprio site (endereços: {sorted(hosts)})")
    confere(not violacoes, f"nenhuma violação da política de segurança {violacoes[:1]}")
    confere(not erros, f"nenhum erro de JavaScript {erros[:1]}")
    confere(ctx.cookies() == [], "nenhum cookie")
    for u in ["/", "/projeto/2611313/", "/deputado/204549/", "/404.html", "/en/", "/en/projeto/2611313/", "/en/deputado/204549/"]:
        pg.goto(base + u)
        inline = pg.evaluate("() => [...document.scripts].filter(s => !s.src && (!s.type || /javascript|module/.test(s.type))).length")
        csp = pg.evaluate("() => (document.querySelector('meta[http-equiv=Content-Security-Policy]') || {}).content || ''")
        confere(inline == 0, f"{u}: nenhum script embutido")
        confere("script-src 'self'" in csp and "'unsafe-inline'" not in csp.split("style-src")[0], f"{u}: política de segurança presente e sem script embutido")
    b.close()


def main():
    tmp = tempfile.mkdtemp(prefix="seguranca_")
    try:
        site = os.path.join(tmp, "site")
        shutil.copytree(os.path.join(RAIZ, "site"), site, ignore=shutil.ignore_patterns("fotos", "__pycache__"))
        normal_out = os.path.join(tmp, "normal")
        gerar(site, normal_out)
        envenenar(site)
        veneno_out = os.path.join(tmp, "veneno")
        gerar(site, veneno_out)
        with open(os.path.join(veneno_out, "dados", "projetos.json"), encoding="utf-8") as f:
            projetos = json.load(f)
        with open(os.path.join(veneno_out, "dados", "deputados.json"), encoding="utf-8") as f:
            deputados = json.load(f)
        with open(os.path.join(veneno_out, "dados", "assuntos.json"), encoding="utf-8") as f:
            assuntos = json.load(f)
        s1, base1 = servir(veneno_out)
        s2, base2 = servir(normal_out)
        with sync_playwright() as p:
            print("Site envenenado")
            ataque(p, base1, projetos, deputados, assuntos)
            print("Site normal")
            normal(p, base2)
            print("Bloco de configuração adulterado")
            config_adulterada(p, base2)
        s1.shutdown()
        s2.shutdown()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if falhas:
        print(f"\n{len(falhas)} verificação(ões) falharam.")
        sys.exit(1)
    print("\nTudo certo.")


if __name__ == "__main__":
    main()
