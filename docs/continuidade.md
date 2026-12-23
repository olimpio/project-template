# Estações e continuidade

## Preparar

Use Linux POSIX nativo ou, com Windows 11, Ubuntu 24.04 no WSL 2. Em um PowerShell administrativo, rode `wsl --install -d Ubuntu-24.04` e confira a versão com `wsl -l -v`. No WSL, use o Git, o Python e um diretório de projetos do próprio Ubuntu, por exemplo `~/projetos`. [Microsoft Learn](https://learn.microsoft.com/windows/wsl/install).

Instale Git, Python 3.11+ e certificados do sistema. Instale também o runtime e as dependências documentados no projeto. Use as mesmas versões de runtime no CI e nas estações. O template controla a versão e a integridade do Gitleaks e funciona sem serviços externos nos testes de automação. Cada aplicação deve documentar e fixar suas próprias dependências.

Configure a identidade Git e autentique-se no remoto autorizado. Clone o repositório completo, entre na raiz e execute `python3 scripts/project.py bootstrap --download-gitleaks` em Linux x86-64. Em outro ambiente POSIX, use a versão de Gitleaks exigida e verificada pelo canal oficial e rode o mesmo comando sem a opção de download. O bootstrap usa o instalador existente de hooks, confere a configuração e roda o executor de testes de `project.json`.

## Iniciar ou pausar

A cada sessão leia o [AGENTS.md](../AGENTS.md), o README, as decisões relevantes e o PR em andamento. Confira `git status -sb`, atualize referências e trabalhe na branch do PR ou crie uma branch a partir da base remota indicada em `project.json`.

Antes de pausar, siga as verificações do projeto, faça um commit dos arquivos autorizados, publique a branch e vincule-a a um PR, em rascunho se o trabalho estiver incompleto. Registre no PR quais decisões foram tomadas, quais testes foram feitos, quais pendências ficaram e qual ação executar ao retomar. Use o [modelo de PR](../.github/pull_request_template.md). Mantenha as decisões duráveis nos documentos do repositório.

## Retomar ou recuperar

No novo ambiente, repita a preparação, busque as referências e abra a branch do PR. Compare `git rev-parse HEAD` com a revisão atual do PR antes de editar. Se houver trabalho local ou divergência, preserve os commits e compare as revisões. Rode `python3 scripts/project.py doctor` e `python3 scripts/project.py test`.

Use o GitHub como fonte do código publicado. O fluxo funciona em sessões novas do Codex com acesso autorizado. Ao mudar de workspace, verifique separadamente o acesso ao repositório, à branch e ao PR, e confirme que a sessão consegue executar as verificações do clone. Identidade, credenciais, histórico de conversa e políticas pertencem ao ambiente de origem. Na nova sessão, forneça o PR e peça a leitura dos arquivos do projeto e do checkpoint. [Documentação do Codex](https://developers.openai.com/codex/guides/agents-md).

Em caso de perda de uma estação, clone de novo, refaça a preparação e recupere os checkpoints publicados. Arquivos mantidos apenas na estação anterior dependem de backup autorizado. Compartilhe somente conteúdo permitido pela política do workspace e mantenha dados privados, segredos e configurações locais fora do Git e do texto do PR.
