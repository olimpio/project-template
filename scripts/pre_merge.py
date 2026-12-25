"""Conferência somente leitura. Execute na raiz do clone com o número do PR."""
import json
import re
import subprocess
import sys


def require(condition, reason):
    if not condition:
        sys.exit(f"Pré-merge bloqueado. {reason}")


def output(*args):
    return subprocess.check_output(args, text=True, timeout=45).strip()


def configuration():
    import project
    project.root_required()
    project.doctor(None)
    data = project.settings()
    return project.github_repo(data), data["base"], {"Testes", "Segurança"}


def verify(api, number, base, branch, sha, required):
    def revision():
        pr = api(f"pulls/{number}")
        require(pr["state"] == "open" and pr["draft"] is False and
                pr["base"]["ref"] == base and pr["head"]["ref"] == branch and
                pr["head"]["sha"] == sha and pr["head"]["repo"]["id"] == pr["base"]["repo"]["id"],
                "Confira PR, rascunho, origem, base, branch e SHA.")
        return pr["base"]["sha"]

    base_sha = revision()
    subprocess.run(["git", "merge-base", "--is-ancestor", base_sha, sha], check=True)

    def latest():
        page = api(f"actions/workflows/ci.yml/runs?event=pull_request&head_sha={sha}&per_page=100")
        runs = page["workflow_runs"]
        require(runs and len(runs) == page["total_count"], "Execuções ausentes ou incompletas.")
        run = max(runs, key=lambda item: item["id"])
        require(run["event"] == "pull_request" and run["head_sha"] == sha and
                run["head_branch"] == branch and run["path"] == ".github/workflows/ci.yml" and
                any(pr["number"] == number and pr["base"]["sha"] == base_sha and
                    pr["head"]["sha"] == sha for pr in run["pull_requests"]),
                "Execução sem vínculo com a revisão atual do PR.")
        require(run["status"] == "completed" and run["conclusion"] == "success",
                "CI incompleta ou sem sucesso.")
        return run["id"], run["run_attempt"]

    run, attempt = latest()
    page = api(f"actions/runs/{run}/attempts/{attempt}/jobs?per_page=100")
    jobs = page["jobs"]
    require(len(jobs) == page["total_count"] and required <= {j["name"] for j in jobs} and
            all(j["status"] == "completed" and j["conclusion"] == "success" for j in jobs),
            "Checks ausentes, incompletos ou sem sucesso.")
    require(latest() == (run, attempt) and revision() == base_sha,
            "Execução ou base mudou durante a consulta.")
    return base_sha, run, attempt


def report(number, sha, required, result):
    base_sha, run, attempt = result
    print(f"PR #{number} | base {base_sha} | HEAD {sha} | pull_request {run}/{attempt}")
    print("Checks aprovados:", ", ".join(sorted(required)))


def main():
    require(len(sys.argv) == 2 and re.fullmatch("[1-9][0-9]*", sys.argv[1]),
            "Informe o número do PR.")
    repo, base, required = configuration()
    require(not output("git", "status", "--porcelain"), "Há alterações locais.")
    branch = output("git", "symbolic-ref", "--short", "HEAD")
    require(branch not in {base, "main"}, "Use a branch de trabalho.")
    sha = output("git", "rev-parse", "HEAD")

    def api(path):
        return json.loads(output("gh", "api", "--hostname", "github.com", f"repos/{repo}/{path}"))

    number = int(sys.argv[1])
    result = verify(api, number, base, branch, sha, required)
    require(output("git", "symbolic-ref", "--short", "HEAD") == branch and
            output("git", "rev-parse", "HEAD") == sha and not output("git", "status", "--porcelain"),
            "O clone mudou durante a consulta.")
    report(number, sha, required, result)


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
        sys.exit("Pré-merge inconclusivo. Confira Git, ancestralidade, gh e acesso ao GitHub.")
