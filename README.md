# Template de desenvolvimento

Fluxo Git com hooks locais, varredura de credenciais, testes e CI. O template usa Git e Python 3.11+ para a automação. A aplicação gerada pode usar outra linguagem. O núcleo funciona sem serviços de nuvem.

## Começar

Copie a árvore do template sem o diretório `.git`, ou use **Use this template** se ela estiver publicada como template. Na raiz do novo projeto, ajuste `project.json` e rode

```sh
python3 scripts/project.py init
python3 scripts/project.py bootstrap --download-gitleaks --docker
```

Use Docker Engine no Ubuntu ou Docker Desktop com backend WSL 2 no Windows. Instale Git e Python 3.11+ no host que opera o clone. O bootstrap verifica a configuração local, instala os hooks e executa os testes do projeto na imagem versionada. O download integrado do Gitleaks usa Linux x86-64. Em outro ambiente POSIX, instale e verifique o Gitleaks 8.30.1 pelos canais oficiais e rode `bootstrap` sem a opção de download. Consulte o [guia inicial](docs/novos-projetos.md) para configurar testes, branch e remoto.

## Desenvolver

Crie uma branch a partir da base remota atualizada. Rode `sh scripts/dev-test.sh` depois de editar e `python3 scripts/project.py test` antes de cada commit. Siga as verificações do [AGENTS.md](AGENTS.md) para preparar o índice, publicar a branch e abrir um PR. Aguarde **Testes** (suíte nativa e Docker) e **Segurança** no evento do PR da revisão atual. Após a integração, use o procedimento de limpeza do mesmo guia.

- [Protocolo de Segurança Operacional DELFOS v1.0](docs/protocolo-delfos.md)
- [Ambiente Docker e perfis opcionais](docs/docker.md)
- [Estações, workspaces e retomada](docs/continuidade.md)
- [Configuração e limites no GitHub](docs/github.md)
- [Segurança e resposta a alertas](docs/seguranca.md)
- [Manutenção e diagnóstico](docs/manutencao.md)
- [Decisões e módulo opcional de infraestrutura](docs/decisoes.md)
- [Evidências da validação local](docs/validacao.md)
