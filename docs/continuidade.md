# Estações e continuidade

## Preparar

Use Docker Engine no Ubuntu ou Docker Desktop com backend e integração WSL 2 no Windows 11. Para instalar o Ubuntu no Windows, rode `wsl --install -d Ubuntu-24.04` em PowerShell administrativo e confira a versão com `wsl -l -v`. No WSL, use o Git e o Python do próprio Ubuntu e um clone dentro do sistema de arquivos Linux. [Docker Engine](https://docs.docker.com/engine/install/ubuntu/), [Docker Desktop e WSL](https://docs.docker.com/desktop/features/wsl/).

Instale Git, Python 3.11+ e certificados no host que opera o clone e configure a identidade Git. Clone o repositório completo. Em Linux x86-64, execute `python3 scripts/project.py bootstrap --download-gitleaks --docker`. Em outro host POSIX, disponibilize o Gitleaks exigido a partir de fonte verificada e omita a opção de download. O bootstrap instala e confere os hooks do host e executa `project.json` na imagem. Leia [o guia Docker](docker.md) para escolher o perfil e fixar suas dependências.

## Iniciar ou pausar

A cada sessão leia o [AGENTS.md](../AGENTS.md), o README, as decisões relevantes e o PR em andamento. Confira `git status -sb`, atualize referências e trabalhe na branch do PR ou crie uma branch a partir da base remota indicada em `project.json`.

Antes de pausar, siga as verificações do projeto, faça um commit dos arquivos autorizados, publique a branch e vincule-a a um PR, em rascunho se o trabalho estiver incompleto. Registre no PR quais decisões foram tomadas, quais testes foram feitos, quais pendências ficaram e qual ação executar ao retomar. Use o [modelo de PR](../.github/pull_request_template.md). Mantenha as decisões duráveis nos documentos do repositório.

## Retomar ou recuperar

No novo ambiente, repita a preparação, rode `git fetch` para o remoto do projeto e entre na branch do PR. Compare `git rev-parse HEAD` com a revisão atual do PR antes de editar. Se houver trabalho local ou divergência, preserve os commits e compare as revisões. Rode `python3 scripts/project.py doctor` no host e `sh scripts/dev-test.sh` para os testes no Docker.

Use o GitHub como fonte do código publicado. O fluxo funciona em sessões novas do Codex com acesso autorizado. Ao mudar de workspace, verifique separadamente o acesso ao repositório, à branch e ao PR, e confirme que a sessão consegue executar as verificações do clone. Identidade, credenciais, histórico de conversa e políticas pertencem ao ambiente de origem. Na nova sessão, forneça o PR e peça a leitura dos arquivos do projeto e do checkpoint. [Documentação do Codex](https://developers.openai.com/codex/guides/agents-md).

Em caso de perda de uma estação, clone de novo, refaça a preparação e recupere os checkpoints publicados. Arquivos mantidos apenas na estação anterior dependem de backup autorizado. Compartilhe somente conteúdo permitido pela política do workspace e mantenha dados privados, segredos e configurações locais fora do Git e do texto do PR.

## Checklist da troca de workspace

- [ ] Abra uma sessão nova em cada workspace e confirme separadamente o acesso à integração GitHub.
- [ ] Use o mesmo link de PR nas duas sessões. Compare a branch, o SHA e a próxima ação registrada no checkpoint.
- [ ] No clone autorizado, confira `git status -sb` e `git rev-parse HEAD`. Rode `sh scripts/dev-test.sh` e registre o resultado no PR.
