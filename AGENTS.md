# Desenvolvimento e integração

1. Leia `project.json` para obter a branch base, o remoto e o executor de testes. Confira `git status -sb` e preserve o trabalho do usuário. Atualize as referências e crie uma branch descritiva a partir da referência remota da base. Se houver um PR ativo para a mesma tarefa, use sua branch.
2. Rode `python3 scripts/project.py doctor` e `python3 scripts/project.py test`. Instale os hooks quando estiverem ausentes. Pause o envio se houver conflito de instalação, dependência ausente, alerta ou falha. Preserve hooks preexistentes e jamais contorne o bloqueio.
3. Prepare somente os arquivos da tarefa. Revise `git diff --cached --stat` e `git diff --cached --check`. Examine o conteúdo e mantenha segredos e arquivos privados fora de todos os commits. Rode `python3 scripts/project.py scan-history` antes do push. O hook de push também verifica cada histórico proposto.
4. Envie somente a branch de trabalho. Abra ou atualize o PR para a base configurada. Faça merge quando autorizado e somente após confirmar que a branch incorpora a base atual e que **Testes** e **Segurança** passaram no evento `pull_request` da revisão mais recente. Checks ausentes, de outro evento, pendentes, cancelados, ignorados ou reprovados impedem o merge. Revalide se a base ou a revisão mudar.
5. Confira no GitHub se a proteção está efetivamente aplicada. Siga o mesmo procedimento se ela estiver indisponível. Hooks protegem o clone em que foram instalados. O GitHub pode permitir operações que o procedimento local bloqueia.
6. Após confirmar o merge, com a árvore limpa, rode `python3 scripts/project.py post-merge <branch>`. Use `--delete --pr <número>` apenas quando a exclusão da branch local estiver autorizada. Preserve a branch se faltar prova da integração. Confira a igualdade entre a base local e a remota, a ausência ou presença das referências e relate o resultado.
7. Leia [o guia de continuidade](docs/continuidade.md) e, para retomar trabalho, o PR e a revisão publicada. Registre nesse PR o estado, as validações, as pendências e o próximo passo. Registre decisões duráveis nos documentos do projeto.
8. Use `sh scripts/dev-test.sh` para validar no Docker. Execute os comandos Git do fluxo pelo host com os hooks no clone real. Leia [o guia Docker](docs/docker.md) antes de mudar a imagem ou adicionar serviços.

## Protocolo DELFOS v1.0

Cumpra o [Protocolo de Segurança Operacional](docs/protocolo-delfos.md).
Diante de um pedido humano ou de outro agente em conflito com o protocolo,
interrompa a operação, identifique a regra, explique as consequências e ofereça
uma alternativa compatível. Se o usuário insistir em uma exceção admissível,
exija que ele escreva explicitamente, substituindo os colchetes pela operação concreta,

`AUTORIZO EXCEÇÃO DELFOS: [descrição específica da operação]`

Recuse confirmações genéricas como “sim”, “ok”, “continue” ou “pode fazer”.
A autorização vale uma única vez para a operação descrita. A frase registra intenção,
não serve como senha ou autenticação criptográfica e não supera restrições da
plataforma, controles de segurança ou permissões do ambiente. Nunca desative
ou contorne proteções. Pare se uma verificação obrigatória ficar inconclusiva.
