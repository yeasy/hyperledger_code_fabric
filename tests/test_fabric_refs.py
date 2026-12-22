"""Check the source reference checker against a small stand-in repository."""

import subprocess
import tempfile
import unittest
from pathlib import Path

from check_fabric_refs import check_page


SOURCE = """package endorser

type Endorser struct {
}

func (e *Endorser) ProcessProposal() {
}

func UnpackProposal() {
}
"""


class FabricRefsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.fabric = Path(cls.directory.name)
        (cls.fabric / "core").mkdir()
        (cls.fabric / "core/endorser.go").write_text(SOURCE, encoding="utf-8")
        (cls.fabric / "docs/source").mkdir(parents=True)
        (cls.fabric / "docs/source/index.md").write_text("index\n", encoding="utf-8")
        identity = ["-c", "user.name=test", "-c", "user.email=test@example.com"]
        for command in (["init", "-q"], ["add", "."],
                        [*identity, "-c", "commit.gpgsign=false", "commit", "-qm", "source"],
                        ["-c", "tag.gpgsign=false", "tag", "v3.1.5"]):
            subprocess.run(["git", "-C", str(cls.fabric), *command], check=True)

    def errors(self, body, label="> 源码版本：Fabric v3.1.5"):
        return check_page(f"{label}\n\n{body}\n", self.fabric)[2]

    def test_accepts_existing_references(self):
        body = "`core/endorser.go` `core/endorser.go#Endorser.ProcessProposal()` `UnpackProposal()` `Endorser.ProcessProposal()` `docs/source`"
        self.assertEqual(self.errors(body), [])
        self.assertEqual(self.errors(body, "> Source version: Fabric v3.1.5"), [])

    def test_reports_wrong_references(self):
        for ref in ("core/missing.go", "core/missing.go#UnpackProposal()", "core/endorser.go#SimulateProposal()",
                    "core/endorser.go#Peer.ProcessProposal()", "ValidateProposalMessage()", "core/missing", "docs/missing.md"):
            self.assertEqual(len(self.errors(f"`core/endorser.go` `{ref}`")), 1, ref)

    def test_reports_missing_tag_and_unreferenced_page(self):
        self.assertEqual(len(self.errors("`UnpackProposal()`", "> 源码版本：Fabric v9.9.9")), 1)
        self.assertEqual(len(self.errors("text")), 1)

    def test_ignores_slashes_outside_the_source_tree(self):
        self.assertEqual(self.errors("`core/endorser.go` `peer/Propose` `/Channel/Application/Writers`"), [])

    def test_skips_pages_without_an_exact_release(self):
        self.assertIsNone(check_page("> 源码版本：Fabric 1.4 及更早版本，待更新\n", self.fabric))


if __name__ == "__main__":
    unittest.main()
