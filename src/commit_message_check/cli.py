"""Check a UTF-8 commit message file or standard input."""

import argparse
import sys
from pathlib import Path

from commit_message_check.characters import (
  CHARACTER_PROFILE,
  find_disallowed_character,
)
from commit_message_check.width import DEFAULT_MAX_WIDTH, check_width


def _positive_int(value: str) -> int:
  try:
    number = int(value)
  except ValueError as error:
    raise argparse.ArgumentTypeError("must be a positive integer") from error
  if number < 1:
    raise argparse.ArgumentTypeError("must be a positive integer")
  return number


def main(argv: list[str] | None = None) -> int:
  parser = argparse.ArgumentParser(description=__doc__)
  parser.add_argument(
    "file", metavar="FILE", nargs="?", default="-", help="use - for stdin"
  )
  parser.add_argument(
    "--scope",
    choices=("body", "all"),
    default="body",
    help="check the body or all message lines (default: body)",
  )
  parser.add_argument(
    "--max-width",
    type=_positive_int,
    default=DEFAULT_MAX_WIDTH,
    help=f"maximum display columns per line (default: {DEFAULT_MAX_WIDTH})",
  )
  parser.add_argument(
    "--ambiguous-width",
    type=int,
    choices=(1, 2),
    default=1,
    help="columns for East Asian Ambiguous characters (default: 1)",
  )
  parser.add_argument(
    "--characters",
    choices=("any", CHARACTER_PROFILE),
    default="any",
    help="allowed-character profile for the whole message (default: any)",
  )
  args = parser.parse_args(argv)

  source = "<stdin>" if args.file == "-" else args.file
  try:
    raw = (
      sys.stdin.buffer.read()
      if args.file == "-"
      else Path(source).read_bytes()
    )
    message = raw.decode("utf-8")
  except UnicodeDecodeError:
    print(f"{source}: commit message is not valid UTF-8", file=sys.stderr)
    return 1
  except OSError as error:
    print(f"commit-message-check: {error}", file=sys.stderr)
    return 2

  if args.characters == CHARACTER_PROFILE:
    disallowed = find_disallowed_character(message)
    if disallowed is not None:
      print(
        f"{source}:{disallowed.line}:{disallowed.column}: "
        f"disallowed character {disallowed.description}",
        file=sys.stderr,
      )
      return 1

  violations = check_width(
    message,
    max_width=args.max_width,
    ambiguous_width=args.ambiguous_width,
    scope=args.scope,
  )
  for violation in violations:
    print(
      f"{source}:{violation.line}: line spans {violation.width} display "
      f"columns (limit {args.max_width})",
      file=sys.stderr,
    )
  return int(bool(violations))
