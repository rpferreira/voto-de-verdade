---
paths:
  - "site/idiomas/en.json"
  - "site/gerar_paginas.py"
  - "CHANGELOG.md"
  - "README.md"
  - "docs/**/*.md"
---

# Regras dos textos

- **Neutro e apartidário.** Nada de nota, ranking, "melhor", "mais fiel" ou "votou diferente do partido"; nada de ausências (a API só lista quem votou). Descreva, nunca opine; um resumo não diz se foi aprovado ou rejeitado.
- **Português simples**, frases curtas, sem sigla nem jargão legislativo sem explicar. Quando a ementa não detalha algo, diga "A ementa não detalha..." em vez de adivinhar.
- **Honesto sobre incerteza:** aviso âmbar só quando a IA tem dúvida, dizendo o motivo; nunca prometa o que o site não cumpre. Privacidade: diga exatamente o que o navegador guarda (modo escuro, idioma, faixa "Read in English"), sem cookies nem rastreio.
- **Inglês acompanha o português**, no mesmo tom, com a chave em `site/idiomas/en.json` igual ao texto em português. Nomes oficiais em português dentro de páginas em inglês vão **entre aspas** (`testes/idiomas.py` ignora o que está entre aspas).
- **CHANGELOG:** cada entrada diz o que mudou para quem usa o site (não o nome de arquivo), com data ISO e versão em ordem. Descrição de PR diz o que muda, por que e os limites honestos.
- Antes de entregar, releia procurando adjetivo de valor sobre deputado, partido ou projeto, comparação que lembre ranking e texto sem versão em inglês.
