# Protocolo de Segurança Operacional DELFOS v1.0

DELFOS é o Ecossistema Digital de Inteligência Familiar, anteriormente EDIF.
Estas regras valem para pessoas e agentes. Preserve a arquitetura, as decisões
aprovadas e o trabalho existente. Discuta mudanças de arquitetura em revisão própria.

## Trabalho e publicação

- Desenvolva exclusivamente em branches de trabalho. Proibidos commits, pushes diretos
  e exclusão da `main`. Toda integração exige pull request. A base configurada em `project.json` também recebe proteção.
- Nunca desative ou contorne hooks ou controles de segurança. Interrompa a operação
  diante de alerta, falha ou resultado inconclusivo. Corrija a causa e repita a etapa.
- Mantenha credenciais fora do código e de todo o histórico Git. Remover um valor
  apenas da última revisão deixa as anteriores expostas. Interrompa a publicação,
  comunique a exposição sem mostrar valores e coordene a correção com o responsável.
- Exija autorização específica para produção. Aprovar um PR não autoriza implantação.
- Em caso de conflito, siga a sequência e a confirmação de uso único do
  [guia dos agentes](../AGENTS.md#protocolo-delfos-v10).
  A exceção só cabe em decisões de procedimento que admitam discricionariedade,
  como mudar o local autorizado de um checkpoint. Nenhuma dispensa de segurança é permitida.

## Validação obrigatória no clone

Use o Git do Ubuntu nativo ou do Ubuntu no WSL 2 com o clone no sistema Linux.
Antes de cada commit, execute na raiz e pare no primeiro erro.

```sh
python3 scripts/project.py doctor
python3 scripts/project.py test
sh scripts/dev-test.sh
git diff --cached --stat
git diff --cached --check
```

Revise também o conteúdo de `git diff --cached`. O hook examina o índice real.
Antes do push, repita a conferência da instalação e examine o histórico.

```sh
python3 scripts/project.py doctor
python3 scripts/project.py scan-history
```

Publique somente a branch de trabalho após autorização. Os hooks conferem
a instalação e o Gitleaks durante commit e push. O pre-push examina os históricos
propostos e bloqueia destinos protegidos, inclusive exclusão e envio forçado.
O hook `reference-transaction` recusa a exclusão local na fase de preparação do Git.

Para instalar em um clone preparado, use `python3 scripts/project.py install-hooks`.
Se houver divergência, preserve os arquivos e compare com a versão anterior confiável.
Atualize apenas cópias comprovadamente antigas com as fontes revisadas e preserve
as permissões de execução e os aliases. Em caso de dúvida use um novo clone completo.
Repita a validação em cada estação. Sem o próprio hook instalado, o Git pode deixar
de chamar o controle. Outros clientes, clones e a interface web ficam fora do alcance
local. A proteção obrigatória no servidor continua necessária.

Siga o [procedimento de atualização e homologação no GEEKOM](homologacao-geekom.md) ao trocar de estação.

## Antes de qualquer merge

1. Exija autorização de integração, revisão do diff e evidências dos testes e
   varreduras da revisão publicada. Atualize as referências com acesso autorizado.
2. Na branch publicada, com árvore limpa e GitHub CLI autenticado, execute
   `python3 scripts/pre_merge.py <número-do-PR>`. O comando consulta o GitHub
   em modo leitura. Exige PR aberto e pronto, origem no mesmo repositório,
   branch e SHA locais iguais aos publicados e base atual incorporada.
3. Confira o SHA e a execução indicados. A tentativa mais recente do workflow
   `ci.yml` vinculada ao PR precisa ter **Testes** e **Segurança** concluídos com sucesso
   no evento `pull_request`. Push, checks ausentes, pendentes, ignorados,
   cancelados ou com falha não atendem ao protocolo. Uma reexecução parcial
   sem os dois resultados exige nova execução completa.
4. Se base, revisão ou execução mudarem, repita a conferência. Confirme os dados
   novamente no GitHub imediatamente antes de integrar. O comando não efetua merge,
   não reserva a revisão e não impede ações pela interface.

## Evolução futura

Avaliar autenticação adicional por TOTP, registro de auditoria independente,
isolamento de credenciais privilegiadas e proteção obrigatória das branches
no servidor GitHub. Esses itens ficam fora da versão 1.0.
