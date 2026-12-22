# Template de desenvolvimento

Fluxo Git com hooks locais, varredura de credenciais, testes e CI. O template usa Git e Python 3.11+ para a automação. A aplicação gerada pode usar outra linguagem. O núcleo funciona sem serviços de nuvem.

## Começar

Copie a árvore do template sem o diretório `.git`, ou use **Use this template** se ela estiver publicada como template. Na raiz do novo projeto, ajuste `project.json` e rode

```sh
python3 scripts/project.py init
python3 scripts/project.py install-hooks --download-gitleaks
python3 scripts/project.py doctor
python3 scripts/project.py test
```

O download integrado usa Linux x86-64. Em outro ambiente, instale Git, Python 3.11+ e Gitleaks 8.30.1 pelos canais oficiais, valide o pacote e use `install-hooks` sem a opção de download. As automações foram projetadas para shell POSIX. Consulte o [guia inicial](docs/novos-projetos.md) para configurar testes, branch e remoto.

## Desenvolver

Crie uma branch a partir da base remota atualizada. Faça os testes, revise apenas o que está preparado no índice e use o hook de segurança. Envie a branch de trabalho e abra um PR. Aguarde **Testes** e **Segurança** no evento do PR da revisão atual. Depois do merge, sincronize e confira a limpeza conforme o [AGENTS.md](AGENTS.md).

- [Configuração e limites no GitHub](docs/github.md)
- [Segurança e resposta a alertas](docs/seguranca.md)
- [Manutenção e diagnóstico](docs/manutencao.md)
- [Decisões e módulo opcional de infraestrutura](docs/decisoes.md)
- [Evidências da validação local](docs/validacao.md)
