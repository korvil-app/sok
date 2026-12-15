# S.O.K. — aprimoramentos clone v1

Origem: âncora GitHub (docs oficiais em `fontes.json`: Actions, PRs, Issues, Pages, Codespaces, Copilot), recriada com código nosso, sem copiar código fechado, logo nem texto literal.

O que faz: painel real de leitura via API pública `api.github.com`, sem chave — repos de `korvil-app`, commits, issues, PRs, workflow runs (Actions) e status Pages quando a API pública permite; erro/rate-limit avisados. Fila local de automações (agendar, executar vencidas, registrar execução) e registro de eventos `korvil:*`, persistidos em `localStorage`.

Limites: leitura pública apenas; escrita no GitHub, Codespaces e Copilot exigem conta/conexão — pronto para conectar, sem fingir escrita. Pronúncia falada sem ponto/traço.
