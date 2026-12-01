---
paths:
  - "site/estilos.css"
  - "docs/espacamento.md"
  - "docs/design-system.md"
---

# Regras do CSS e dos tokens

- **Tokens, não valores soltos.** Cor, tamanho de letra e raio só podem ter os valores das tabelas de `docs/design-system.md`; `python testes/tokens.py` reprova cor literal fora das definições (fora de `@media print`), `font-size`, `font-family` ou `border-radius` fora do documento, e atalho `font:` (só `inherit`). Valor novo? Acrescente primeiro à tabela do documento e ao `:root`.
- **Todo token de cor existe nos dois temas** (claro em `:root`, escuro em `[data-theme="dark"]`) e o texto passa de 4,5:1 de contraste (o `tokens.py` confere os pares). O site abre sempre no claro: o escuro só vem do botão.
- **Espaço só por papéis** (`--junto` 4, `--perto` 8, `--item` 16, `--grupo` 24, `--bloco` 32/48, `--respiro` 40/64, `--margem` 16/32, `--calha` 32/48); nunca números soltos em `margin`, `padding`, `gap`, `inset`, `top/right/bottom/left`. Um dono por espaço.
- **Formas:** filete de 1px é `box-shadow: inset`, não `border` (com `border`, selo de duas linhas passa de 42px e reprova a altura em múltiplos de 4px); controles com 40 ou 48px; cantos concêntricos (raio do item = raio da caixa menos o respiro dela).
- **Exceções raras** com motivo na mesma linha: `/* token-ok: motivo */` ou `espaco-ok: motivo`.
- **Convenções:** classes BEM em português (`.projeto__corpo`, `.linha-dep--voto`); sem seletor por tag dentro de componente; sem `!important` (exceto `[hidden]`); regra na seção do componente; variação por tela com `@media` logo abaixo da regra base.
- **Preserve:** foco visível, `forced-color-adjust` nas fichas de voto, estilo de impressão e modo de menos movimento.
- **Teste:** `espacamento.py`, `tokens.py`, `fumaca.py`; em mudança que não deveria alterar o visual, o agente `conferir-telas`. Mudou algo em `site/`? Suba `VERSION` e o `CHANGELOG.md`.
