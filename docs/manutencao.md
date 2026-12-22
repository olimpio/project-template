# Manutenção

- Atualize Gitleaks, checksums e SHAs de Actions em PR próprio. Rode o teste de reutilização em um clone isolado. Ajuste os nomes de checks no GitHub se houver mudança.
- Se `doctor` apontar hook divergente ou `core.hooksPath` personalizado, revise o conteúdo existente. Integração manual deve preservar a execução de ambas as políticas e propagar falhas. A instalação automática não substitui hooks preexistentes.
- Se Gitleaks estiver ausente, instale a versão exigida ou use o download verificado em Linux x86-64. A versão encontrada no PATH deve vir de fonte verificada pelo operador. Se o cache local falhar no checksum, investigue antes de substituí-lo.
- Se um check do PR faltar, confira se a execução pertence ao último evento `pull_request` da revisão atual e se o GitHub permitiu a execução. O check de um push anterior não supre a verificação do PR.
- Se o pós-merge falhar com árvore suja ou base divergente, preserve os arquivos e commits locais. Examine `git status -sb` e `git rev-list --left-right --count <base>...<remoto>/<base>`.
- Se houve squash ou rebase, use o pós-merge para sincronizar e registrar o estado. A branch permanece quando seu commit não é ancestral da base. O modo `--delete` consulta o PR com `gh`, confirma origem, base e SHA e usa exclusão segura do Git. O Git ainda pode preservar branches em uso em outra worktree.
- Se o GitHub retornar 404, confira existência, autenticação e acesso. Para verificar manualmente uma branch remota use `git ls-remote --exit-code --heads <remoto> refs/heads/<branch>`. Código 0 indica presença, 2 indica ausência e outros códigos deixam o estado inconclusivo.
