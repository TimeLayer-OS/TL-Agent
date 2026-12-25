"""Offline CLI contract tests. The synthetic verifier performs no cryptography."""
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parent
STUB = r"""
from pathlib import Path
import stat
import sys

base = Path(__file__).resolve().parent
trust = base / "trust"
action = Path(sys.argv[-2])
(base / "called").write_text(str(action))
assert sys.argv[1:] == [
    "--wire", str(trust / "genesis.bin"), "12" * 32, "ab" * 32,
    str(trust / "pq.roster"), "cd" * 32, str(action),
    str(base / "receipt" / "response.txt"),
]
assert action != base / "original"
assert stat.S_IMODE(action.parent.stat().st_mode) == 0o700
assert action.stat().st_mode & 0o077 == 0
assert action.read_bytes() == (base / "expected").read_bytes()
mode = Path(sys.argv[-1]).read_text()
if mode == "change":
    action.chmod(0o600)
    action.write_bytes(b"changed")
if mode == "stderr":
    print("TL_NETWORK_VERIFIED", file=sys.stderr)
else:
    print("TL_NETWORK_VERIFIED" if mode != "suffix" else "TL_NETWORK_VERIFIED_BAD")
sys.exit(int(mode == "fail"))
"""


class NetworkTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.receipt = self.base / "receipt"
        self.trust = self.base / "trust"
        self.receipt.mkdir()
        self.trust.mkdir()
        self.response = self.receipt / "response.txt"
        self.response.write_text("ok")
        for name, pair in [("network.hex", "12"), ("genesis_pin.hex", "ab"), ("pin.hex", "cd")]:
            (self.trust / name).write_text(pair * 32 + "\n")
            (self.receipt / name).write_text("00" * 32)
        (self.trust / "genesis.bin").write_bytes(b"genesis")
        (self.trust / "pq.roster").write_bytes(b"roster")
        self.verifier = self.base / "tl-net-verify"
        self.verifier.write_text(f"#!{sys.executable} -B\n" + STUB)
        self.verifier.chmod(0o700)
        self.called = self.base / "called"
        self.flags = ["--receipt-dir", self.receipt, "--trust-dir", self.trust,
                      "--verifier", self.verifier]
        self.original = self.base / "original"
        self.cli = ROOT / "tl_agent.py"
        built = self.run_cli("build", ROOT / "example.json", self.original)
        self.assertEqual(built.returncode, 0, built.stderr)
        self.assertIn("STOP", built.stdout)
        self.original.write_bytes(self.original.read_bytes() + b" \r\n")
        self.command = ["inspect", self.original]
        (self.base / "expected").write_bytes(self.original.read_bytes())

    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-B", self.cli, *args], cwd=self.base,
                              capture_output=True, text=True, timeout=20)

    def rejected(self, flags):
        result = self.run_cli(*self.command, *flags)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertNotIn("TL_NETWORK_VERIFIED", result.stderr)

    def test_local_and_verified(self):
        local = self.run_cli(*self.command)
        self.assertEqual(local.returncode, 0, local.stderr)
        self.assertFalse(self.called.exists())
        self.assertIn("STOP", local.stdout)
        verified = self.run_cli(*self.command, *self.flags)
        self.assertEqual(verified.returncode, 0, verified.stderr)
        self.assertEqual(verified.stdout, local.stdout)
        self.assertIn("TL_NETWORK_VERIFIED\n", verified.stderr)
        self.assertFalse(Path(self.called.read_text()).exists())

    def test_partial_options(self):
        for mask in range(1, 7):
            flags = []
            for index in range(3):
                if mask & (1 << index):
                    flags.extend(self.flags[2 * index:2 * index + 2])
            self.rejected(flags)
        self.assertFalse(self.called.exists())

    def test_exit_marker_and_copy(self):
        for mode in ("fail", "stderr", "suffix", "change"):
            with self.subTest(mode=mode):
                self.response.write_text(mode)
                self.rejected(self.flags)
                self.assertFalse(Path(self.called.read_text()).exists())
                self.called.unlink()

    def test_untrusted_paths(self):
        packaged = self.receipt / self.verifier.name
        packaged.write_bytes(self.verifier.read_bytes())
        packaged.chmod(0o700)
        self.rejected(self.flags[:-1] + [packaged])
        self.rejected(self.flags[:-1] + [self.verifier.name])
        alias = self.base / "alias"
        alias.symlink_to(packaged)
        self.rejected(self.flags[:-1] + [alias])
        self.rejected(["--receipt-dir", self.receipt, "--trust-dir", self.receipt,
                       "--verifier", self.verifier])
        self.assertFalse(self.called.exists())

    def test_missing_or_invalid_inputs(self):
        pin = self.trust / "pin.hex"
        pin.write_text("z" * 64)
        self.rejected(self.flags)
        pin.unlink()
        self.rejected(self.flags)
        pin.symlink_to(self.receipt / pin.name)
        self.rejected(self.flags)
        pin.unlink()
        pin.write_text("cd" * 32)
        self.response.unlink()
        self.rejected(self.flags)
        self.assertFalse(self.called.exists())

    def test_invalid_content_stops_before_verifier(self):
        draft = json.loads(self.original.read_bytes())
        draft["execution"] = "RUN"
        self.original.write_text(json.dumps(draft))
        self.rejected(self.flags)
        self.assertFalse(self.called.exists())

    def test_local_status(self):
        db = self.base / "store.db"
        request = "1" * 32
        digest = sha256(b"example").hexdigest()
        conn = sqlite3.connect(db)
        with conn:
            conn.execute("CREATE TABLE receipts(request_id, sha256, status, commit_id)")
            conn.execute("CREATE TABLE reports(request_id, body)")
            conn.execute("INSERT INTO receipts VALUES (?, ?, 'APPLIED', ?)",
                         (request, digest, "2" * 32))
            conn.execute("INSERT INTO reports VALUES (?, ?)", (request, b"example"))
            conn.execute("INSERT INTO receipts VALUES (?, ?, 'DECLINED', ?)",
                         ("3" * 32, digest, "4" * 32))
        conn.close()
        before = db.read_bytes()
        for key, code, outcome in [(request, 0, "APPLIED"), ("3" * 32, 3, "DECLINED"),
                                   ("5" * 32, 4, "UNKNOWN")]:
            result = self.run_cli("status", db, key, digest)
            self.assertEqual(result.returncode, code)
            record = json.loads(result.stdout)
            self.assertEqual(record["outcome"], outcome)
            self.assertFalse(record["retry"])
            self.assertEqual(record["receipt"], "UNCONFIRMED")
        self.assertEqual(db.read_bytes(), before)
        self.assertFalse(self.called.exists())
