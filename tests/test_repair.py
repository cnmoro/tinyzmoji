import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tinyzmoji import repair


class RepairTests(unittest.TestCase):
    def test_mixed_text_and_adjacent_candidates(self):
        self.assertEqual(
            repair("AÃ§Ã£o; São Paulo\r\nFranÃ§a / 日本 / â€”\t"),
            "Ação; São Paulo\r\nFrança / 日本 / —\t",
        )

    def test_all_codec_pairs(self):
        for outer in ("cp1252", "latin1"):
            for inner in ("cp1252", "latin1"):
                with self.subTest(outer=outer, inner=inner):
                    source = "Ação • ð"
                    damaged = source.encode().decode(inner).encode().decode(outer)
                    self.assertEqual(repair(damaged), source)

    def test_double_latin1_emoji_with_intermediate_controls(self):
        damaged = "📄".encode().decode("latin1").encode().decode("latin1")
        self.assertEqual(repair(damaged), "📄")

    def test_mixed_codecs_and_cp1252_undefined_byte_passthrough(self):
        self.assertEqual(repair("â€œmenuâ€\x9d — â\x80\x94"), "“menu” — —")

    def test_clean_and_declined_candidates(self):
        for source in (
            "", "plain text", "Olé — 東京", "Ã", "â€", "À¯", "í\xa0\x80",
            "ô\x90\x80\x80", "Â\xa0", "Â\x85", "ï¿½", "â€\x94", "\ud800",
        ):
            with self.subTest(source=source):
                self.assertEqual(repair(source), source)

    def test_ambiguous_literal_sequence(self):
        self.assertEqual(repair("literal Ã©"), "literal é")


class CliTests(unittest.TestCase):
    def command(self, *arguments, data=None):
        return subprocess.run(
            [sys.executable, "-m", "tinyzmoji", *arguments],
            input=data,
            capture_output=True,
            check=False,
        )

    def test_stdin_preserves_line_endings(self):
        result = self.command(data="JoÃ£o\r\nSão Paulo".encode())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "João\r\nSão Paulo".encode())

    def test_file_input_leaves_source_untouched(self):
        with tempfile.TemporaryDirectory(dir=os.getcwd()) as directory:
            path = Path(directory) / "origem.txt"
            source = "relatÃ³rio\n".encode()
            path.write_bytes(source)
            result = self.command(str(path))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, "relatório\n".encode())
            self.assertEqual(path.read_bytes(), source)

    def test_invalid_utf8_fails_without_stdout(self):
        result = self.command(data=b"\xff")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, b"")
        self.assertIn(b"tinyzmoji:", result.stderr)
