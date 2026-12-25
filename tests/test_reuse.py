"""Integration test with a fresh project, sterile Git config and a local remote."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
COMMAND = ["python3", "-I", "scripts/project.py"]


class ReuseTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.scratch = Path(scratch.name)
        self.project = self.scratch / "outro projeto"
        self.project.mkdir()
        self.remote = self.scratch / "remote.git"
        (self.scratch / "config").mkdir()
        self.env = {
            "PATH": os.environ["PATH"],
            "HOME": str(self.scratch / "config"),
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_AUTHOR_NAME": "Fixture",
            "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
            "GIT_COMMITTER_NAME": "Fixture",
            "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
            "PYTHONDONTWRITEBYTECODE": "1",
        }
        cache = subprocess.check_output(
            ["git", "rev-parse", "--path-format=absolute", "--git-path", "project-template-tools"],
            cwd=ROOT, text=True,
        ).strip()
        if Path(cache, "gitleaks").is_file():
            self.env["PATH"] = cache + os.pathsep + self.env["PATH"]
        for directory in ("hooks", "scripts", "profiles", ".github", "docs"):
            shutil.copytree(ROOT / directory, self.project / directory,
                            ignore=shutil.ignore_patterns("__pycache__"))
        for filename in (".gitignore", ".gitleaks.toml", "README.md", "AGENTS.md"):
            shutil.copyfile(ROOT / filename, self.project / filename)
        self.write("project.json", json.dumps({
            "name": "projeto-simulado", "base": "trunk", "remote": "central",
            "tests": ["python3", "-B", "profiles/python-unittest/run.py", "tests_app"],
        }))

    def write(self, name, content):
        path = self.project / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)

    def command(self, *args, expected=0, data=None):
        result = subprocess.run(args, cwd=self.project, env=self.env, text=True,
                                input=data, capture_output=True)
        self.assertEqual(result.returncode, expected, result.stderr)
        return result

    def cli(self, *args, **kwargs):
        return self.command(*COMMAND, *args, **kwargs)

    def git(self, *args, **kwargs):
        return self.command("git", *args, **kwargs)

    def test_end_to_end(self):
        self.cli("init", "--base", "trunk")
        self.assertEqual(self.git("symbolic-ref", "--short", "HEAD").stdout.strip(), "trunk")
        self.cli("doctor", expected=1)
        hook = self.project / ".git/hooks/pre-commit"
        self.write(".git/hooks/pre-commit", "#!/bin/sh\nexit 0\n")
        hook.chmod(0o755)
        original = hook.read_bytes()
        self.cli("install-hooks", expected=1)
        self.assertEqual(hook.read_bytes(), original)
        hook.rename(hook.with_suffix(".original"))
        self.cli("install-hooks")
        before = hook.stat().st_mtime_ns
        self.cli("install-hooks")
        self.assertEqual(hook.stat().st_mtime_ns, before)
        self.cli("doctor")
        push_hook = self.project / ".git/hooks/pre-push"
        push_hook.chmod(0o644)
        self.cli("doctor", expected=1)
        push_hook.chmod(0o755)
        self.write(".git/project-template-tools/gitleaks", "invalid")
        self.cli("doctor", expected=1)
        (self.project / ".git/project-template-tools/gitleaks").unlink()

        self.write("tests_app/__init__.py", "")
        self.cli("test", expected=1)
        self.write("tests_app/test_app.py", "import unittest\n\n"
                   "class AppTest(unittest.TestCase):\n"
                   "    def test_example(self):\n"
                   "        self.assertEqual(sum([2, 3]), 5)\n")
        self.cli("bootstrap")
        self.assertEqual(hook.stat().st_mtime_ns, before)
        self.git("add", ".")
        self.assertIn("Commit bloqueado", self.git("commit", "-qm", "Base", expected=1).stderr)
        self.git("switch", "-qc", "inicio")
        self.git("commit", "-qm", "Initial fixture")
        self.git("branch", "trunk")
        self.assertIn("Exclusão bloqueada", self.git("branch", "-D", "trunk", expected=128).stderr)
        self.git("switch", "-q", "trunk")
        self.git("clone", "-q", "--bare", ".", str(self.remote))
        self.cli("init", "--url", str(self.remote))
        self.cli("init", "--url", str(self.remote))
        self.cli("init", "--url", str(self.scratch), expected=1)
        self.assertEqual(self.git("remote", "get-url", "central").stdout.strip(), str(self.remote))
        self.git("fetch", "-q", "central")
        self.git("branch", "--set-upstream-to", "central/trunk")
        self.git("switch", "-qc", "docs/guia")

        synthetic = "TestOnly" + "5312086abcdef"
        self.write("sample.txt", 'api_' + f'key = "{synthetic}"\n')
        self.git("add", "sample.txt")
        self.write("sample.txt", "conteúdo limpo\n")
        rejected = self.git("commit", "-m", "Staged fixture", expected=1)
        self.assertIn("possível credencial", rejected.stderr)
        self.assertNotIn(synthetic, rejected.stderr + rejected.stdout)

        # Construct two commits using Git plumbing, retaining the staged fixture
        # in the intermediate tree and removing it in the later tree.
        dangerous_tree = self.git("write-tree").stdout.strip()
        intermediate = self.git("commit-tree", dangerous_tree, "-p", "HEAD",
                                "-m", "Intermediate fixture").stdout.strip()
        self.git("add", "sample.txt")
        clean_tree = self.git("write-tree").stdout.strip()
        clean_tip = self.git("commit-tree", clean_tree, "-p", intermediate,
                             "-m", "Clean tip").stdout.strip()
        self.git("branch", "fixture/history", clean_tip)
        self.git("push", "central", "fixture/history", expected=1)
        self.git("ls-remote", "--exit-code", "--heads", "central",
                 "refs/heads/fixture/history", expected=2)

        self.write(".env", "fixture local\n")
        self.git("add", "--force", ".env")
        rejected = self.git("commit", "-m", "Ignored fixture", expected=1)
        self.assertIn("regras de exclusão", rejected.stderr)
        self.git("restore", "--staged", ".env")
        (self.project / ".env").unlink()
        self.git("commit", "-qm", "Safe documentation")
        self.git("push", "-q", "-u", "central", "HEAD")
        for refspec in ("HEAD:trunk", "+HEAD:trunk", ":trunk"):
            rejected = self.git("push", "central", refspec, expected=1)
            self.assertIn("Push direto para trunk bloqueado", rejected.stderr)
        self.cli("scan-history")
        self.cli("post-merge", "docs/guia", "--delete", expected=1)

        # Simulate the server advancing the base to the tested feature tip.
        merged = self.git("rev-parse", "HEAD").stdout.strip()
        self.git("--git-dir", str(self.remote), "fetch", "-q", "--no-tags",
                 str(self.project), "refs/heads/docs/guia:refs/heads/trunk")
        self.git("update-ref", "refs/remotes/central/fixture/stale", merged)
        result = self.cli("post-merge", "docs/guia")
        self.assertIn("integrada e preservada", result.stdout)
        self.assertIn("branch remota presente", result.stdout)
        self.assertEqual(self.git("rev-list", "--left-right", "--count",
                                  "trunk...central/trunk").stdout.strip(), "0\t0")
        self.git("show-ref", "--verify", "--quiet",
                 "refs/remotes/central/fixture/stale", expected=1)
        self.assertIn("sem prova de ancestralidade",
                      self.cli("post-merge", "fixture/history").stdout)
        self.assertEqual(self.git("status", "--porcelain").stdout, "")
        self.assertIn("branch local ausente", self.cli("post-merge", "missing").stdout)


    def test_post_merge_preserves_branches_in_ambiguous_states(self):
        self.cli("init")
        self.git("add", ".")
        self.git("commit", "-qm", "Initial fixture")
        base = self.git("rev-parse", "HEAD").stdout.strip()
        self.git("clone", "-q", "--bare", ".", str(self.remote))
        self.cli("init", "--url", str(self.remote))

        self.git("switch", "-qc", "docs/squash")
        self.write("example.md", "Projeto simulado\n")
        self.git("add", "example.md")
        self.git("commit", "-qm", "Feature")
        feature = self.git("rev-parse", "HEAD").stdout.strip()
        self.git("switch", "-q", "trunk")
        self.write("example.md", "Projeto simulado\n")
        self.git("add", "example.md")
        self.git("commit", "-qm", "Squashed feature")
        self.git("--git-dir", str(self.remote), "fetch", "-q", "--no-tags",
                 str(self.project), "refs/heads/trunk:refs/heads/trunk")
        result = self.cli("post-merge", "docs/squash")
        self.assertIn("sem prova de ancestralidade", result.stdout)
        self.assertEqual(self.git("rev-parse", "docs/squash").stdout.strip(), feature)

        self.git("branch", "docs/occupied", base)
        worktree = self.scratch / "worktree"
        self.git("worktree", "add", "-q", str(worktree), "docs/occupied")
        result = self.cli("post-merge", "docs/occupied")
        self.assertIn("integrada e preservada", result.stdout)
        self.assertTrue((worktree / "README.md").exists())

        self.write("local.md", "Commit local da base\n")
        self.git("add", "local.md")
        self.git("commit", "-qm", "Local change")
        result = self.cli("post-merge", "docs/occupied", expected=1)
        self.assertIn("base local diverge", result.stderr)
        self.assertTrue((self.project / "local.md").exists())
        self.git("show-ref", "--verify", "refs/heads/docs/occupied")


if __name__ == "__main__":
    unittest.main()
