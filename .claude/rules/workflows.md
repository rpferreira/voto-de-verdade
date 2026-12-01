---
paths:
  - ".github/workflows/**"
---

# Regras dos workflows do GitHub

- **Ações presas por hash de commit** (com o número da versão em comentário); permissões no mínimo necessário; nenhum segredo ou token no texto.
- Valide o YAML antes de subir: `python3 -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))" ARQUIVO`.
- **Disparar:** `gh api -X POST repos/rpferreira/voto-de-verdade/actions/workflows/ID/dispatches -f ref=main`. IDs: diário 377656322, publicar-site 377958247, vigiar-site 378772364. Execução falha: **dispare uma nova**; não reexecute jobs quando o artefato já existe (dá erro de artefato duplicado).
- A publicação no GitHub Pages tenta 3 vezes (pausas de 2 e 5 minutos); isso cobre falha curta, não uma de horas.
- Atrasos do agendador do GitHub (3,6 a 10 h) são normais; não é defeito do projeto.
- Mudança só em `.github/` não sobe `VERSION` (diga isso no corpo do PR). Atualização do Dependabot que mexe em versão de ação: depois de mesclar, rode o fluxo diário com `limite_resumos` = 0 e `reavaliar` = sim.
