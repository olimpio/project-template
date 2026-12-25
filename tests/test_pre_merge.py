"""Simula apenas Git e consultas de leitura, sem credenciais nem rede."""
from unittest import TestCase, mock
from pathlib import Path
import sys

with mock.patch.object(sys, "path", [str(Path(__file__).resolve().parents[1]), *sys.path]):
    from scripts import pre_merge


class Checks(TestCase):
    def setUp(self):
        self.pr = {"state": "open", "draft": False,
                   "head": {"ref": "work", "sha": "a", "repo": {"id": 1}},
                   "base": {"ref": "main", "sha": "b", "repo": {"id": 1}}}
        self.run_data = {"id": 20, "run_attempt": 2, "event": "pull_request",
                         "head_sha": "a", "head_branch": "work", "path": ".github/workflows/ci.yml",
                         "pull_requests": [{"number": 3, **self.pr}],
                         "status": "completed", "conclusion": "success"}
        self.jobs = [{"name": name, "status": "completed", "conclusion": "success"}
                     for name in ("test", "scan")]

    def api(self, path):
        if path == "pulls/3":
            return self.pr
        if path.startswith("actions/workflows/ci.yml/runs?event=pull_request&head_sha=a&"):
            return {"total_count": 2, "workflow_runs": [dict(self.run_data, id=19, conclusion="success"),
                                                        self.run_data]}
        self.assertEqual(path, "actions/runs/20/attempts/2/jobs?per_page=100")
        return {"total_count": len(self.jobs), "jobs": self.jobs}

    def verify(self):
        with mock.patch("subprocess.run") as git:
            result = pre_merge.verify(self.api, 3, "main", "work", "a", {"test", "scan"})
            self.assertEqual(result, ("b", 20, 2))
            git.assert_called_once_with(["git", "merge-base", "--is-ancestor", "b", "a"], check=True)

    def test_current(self):
        self.verify()

    def test_draft_or_unpublished(self):
        for change in ({"draft": True}, {"head": dict(self.pr["head"], sha="old")}):
            with mock.patch.dict(self.pr, change), self.assertRaises(SystemExit):
                self.verify()

    def test_local_change(self):
        with mock.patch("sys.argv", ["pre_merge.py", "3"]), \
                mock.patch.object(pre_merge, "configuration", return_value=("org/repo", "main", set())), \
                mock.patch.object(pre_merge, "verify", return_value=("b", 20, 2)), \
                mock.patch.object(pre_merge, "output", side_effect=["", "work", "a", "work", "new"]):
            with self.assertRaisesRegex(SystemExit, "clone mudou"):
                pre_merge.main()

    def test_wrong_run(self):
        for key, value in (("event", "push"), ("head_sha", "old"), ("pull_requests", []),
                           ("status", "queued"), ("conclusion", "failure")):
            with self.subTest(key=key), mock.patch.dict(self.run_data, {key: value}):
                with self.assertRaises(SystemExit):
                    self.verify()

    def test_jobs(self):
        for result in ("skipped", "cancelled", "failure", None):
            self.jobs[0]["conclusion"] = result
            with self.assertRaises(SystemExit):
                self.verify()
        self.jobs.pop(0)
        with self.assertRaises(SystemExit):
            self.verify()

    def test_base_changed(self):
        with mock.patch.object(self, "api", side_effect=[self.pr,
                {"total_count": 1, "workflow_runs": [self.run_data]},
                {"total_count": 2, "jobs": self.jobs},
                {"total_count": 1, "workflow_runs": [self.run_data]},
                dict(self.pr, base=dict(self.pr["base"], sha="new"))]):
            with self.assertRaises(SystemExit):
                self.verify()
