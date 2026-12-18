import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "skills/bambu-resume/scripts"))
import resume
import summary

SAMPLE = (HERE / "sample.txt").read_text(encoding="utf8")


def build(text=SAMPLE, base=10):
    lines = text.splitlines()
    return resume.draft(lines, resume.index(lines), 1, base, 16, 70, 245)


class Tests(unittest.TestCase):
    def test_roundtrip(self):
        out = build()
        a = resume.trace(SAMPLE.split("; MACHINE_END")[0].splitlines(), 10, False)
        b = resume.trace(out, 10, True)
        self.assertEqual(a["path_digest"], b["path_digest"])
        self.assertEqual(
            (b["depositions"], b["layers"], b["peak_z"], b["final_position_z"]),
            (3, 2, 15, 12.22),
        )
        self.assertIn("G1 Z-1.344 F60", out)
        self.assertIn("G1 Z-0.28 F3000", out)
        self.assertEqual(b["last_deposition_z"], 10.22)
        self.assertIn("M211 X1 Y1 Z1", out)
        self.assertFalse(
            any(
                l.startswith(("T", "G28", "G29", "M620", "M621", "M211 X0"))
                for l in out
            )
        )

    def test_changed_z_changes_digest(self):
        out = build()
        initial = resume.trace(out, 10, True)
        out[out.index("G1 Z-1.344 F60")] = "G1 Z-1.345 F60"
        self.assertNotEqual(
            initial["path_digest"], resume.trace(out, 10, True)["path_digest"]
        )

    def test_reject(self):
        for cmd in [
            "T1",
            "G28",
            "M211 X0 Y0 Z0",
            "G92 Z0",
            "M620 S1A",
            "M971",
            "M82",
            "G1 X181 Y90",
            "G1 X0 Y10 Z12",
            "G1 E30",
            "G1 XNaN Y1",
            "M104 S245",
            "G1 X2 X3 Y1",
        ]:
            with self.subTest(cmd=cmd), self.assertRaises(ValueError):
                build(SAMPLE.replace("G17", cmd))

    def test_bad_inputs(self):
        for a, b in [
            ("G90", "G91"),
            ("M83", "M82"),
            ("10.22", "10.01"),
            ("PETG", "PLA"),
            ("BLOCK_END", ""),
            ("G1 Z10.22", "G1 Z11"),
            ("number: 2", "number: 1"),
        ]:
            with self.subTest(a=a), self.assertRaises(ValueError):
                build(SAMPLE.replace(a, b))
        with self.assertRaises(ValueError):
            build(base=10.1)

    def test_inspection(self):
        lines = SAMPLE.replace("G17", "T1").splitlines()
        r = resume.inspect(lines, resume.index(lines), 2)
        self.assertEqual(r["previous_z"], 10.1)
        self.assertEqual(r["events_line_command_count"], [[20, "T1", 0]])
        self.assertIn("T1", summary.render(r))

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "source.review.txt"
            p.write_text(SAMPLE, encoding="utf8")
            argv = [
                "resume",
                str(p),
                "--layer",
                "1",
                "--base",
                "10",
                "--first-line",
                "16",
                "--bed",
                "70",
                "--nozzle",
                "245",
                "--draft",
                str(p),
            ]
            with (
                patch.object(sys, "argv", argv),
                patch("sys.stderr"),
                self.assertRaises(SystemExit),
            ):
                resume.main()
            self.assertEqual(p.read_text(encoding="utf8"), SAMPLE)


if __name__ == "__main__":
    unittest.main()
