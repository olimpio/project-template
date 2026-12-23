# Validação local

A suíte de integração usa um projeto temporário com nome próprio, caminho com espaços, branch `trunk`, remoto `central` e configuração Git isolada. O remoto é um repositório bare no disco. O projeto simulado tem executor e teste Python próprios. Execute a suíte na raiz do template com `python3 scripts/project.py test`, depois de instalar Gitleaks.

O teste cobre inicialização e reinstalação, execução do bootstrap em projeto novo com verificação de hooks e suíte da aplicação, preservação de hook conflitante e remoto divergente, falha com zero testes, teste da aplicação, bloqueio de arquivo ignorado no índice, commit parcial com credencial sintética, push de histórico com segredo intermediário, bloqueio de atualizações à base, merge simulado, poda de referência remota obsoleta e conferência da base sincronizada. O modo de conferência preserva as branches locais. Uma segunda prova cobre squash, branch em outra worktree e base local adiantada em relação ao remoto.

Valide também o workflow com `actionlint`, os hooks com `sh -n` e a configuração TOML e JSON com Python. Depois do primeiro commit, rode `python3 scripts/project.py scan-history --all` e `python3 scripts/project.py scan-index`.

O GitHub Actions hospedado, as respostas da API administrativa para um novo repositório e a aplicação de proteção pelo GitHub exigem um remoto autorizado. Nenhum desses passos é necessário para reproduzir a simulação local. A exclusão local com comprovação via PR real também permanece uma validação posterior.

## Resultado registrado

A execução local em Linux x86-64, com Git 2.53.0, Python 3.14.4 e Gitleaks 8.30.1, aprovou os dois testes de integração. O download do Gitleaks passou nas verificações de integridade do pacote e do executável. A análise com actionlint 1.7.7, a sintaxe dos hooks e das configurações e a varredura local com Gitleaks também passaram. A documentação e as automações foram exercitadas sem configurações da aplicação de origem.

Valide também a execução isolada com `sh scripts/dev-test.sh`. O workflow executa a mesma suíte tanto no host quanto na imagem. O teste usa apenas arquivos temporários do contêiner, sem credenciais, socket Docker, histórico Git da estação ou rede durante a execução.
