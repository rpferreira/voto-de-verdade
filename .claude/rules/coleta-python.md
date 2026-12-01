---
paths:
  - "coleta/**/*.py"
  - "site/exportar_*.py"
---

# Regras da coleta, do banco e dos resumos por IA

- **Erro de rede é falha passageira.** Em toda chamada de rede, a lista de erros a repetir é `(OSError, HTTPException, ValueError)` (`from http.client import HTTPException`): `OSError` cobre `URLError`, tempo esgotado e conexão derrubada; `HTTPException` cobre a resposta cortada no meio (`IncompleteRead`, que derrubou a coleta em 28/11/2026); `ValueError`, o JSON quebrado. Listas como `(URLError, TimeoutError)` deixam passar exceção solta: não escreva.
- **Repetição com orçamento.** A coleta repete com esperas curtas e depois longas (30, 90, 180 e 300 s) dentro de 900 s; a IA tem limite de tentativas e de gasto. Ao desistir, diga o motivo com o tipo do erro (`IncompleteRead: ...`), sem derrubar o programa com exceção solta.
- **Testes sem rede:** `python testes/coleta_repeticao.py` (coleta) e `python testes/erros_de_rede.py` (monitor e resumidor). Mudou o tratamento de erro? Acrescente o caso ao teste e prove que ele falha no código antigo.
- **IA neutra:** só a ementa e os textos das votações; nada de dizer se foi aprovado ou rejeitado; toda saída com selo "gerado por inteligência artificial", ementa original e link do texto integral. Sem `ANTHROPIC_API_KEY` a etapa é pulada sem erro.
- **Neste ambiente de Claude** `dadosabertos.camara.leg.br` não é acessível (proxy 403): só o runner do GitHub alcança a API. Não tente contornar.
- **Votação de hoje** só entra amanhã (a coleta vai até o dia anterior); "hoje" conta no fuso America/Sao_Paulo.
- Mudou algo em `coleta/`? Suba `VERSION` e o `CHANGELOG.md`.
