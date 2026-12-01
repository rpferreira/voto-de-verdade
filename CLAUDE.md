# Voto de Verdade

Site neutro e apartidário que mostra como cada deputado federal votou (português e inglês). SPA em JavaScript puro em `site/`, coleta em Python em `coleta/`, GitHub Actions e GitHub Pages (https://votodeverdade.com.br). Quem pede é Renato Pina: **responda sempre em português simples**. O `README.md` explica o produto; esta página só diz como trabalhar aqui.

## Regras que valem sempre

1. **Nunca mesclar sem o usuário dizer "mescle"/"mescla".** Abra o PR, espere a verificação (`fumaca`) ficar verde, avise que está pronto e que não foi mesclado. Um "sim" a outra pergunta não é pedido de mesclagem. Mescla: `gh api -X PUT repos/rpferreira/voto-de-verdade/pulls/N/merge -f merge_method=squash`.
2. **Abrir PR pela API REST**: `gh pr create`, `gh run list` e GraphQL são bloqueados no ambiente de Claude. Escreva um JSON com `title`, `head`, `base`, `body` e use `gh api -X POST repos/rpferreira/voto-de-verdade/pulls --input ARQUIVO.json`.
3. **Commits e PRs** terminam com as linhas de atribuição que o ambiente informa (no commit: `Co-Authored-By` e `Claude-Session`; no PR: a linha "Generated with Claude Code" e o endereço da sessão).
4. **Versão:** mudou algo em `site/` (fora de `site/dados/` e `site/fotos/`) ou em `coleta/`? Suba `VERSION` e acrescente a entrada no `CHANGELOG.md` (`docs/versionamento.md`). Mudança só em `.github/`, `testes/`, `docs/` ou `.claude/` não sobe versão; diga isso no corpo do PR.
5. **Branches:** apagar branch pela API é bloqueado (403) e o repositório já apaga as de PRs mesclados; não tente contornar.
6. **Neutralidade:** sem nota, ranking, elogio ou crítica a deputado, partido ou projeto; sem ausências; a IA só descreve.
7. **Rede neste ambiente:** `dadosabertos.camara.leg.br` e o domínio do site não respondem por `curl` daqui; só o runner do GitHub alcança a API. Para ver o site no ar, use o navegador.

## Onde está cada coisa

- **Regras por pasta:** `.claude/rules/` (`site-js`, `site-css`, `coleta-python`, `workflows`, `textos`), carregadas quando você mexe nesses arquivos.
- **Agentes** (`.claude/agents/`, todos só leem): `diagnosticar-atualizacao` (site velho ou rotina que falhou), `revisor-de-pr` (antes de abrir o PR), `conferir-telas` (refatoração sem mudar o visual: 32 telas idênticas, ponto a ponto).
- **Documentos:** `docs/espacamento.md`, `docs/design-system.md` (cores, letras e raios, conferidos por `testes/tokens.py`), `docs/modulos.md` (divisão do `app.js` em módulos), `docs/versionamento.md`.
- **Catálogo de componentes:** `/catalogo/` no site (não entra no menu nem no rodapé, por decisão do dono).

## Testes (antes de abrir o PR)

```
python3 site/gerar_paginas.py --saida _site
python3 testes/fumaca.py _site        # sozinho, uns 10 minutos; rodar junto com outros dá falso erro de tempo
python3 testes/espacamento.py _site
python3 testes/idiomas.py _site
python3 testes/seguranca.py
python3 testes/tokens.py
python3 testes/modulos.py _site
python3 testes/versao.py _site --base origin/main
python3 testes/coleta_repeticao.py && python3 testes/erros_de_rede.py   # se mexeu em coleta/
```

`fumaca.py` precisa de `pip install -r testes/requirements.txt` e `playwright install chromium`.

## Atualização diária

Workflow `atualizacao-diaria.yml` (id 377656322), às 08:17 e 13:47 UTC, com atrasos normais do agendador do GitHub de até 10 h. Site velho ou e-mail de falha: use o agente `diagnosticar-atualizacao`. Para refazer, **dispare uma execução nova** (`POST .../actions/workflows/377656322/dispatches -f ref=main`); não reexecute jobs que falharam quando o artefato já existe.
