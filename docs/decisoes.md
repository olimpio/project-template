# Decisões de projeto

| Classificação | Decisão |
|---|---|
| Universal | Trabalhar por branch e PR, registrar checkpoints na branch e contexto no PR, validar o índice e o histórico, aguardar checks da revisão atual, manter instalação reproduzível por clone e sincronizar sem reescrever histórico. |
| Condicional | Escolher runtime, executor, Docker Engine no Linux ou Docker Desktop com suporte de WSL 2, exclusões da tecnologia, método de merge e proteção disponível no plano do servidor. |
| Específica | Manter aplicação, modelos de interação, testes de domínio, pacotes publicados e guias de operação específicos em seu projeto. |
| Sensível | Provisionar identidade, credenciais, permissões e segredos no destino autorizado. Manter esses dados fora de templates, logs e fixtures. |

## Módulo opcional de infraestrutura

Em um pacote documental independente, o guia AWS pode cobrir inventário de runtime e ponto de entrada, lista explícita de arquivos do artefato, validação na versão do runtime, gestão de segredos com privilégio mínimo, backup verificado por checksum, comparação entre código publicado e revisão, smoke test por estágio e diagnóstico por identificador de invocação em logs. Registre ambiente, permissões, aprovações e recuperação no projeto que opera a infraestrutura.

Guarde identificadores privados, logs, backups, perfis de autenticação e o estado de cada ambiente no material operacional privado. CI valida código e segurança. CD pertence ao módulo de implantação e depende de autorização própria.

## Ambiente de desenvolvimento Docker

Docker é o padrão do ecossistema para fixar runtimes e insumos de forma comum entre projetos. O perfil inicial usa uma imagem e um comando de teste. O WSL 2 sustenta o Docker Desktop e o shell Linux para os hooks no Windows. Git e verificação do índice continuam no host. Consulte os [perfis e critérios de extensão](docker.md).
