import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


def run_cli(
  *options: str, stdin: bytes = b""
) -> subprocess.CompletedProcess[bytes]:
  return subprocess.run(
    [sys.executable, "-m", "commit_message_check", *options],
    input=stdin,
    capture_output=True,
    check=False,
  )


class CliTest(unittest.TestCase):
  def test_stdin_and_default_body_scope(self):
    message = ("x" * 74 + "\n\n" + "한" * 37).encode()
    result = run_cli(stdin=message)
    self.assertEqual(result.returncode, 1)
    self.assertEqual(result.stdout, b"")
    self.assertEqual(
      result.stderr, b"<stdin>:3: line spans 74 display columns (limit 72)\n"
    )

  def test_default_body_scope_excludes_crlf_trailer(self):
    message = b"Title\r\n\r\nBody\r\n\r\nRefs: " + b"a" * 75 + b"\r\n"
    result = run_cli(stdin=message)
    self.assertEqual(result.returncode, 0, result.stderr)

  def test_all_scope_ambiguous_width_and_wrap_limit(self):
    message = "¡" * 37
    self.assertEqual(
      run_cli("--scope", "all", "-", stdin=message.encode()).returncode, 0
    )
    result = run_cli(
      "--scope", "all", "--ambiguous-width", "2", stdin=message.encode()
    )
    self.assertEqual(result.returncode, 1)
    self.assertIn(b"<stdin>:1: line spans 74", result.stderr)
    result = run_cli(
      "--scope",
      "all",
      "--ambiguous-width",
      "2",
      "--max-width",
      "74",
      stdin=message.encode(),
    )
    self.assertEqual(result.returncode, 0)

  def test_file_character_diagnostics_and_raw_line_endings(self):
    with tempfile.TemporaryDirectory() as directory:
      path = Path(directory) / "message file"
      path.write_bytes(b"Title\r\n\r\nBody\r\n")
      result = run_cli("--characters", "ascii-latin1-hangul", str(path))
      self.assertEqual(result.returncode, 1)
      self.assertIn(
        f"{path}:1:6: disallowed character U+000D".encode(), result.stderr
      )
      self.assertEqual(run_cli(str(path)).returncode, 0)

  def test_invalid_utf8_is_a_policy_failure(self):
    result = run_cli(stdin=b"Title\n\n\xff")
    self.assertEqual(result.returncode, 1)
    self.assertIn(b"<stdin>: commit message is not valid UTF-8", result.stderr)

  def test_invalid_arguments_and_io_errors(self):
    for argument in ("0", "-5", "text"):
      with self.subTest(argument=argument):
        result = run_cli("--max-width", argument)
        self.assertEqual(result.returncode, 2)
        self.assertIn(b"must be a positive integer", result.stderr)
    with tempfile.TemporaryDirectory() as directory:
      result = run_cli(str(Path(directory) / "missing"))
    self.assertEqual(result.returncode, 2)
    self.assertIn(b"missing", result.stderr)
