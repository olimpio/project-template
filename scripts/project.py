#!/usr/bin/env python3
"""Local development commands. Run from the root of the project."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from urllib.parse import urlsplit
from urllib.request import urlopen

VERSION = "8.30.1"
ARCHIVE_SHA = "551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb"
BINARY_SHA = "88f91962aa2f93ac6ab281d553b9e125f5197bbbce38f9f2437f7299c32e5509"
ROOT = Path.cwd()
CONFIG = ROOT / "project.json"
HOOKS = ("pre-commit", "pre-push", "reference-transaction")


def fail(message):
    raise SystemExit(message)


def git(*args, check=True):
    result = subprocess.run(["git", *args], capture_output=True)
    if check and result.returncode:
        fail(f"Git falhou em {args[0]}. Confira a configuração e o estado do clone.")
    return result


def value(*args):
    return os.fsdecode(git(*args).stdout.rstrip(b"\n"))


def root_required():
    if Path(value("rev-parse", "--show-toplevel")).resolve() != ROOT.resolve():
        fail("Execute na raiz do projeto.")


def settings():
    data = json.loads(CONFIG.read_text())
    if not isinstance(data, dict):
        fail("project.json deve conter um objeto.")
    for key in ("name", "base"):
        if not isinstance(data.get(key), str) or not data[key]:
            fail(f"Parâmetro obrigatório: {key}.")
    base = data["base"]
    verify_branch(base)
    remote = data.get("remote")
    if not isinstance(remote, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", remote):
        fail("Nome de remoto inválido.")
    return data


def verify_branch(branch):
    if not branch or branch.startswith("-") or git("check-ref-format", f"refs/heads/{branch}", check=False).returncode:
        fail("Nome de branch inválido.")


def valid_remote(url):
    """Accept credential-free HTTPS, GitHub SSH and explicit local fixtures."""
    if re.fullmatch(r"git@github\.com:[\w.-]+/[\w.-]+", url):
        return True
    parsed = urlsplit(url)
    return bool((parsed.scheme == "https" and parsed.hostname and not parsed.username
                 and not parsed.password and not parsed.query and not parsed.fragment)
                or (not parsed.scheme and Path(url).is_absolute() and Path(url).exists()))


def initialize(args):
    data = settings()
    if args.base and args.base != data["base"]:
        fail("Ajuste base em project.json antes da inicialização.")
    if args.url and not valid_remote(args.url):
        fail("Informe uma URL sem credenciais ou um caminho absoluto para um remoto local.")
    if git("rev-parse", "--is-inside-work-tree", check=False).returncode:
        git("init", "-b", data["base"])
    root_required()
    if args.url:
        current = git("remote", "get-url", data["remote"], check=False)
        if current.returncode:
            if (ROOT / ".git").exists() and data["remote"] in value("remote").splitlines():
                fail("O remoto existente precisa de verificação manual.")
            git("remote", "add", data["remote"], args.url)
        elif os.fsdecode(current.stdout.rstrip(b"\n")) != args.url:
            fail("O remoto já existe com outra URL. Configuração preservada.")
    print("Repositório local preparado.")


def git_path(path):
    return Path(value("rev-parse", "--path-format=absolute", "--git-path", path))


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def scanner_cache():
    return git_path("project-template-tools") / "gitleaks"


def scanner():
    cache = scanner_cache()
    if cache.exists():
        if digest(cache) != BINARY_SHA or not os.access(cache, os.X_OK):
            fail("Gitleaks local com integridade ou permissão inválida.")
        binary = str(cache)
    else:
        binary = shutil.which("gitleaks")
        if not binary:
            fail(f"Instale Gitleaks {VERSION} ou execute install-hooks --download-gitleaks.")
    result = subprocess.run([binary, "version"], capture_output=True, text=True)
    if result.returncode or result.stdout.strip().lstrip("v") != VERSION:
        fail(f"É necessário Gitleaks {VERSION}.")
    return binary


def download_scanner():
    if platform.system() != "Linux" or platform.machine() not in ("x86_64", "amd64"):
        fail("Download automático disponível para Linux x86-64. Instale a versão indicada no PATH.")
    target = scanner_cache()
    if target.exists():
        scanner()
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    filename = f"gitleaks_{VERSION}_linux_x64.tar.gz"
    url = f"https://github.com/gitleaks/gitleaks/releases/download/v{VERSION}/{filename}"
    with tempfile.TemporaryDirectory(dir=target.parent) as directory:
        archive = Path(directory, filename)
        with urlopen(url, timeout=30) as response, archive.open("wb") as out:
            shutil.copyfileobj(response, out)
        if digest(archive) != ARCHIVE_SHA:
            fail("Checksum do pacote Gitleaks inválido.")
        binary = Path(directory, "gitleaks")
        with tarfile.open(archive, "r:gz") as package, binary.open("wb") as out:
            with package.extractfile("gitleaks") as source:
                shutil.copyfileobj(source, out)
        if digest(binary) != BINARY_SHA:
            fail("Checksum do executável Gitleaks inválido.")
        binary.chmod(0o755)
        try:
            os.link(binary, target)
        except FileExistsError:
            scanner()


def hook_entries():
    if git("config", "--get", "core.hooksPath", check=False).returncode != 1:
        fail("core.hooksPath já está configurado. Integre os hooks existentes manualmente.")
    names = (*HOOKS, "pre-merge-commit", "pre-applypatch")
    for name in names:
        source = ROOT / "hooks" / (name if name in HOOKS else "pre-commit")
        yield source.read_bytes(), git_path("hooks/" + name)


def hook_present(data, target):
    return (not target.is_symlink() and target.is_file()
            and target.read_bytes() == data and os.access(target, os.X_OK))


def install(args):
    entries = list(hook_entries())
    for data, target in entries:
        if os.path.lexists(target) and not hook_present(data, target):
            fail(f"Hook existente preservado: {target.name}. Integre-o manualmente.")
    if args.download_gitleaks:
        download_scanner()
    scanner()
    for data, target in entries:
        if not hook_present(data, target):
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as out:
                out.write(data)
            target.chmod(0o755)
    print("Hooks instalados.")


def doctor(_args):
    settings()
    scanner()
    if any(not hook_present(data, target) for data, target in hook_entries()):
        fail("Há hooks ausentes ou divergentes. Confira install-hooks.")
    print("Configuração local, Gitleaks e hooks verificados.")


def bootstrap(args):
    install(args)
    doctor(args)
    if args.docker:
        raise SystemExit(subprocess.call(["sh", "scripts/dev-test.sh"]))
    run_tests(args)


def scan(mode, *args, data=None):
    binary = scanner()
    with tempfile.TemporaryDirectory() as directory:
        # An empty ignore file outside the checkout prevents repository-local suppressions.
        empty_ignore = Path(directory, "ignore")
        empty_ignore.touch()
        command = [
            binary, mode, "--config", str(ROOT / ".gitleaks.toml"), "--redact=100",
            "--ignore-gitleaks-allow", "--gitleaks-ignore-path", str(empty_ignore),
            "--no-banner", "--no-color", "--exit-code", "42", "--log-level", "error", *args,
        ]
        result = subprocess.run(command, input=data, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL)
    if result.returncode == 42:
        fail("Gitleaks encontrou possível credencial. Revise o conteúdo localmente.")
    if result.returncode:
        fail("A verificação Gitleaks falhou. Operação interrompida.")


def ignored_index(shared_only=False, env=None):
    flags = ["--exclude-per-directory=.gitignore"] if shared_only else ["--exclude-standard"]
    output = subprocess.check_output(["git", "ls-files", "-ci", "-z", *flags], env=env)
    if output:
        fail("O índice contém arquivos que as regras de exclusão proíbem.")


def scan_index(_args):
    ignored_index()
    for entry in git("ls-files", "--stage", "-z").stdout.split(b"\0"):
        if not entry:
            continue
        metadata, _ = entry.split(b"\t", 1)
        mode, oid, stage = metadata.split()
        if stage != b"0" or mode == b"160000":
            fail("Conflito ou submódulo fora da cobertura do scanner.")
        data = git("cat-file", "blob", oid.decode()).stdout
        if data.startswith((b"\xff\xfe", b"\xfe\xff")):
            data = data.decode("utf-16").encode()
        scan("stdin", "--max-archive-depth", "2", data=data)


def scan_history(args):
    ignored_index(shared_only=True)
    if value("rev-parse", "--is-shallow-repository") == "true":
        fail("A varredura de histórico requer um clone completo.")
    revisions = "--all" if args.all else "HEAD"
    scan("git", f"--log-opts={revisions} --full-history -m", ".")


def scan_directory(_args):
    scan("dir", "--max-archive-depth", "2", ".")


def protected_refs():
    return {"refs/heads/main", "refs/heads/" + settings()["base"]}


def pre_commit(args):
    if value("symbolic-ref", "HEAD") in protected_refs():
        fail("Commit bloqueado na base protegida. Crie uma branch de trabalho.")
    doctor(args)
    scan_index(args)


def pre_push(_args):
    doctor(_args)
    protected = protected_refs()
    commits = set()
    for line in sys.stdin:
        fields = line.split()
        if len(fields) != 4:
            fail("Entrada de pre-push inválida.")
        _, local, destination, _ = fields
        if destination in protected:
            base = destination.removeprefix("refs/heads/")
            fail(f"Push direto para {base} bloqueado. Use um pull request.")
        if not re.fullmatch(r"(?:[a-f0-9]{40}|[a-f0-9]{64})", local):
            fail("Identificador inválido no pre-push.")
        if set(local) != {"0"}:
            commits.add(value("rev-parse", "--verify", f"{local}^{{commit}}"))
    if commits:
        if value("rev-parse", "--is-shallow-repository") == "true":
            fail("O push requer histórico completo para verificação.")
        ignored_index(shared_only=True)
        revisions = " ".join(sorted(commits))
        scan("git", f"--log-opts={revisions} --full-history -m", ".")


def run_tests(_args):
    command = settings().get("tests")
    if not isinstance(command, list) or not command or not all(isinstance(a, str) and a for a in command):
        fail("Configure o executor de testes em project.json.")
    raise SystemExit(subprocess.call(command))


def github_repo(data):
    remote = value("remote", "get-url", data["remote"])
    match = re.fullmatch(r"(?:https://github\.com/|git@github\.com:)([\w.-]+/[\w.-]+?)(?:\.git)?", remote)
    if not match:
        fail("Configure um remoto GitHub sem credenciais na URL.")
    return match[1]


def api(endpoint):
    if not shutil.which("gh"):
        fail("Instale e autentique gh para consultar o GitHub.")
    result = subprocess.run(["gh", "api", endpoint], capture_output=True, text=True)
    if result.returncode:
        return None
    return json.loads(result.stdout)


def check_github(_args):
    data = settings()
    repo = github_repo(data)
    from urllib.parse import quote
    endpoint = f"repos/{repo}"
    branch = quote(data["base"], safe="")
    general = api(endpoint)
    if not general:
        fail("GitHub inconclusivo: confira acesso, autenticação e existência do remoto.")
    keys = ("visibility", "default_branch", "delete_branch_on_merge", "allow_merge_commit",
            "allow_squash_merge", "allow_rebase_merge", "allow_auto_merge")
    print(json.dumps({key: general.get(key) for key in keys}, indent=2))
    state = api(f"{endpoint}/branches/{branch}")
    classic = api(f"{endpoint}/branches/{branch}/protection")
    effective = api(f"{endpoint}/rules/branches/{branch}")
    if classic:
        print("Proteção clássica configurada. Confira aplicação, requisitos e bypass em Settings.")
        for key in ("required_status_checks", "required_pull_request_reviews", "enforce_admins",
                    "allow_force_pushes", "allow_deletions"):
            print(key, json.dumps(classic.get(key)))
    if isinstance(effective, list) and effective:
        print("Rulesets ativos retornados para a branch:")
        for rule in effective:
            print(rule.get("type"), json.dumps(rule.get("parameters", {})))
        print("Confira bypass e cobertura dos checks em Settings.")
    if state and state.get("protected") is False and effective == []:
        print("A API não indica proteção aplicada. Consulte Settings para distinguir regra ausente de Not enforced.")
    elif not classic and not effective:
        print("Proteção inconclusiva pela API. Confira Branches e Rulesets em Settings.")
    elif state and state.get("protected"):
        print("A API sinaliza proteção da branch. Valide a cobertura de PR, checks e bypass.")


def post_merge(args):
    data = settings()
    base, remote = data["base"], data["remote"]
    verify_branch(args.branch)
    if args.branch == base:
        fail("Informe uma branch de trabalho.")
    if git("status", "--porcelain").stdout:
        fail("A árvore deve estar limpa. Alterações preservadas.")
    head = f"refs/heads/{args.branch}"
    base_ref = f"refs/heads/{base}"
    tracking = f"refs/remotes/{remote}/{base}"
    before = git("show-ref", "--verify", "--hash", head, check=False)
    if args.delete and before.returncode == 0:
        if args.pr is None or args.pr <= 0:
            fail("Informe o número do PR integrado com --pr.")
        repo = github_repo(data)
        pr = api(f"repos/{repo}/pulls/{args.pr}")
        if not (pr and pr.get("merged")
                and pr["base"]["ref"] == base and pr["base"]["repo"]["full_name"].lower() == repo.lower()
                and pr["head"]["ref"] == args.branch
                and (pr["head"].get("repo") or {}).get("full_name", "").lower() == repo.lower()
                and pr["head"]["sha"].encode() == before.stdout.strip()):
            fail("O GitHub não confirmou merge do commit local para a base esperada.")
    git("fetch", "--prune", remote)
    git("switch", base)
    git("merge", "--ff-only", tracking)
    if value("rev-parse", base_ref) != value("rev-parse", tracking):
        fail("A base local diverge da referência remota. Branch preservada.")
    remote_branch = git("ls-remote", "--exit-code", "--heads", remote, head, check=False)
    if remote_branch.returncode not in (0, 2):
        fail("Estado da branch no remoto inconclusivo. Branch local preservada.")
    current = git("show-ref", "--verify", "--hash", head, check=False)
    if current.returncode:
        status = "branch local ausente"
    elif git("merge-base", "--is-ancestor", head, base_ref, check=False).returncode:
        status = "branch local preservada sem prova de ancestralidade"
    elif args.delete and before.returncode == 0 and current.stdout == before.stdout:
        git("branch", "-d", "--", args.branch)
        status = "branch local removida"
    else:
        status = "branch local integrada e preservada"
    print(f"Base sincronizada, {status}, branch remota "
          f"{'ausente' if remote_branch.returncode == 2 else 'presente'}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init")
    init.add_argument("--base")
    init.add_argument("--url")
    init.set_defaults(run=initialize)
    hooks = commands.add_parser("install-hooks")
    hooks.add_argument("--download-gitleaks", action="store_true")
    hooks.set_defaults(run=install)
    setup = commands.add_parser("bootstrap")
    setup.add_argument("--download-gitleaks", action="store_true")
    setup.add_argument("--docker", action="store_true")
    setup.set_defaults(run=bootstrap)
    cleanup = commands.add_parser("post-merge")
    cleanup.add_argument("branch")
    cleanup.add_argument("--delete", action="store_true")
    cleanup.add_argument("--pr", type=int)
    cleanup.set_defaults(run=post_merge)
    history = commands.add_parser("scan-history")
    history.add_argument("--all", action="store_true")
    history.set_defaults(run=scan_history)
    for name, run in (
        ("doctor", doctor), ("test", run_tests), ("check-github", check_github),
        ("pre-commit", pre_commit),
        ("scan-index", scan_index), ("scan-directory", scan_directory), ("pre-push", pre_push),
    ):
        commands.add_parser(name).set_defaults(run=run)
    args = parser.parse_args()
    try:
        if args.command != "init":
            root_required()
        args.run(args)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        fail(f"Operação interrompida ({type(error).__name__}). Confira ferramentas e configuração.")


if __name__ == "__main__":
    main()
