---
paths:
  - "site/**/*.js"
---

# Regras do JavaScript do site

- **Sem framework, sem build, sem dependência.** O navegador abre os arquivos como estão. O DOM sai de `h(tag, atributos, ...filhos)` (em `site/js/util.js`).
- **Segurança:** nunca montar HTML a partir de dados (nada de `innerHTML` com texto de fora); link vindo dos dados só passa por `soHttps()`; a política de segurança (CSP) não aceita script embutido.
- **Texto de tela passa por `tx()`**, com a chave em português igual ao texto do código e a tradução em `site/idiomas/en.json`. Texto novo sem tradução reprova `testes/idiomas.py`.
- **Reaproveite antes de criar.** Há funções de cartão, ficha de voto, selo e estado vazio; veja o catálogo (`#/catalogo`) e a skill `voto-de-verdade-design-system`. O cartão de deputado ainda é montado em 4 lugares: não crie um quinto.
- **Módulos** (`site/app.js` e `site/js/*.js`, regras completas em `docs/modulos.md`):
  - só `import` relativo, com a extensão `.js`; nada de biblioteca externa;
  - **sem `?v=` no código-fonte**: o gerador (`fixar_modulos`) põe o mesmo `?v=` no `app.js` e em todo `import`, só no `_site`;
  - nenhum módulo sem uso e nenhum import circular (`python testes/modulos.py _site` confere);
  - `site/js/util.js` fica **puro**: sem estado, sem `tx`, sem dados carregados;
  - uma fatia por PR, **sem mudar o que o site faz**; prove com o agente `conferir-telas` (32 telas idênticas) e atualize a tabela de módulos em `docs/modulos.md`.
- **Antes do PR:** `python3 site/gerar_paginas.py --saida _site` e então `fumaca.py` (sozinho, uns 10 minutos), `espacamento.py`, `idiomas.py`, `seguranca.py`, `tokens.py`, `modulos.py` e `versao.py`. Mudou algo em `site/`? Suba `VERSION` e o `CHANGELOG.md`.
