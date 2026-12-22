# Validação local

A suíte de integração usa um projeto temporário com nome próprio, caminho com espaços, branch `trunk`, remoto `central` e configuração Git isolada. O remoto é um repositório bare no disco. O projeto simulado tem executor e teste Python próprios. Execute a suíte na raiz do template com `python3 scripts/project.py test`, depois de instalar Gitleaks.

O teste cobre inicialização e reinstalação, preservação de hook conflitante e remoto divergente, falha com zero testes, teste da aplicação, bloqueio de arquivo ignorado no índice, commit parcial com credencial sintética, push de histórico com segredo intermediário, bloqueio de atualizações à base, merge simulado, poda de referência remota obsoleta e conferência da base sincronizada. O modo de conferência preserva as branches locais.

Valide também o workflow com `actionlint`, os hooks com `sh -n` e a configuração TOML e JSON com Python. Depois do primeiro commit, rode `python3 scripts/project.py scan-history --all` e `python3 scripts/project.py scan-index`.

O GitHub Actions hospedado, as respostas da API administrativa para um novo repositório e a aplicação de proteção pelo GitHub exigem um remoto autorizado. Nenhum desses passos é necessário para reproduzir a simulação local. A exclusão local com comprovação via PR real também permanece uma validação posterior.
