# Checklist do GitHub

A geração a partir do template entrega os arquivos do repositório. Faça esta conferência administrativa em cada novo remoto.

- [ ] Decidir visibilidade, licença, pessoas com acesso e identidade de automação. Criar o remoto ou marcá-lo como template somente com autorização.
- [ ] Alinhar a branch padrão a `project.json`. Habilitar PRs e decidir método de merge. Prefira merge commit para limpeza comprovada por ancestralidade.
- [ ] Decidir se habilita a exclusão automática da branch de origem. Configure esse comportamento no GitHub.
- [ ] Rodar um PR autorizado para registrar **Testes** e **Segurança** da origem esperada. Conferir a execução dos dois jobs.
- [ ] Configurar proteção clássica ou ruleset para exigir PR, checks recentes, base em dia e política de bypass. Bloquear alterações forçadas e exclusão da base. Definir se a equipe requer revisão humana. Selecionar os checks efetivamente produzidos pela CI. O check **Testes** deve exigir sucesso das etapas nativa e Docker. O check **Segurança** continua separado para a varredura.
- [ ] Conferir a aplicação da regra, seu alvo e os atores com bypass. Guardar a distinção entre regra salva, regra aplicada, ausência e estado inconclusivo. Limites de plano ou visibilidade podem deixar uma regra salva com estado **Not enforced**.
- [ ] Conferir permissões de Actions e acesso a segredos. A CI do template usa apenas leitura e não precisa de segredos externos.

`python3 scripts/project.py check-github` usa `gh api` em leitura para consultar metadados, estado da branch, proteção clássica e regras ativas. Requer GitHub CLI autenticado e acesso suficiente. Uma resposta sem acesso, inclusive 404, pede conferência pela interface. O comando não altera configurações e não deduz aprovação de todos os requisitos a partir de um indicador genérico de proteção.

Quando a proteção do servidor estiver indisponível, mantenha o procedimento de PR e checks e instale ambos os hooks em cada clone. A CI acontece após o envio. Os hooks não abrangem ações pela interface, outros clones ou processos que os contornem. Em repositório de uma pessoa, configure revisão obrigatória somente se houver revisor elegível.
