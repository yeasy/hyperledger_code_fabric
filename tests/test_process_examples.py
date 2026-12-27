"""Check the commands and state transitions in the two Fabric walkthroughs."""
import json
from pathlib import Path
import re
import shlex
import unittest


ROOT = Path(__file__).resolve().parents[1]


def command(folder, name, prefix):
    page = (folder / (name + ".md")).read_text()
    line, = [line for line in page.splitlines() if line.startswith(prefix)]
    return shlex.split(line)


class Walkthrough(unittest.TestCase):
    def test_index_links_are_usable_without_bundling_summary(self):
        for root in (ROOT, ROOT / "en"):
            page = (root / "README.md").read_text()
            self.assertNotRegex(page, r"\]\((?:\./)?SUMMARY\.md\)")

    def test_admin_commands_target_the_same_node(self):
        for root in (ROOT, ROOT / "en"):
            with self.subTest(root=root):
                join, query = [command(root / "process", "channel_create", "osnadmin channel " + op)
                               for op in ("join", "list")]
                for key in ("--channelID", "-o", "--ca-file", "--client-cert", "--client-key"):
                    self.assertIn(key, query)
                    self.assertEqual(join[join.index(key) + 1], query[query.index(key) + 1])

    def test_raft_expansion_tracks_the_nonvoting_node_before_promotion(self):
        for root in (ROOT, ROOT / "en"):
            page = (root / "process/channel_create.md").read_text()
            with self.subTest(root=root):
                self.assertRegex(page, r"`follower`[^\n]*`active`[^\n]*`height`")
                self.assertRegex(page, r"`consensusRelation`[^\n]*(?:变为|changes to) `consenter`")

    def test_basic_sample_call_and_query(self):
        for root in (ROOT, ROOT / "en"):
            with self.subTest(root=root):
                folder = root / "process"
                calls = [command(folder, "cc_" + op, "peer chaincode " + op)
                         for op in ("invoke", "query")]
                create, read = [json.loads(c[c.index("-c") + 1])["Args"] for c in calls]
                self.assertEqual(6, len(create))
                self.assertEqual("CreateAsset", create[0])
                self.assertGreater(int(create[3]), 0)
                self.assertGreater(int(create[5]), 0)
                self.assertNotRegex(create[1], r"^asset[1-6]$")  # seeded by InitLedger
                self.assertEqual(["ReadAsset", create[1]], read)

    def test_valid_transaction_can_have_an_empty_write_set(self):
        for root in (ROOT, ROOT / "en"):
            with self.subTest(root=root):
                folder = root / "process"
                page = (folder / "cc_invoke.md").read_text()
                figure = (folder / "_images/gateway_invoke.svg").read_text()
                self.assertRegex(page, r"(?i)`VALID`[^\n]*(写集为空|empty write set)")
                self.assertNotRegex(figure, r"世界状态已更新|world state updated")

    def test_bundle_and_validation_limits(self):
        for root in (ROOT, ROOT / "en"):
            folder = root / "process"
            with self.subTest(root=root, step="ccaas"):
                page = (folder / "cc_install.md").read_text()
                self.assertRegex(page, r"ccaas_builder[^\n]*META-INF/statedb")
            page = (folder / "peer_commit.md").read_text()
            with self.subTest(root=root, step="txid"):
                self.assertRegex(page, r"`txidArray`[^\n]*`DUPLICATE_TXID`")
            with self.subTest(root=root, step="mvcc"):
                self.assertRegex(page, r"(?:最多一笔|at most one)[^\n]*")
                self.assertNotRegex(page, r"只有第一笔有效|only the first is valid")
