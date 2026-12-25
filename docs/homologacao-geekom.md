# Homologação DELFOS v1.0 no GEEKOM

Use Ubuntu nativo x86-64, clone completo, Git, Python, GitHub CLI autenticado e
Docker Engine com Buildx. Obtenha as autorizações de rede e Docker da estação.
Execute em Bash na raiz de `project-template`. Pare ao primeiro erro. Não faça commit,
push ou integração de PR durante esta conferência.

## Sincronizar a branch do PR #1

Confira `git status -sb` e `git remote -v` em privado. Preserve trabalho pendente.
Com a árvore limpa e a origem confirmada, execute o bloco. Se houver divergência
ou o PR tiver mudado de estado, pare e investigue. O avanço local é apenas fast-forward.

```bash
(
set -euo pipefail
test -z "$(git status --porcelain)"
branch=chore/portabilidade-e-continuidade
git fetch origin
git switch "$branch"
git pull --ff-only origin "$branch"
test "$(git rev-parse HEAD)" = "$(git rev-parse "origin/$branch")"
test "$(git rev-parse HEAD)" = "$(gh pr view 1 -R olimpio/project-template --json headRefOid --jq .headRefOid)"
git rev-parse HEAD
git status -sb
)
```

Compare o SHA completo com o relatório do Lenovo. Se houver revisão posterior,
obtenha nova referência de comparação. Revise o diff antes de executar o código.

## Atualizar os hooks

Feche outras operações Git no clone e nas worktrees. Em clone novo execute
`python3 scripts/project.py install-hooks --download-gitleaks`. Para atualizar as cópias anteriores, use o bloco abaixo.
Ele compara cada arquivo com a versão conhecida antes de qualquer substituição.
Cópias atuais são mantidas. Cada substituição é atômica e o instalador confere
os demais arquivos. Se houver personalização, preserve-a e use outro clone
completo para a homologação. Nunca remova proteções para prosseguir.

```bash
(
set -euo pipefail
test -z "$(git status --porcelain)"
if git config --get core.hooksPath >/dev/null; then exit 1; fi
hooks=$(git rev-parse --path-format=absolute --git-path hooks)
test -d "$hooks" && test ! -L "$hooks" || exit 1
old=0ecaff4d1754fdf53157c75f93de218f674d52f4
git merge-base --is-ancestor "$old" HEAD
updates=()
for name in pre-commit pre-applypatch pre-merge-commit; do
    src=hooks/pre-commit
    target="$hooks/$name"
    test ! -L "$target"
    if [[ ! -e "$target" ]]; then continue; fi
    test -f "$target"
    test -x "$target"
    if cmp -s "$src" "$target"; then continue; fi
    git show "$old:$src" | cmp - "$target"
    updates+=("$name")
done
for name in "${updates[@]}"; do
    src=hooks/pre-commit
    tmp=$(mktemp "$hooks/.delfos.XXXXXXXX")
    install -m 755 "$src" "$tmp"
    mv -T "$tmp" "$hooks/$name"
done
python3 scripts/project.py install-hooks --download-gitleaks
python3 scripts/project.py doctor
)
```

Confira o `AGENTS.md` versionado.

## Conferir resultados

```bash
(
set -euo pipefail
python3 scripts/project.py doctor
python3 scripts/project.py test
sh scripts/dev-test.sh
python3 scripts/project.py scan-index
python3 scripts/project.py scan-directory
python3 scripts/project.py scan-history --all
test -z "$(git status --porcelain)"
git rev-parse HEAD
)
```

Compare com o Lenovo na mesma revisão. Espere 8 testes locais e 8 no Docker,
hooks íntegros e nenhuma detecção no índice, diretório ou histórico disponível.
Registre SHA, versões de Git, Python e Docker, contagens e falhas sem dados privados.
Confira os dois jobs do evento `pull_request` no SHA publicado. Com o PR em
rascunho, a recusa de `python3 scripts/pre_merge.py 1` é esperada.

## Continuidade entre workspaces

Abra uma sessão nova no Plus e outra no Business, cada uma com acesso autorizado
independentemente. Em cada sessão leia as instruções do clone, o protocolo e o
[PR #1](https://github.com/olimpio/project-template/pull/1). Confirme branch, SHA, estado
da árvore, resultado da verificação de hooks e próxima pendência. Compare os
registros das duas sessões com os do Lenovo. Não transfira credenciais, instruções
privadas ou histórico de conversa. Onde faltar acesso ao clone protegido, limite-se
à leitura e registre a validação local como pendente.
