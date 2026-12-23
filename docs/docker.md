# Ambiente Docker

## Perfil de serviço único

O template começa com um Dockerfile, um contexto por lista de permissões e `sh scripts/dev-test.sh`. A imagem fixa Python 3.12 e os pacotes da base por digest. Ela inclui Git e Gitleaks para a suíte de integração que simula repositórios temporários. A instalação do Gitleaks valida o pacote oficial na arquitetura da imagem. O Git criado durante o build serve exclusivamente à automação de teste. O contêiner roda sem root, sem rede e sem montagens do host, com escrita apenas no armazenamento temporário necessário aos testes.

Ao gerar um projeto, ajuste `project.json`, escolha a imagem base adequada ao runtime e atualize o Dockerfile e `.dockerignore` em conjunto para incluir somente código, testes e arquivos necessários. O padrão inclui código Python em `src/` e testes de aplicação em `tests_app/`. Fixe versões das dependências e mantenha o lockfile do ecossistema sob revisão. Preserve o executor nativo enquanto ele for exigido pela governança. Rode os comandos Git de versionamento no host com os hooks instalados no clone real.

## Perfil com múltiplos serviços

Adicione `compose.yaml` quando a aplicação tiver dependências locais que precisem rodar juntas. Ative os serviços essenciais por padrão e use `profiles` para tarefas opcionais, como ferramentas de inspeção. Versione as imagens por digest e configure verificações de prontidão para dependências que precisem delas. Use um nome de projeto Compose distinto por clone quando houver risco de colisão. [Perfis do Compose](https://docs.docker.com/compose/how-tos/profiles/).

Use volumes nomeados para dados locais que devam sobreviver a recriações, isolados por projeto. Documente inicialização, backup e restauração antes de usar dados próprios do projeto. A recuperação do código vem do Git, e a recuperação de estado depende do backup do volume. Mantenha credenciais e configurações privadas fora da imagem, do contexto e do Git. Monte segredos individuais apenas no serviço que os consome e use valores sintéticos nos testes. As configurações de produção têm ciclo de implantação independente.

Adote Dev Containers quando houver uma necessidade concreta de executar ferramentas do editor na imagem. A base Docker e o executor de testes devem continuar utilizáveis pelo terminal e pelo CI.
