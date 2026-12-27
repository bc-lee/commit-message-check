"""Measure the logical display width of selected commit message lines."""

import re
import unicodedata
from dataclasses import dataclass
from typing import Literal

Scope = Literal["body", "all"]
AmbiguousWidth = Literal[1, 2]
DEFAULT_MAX_WIDTH = 72
TAB_WIDTH = 8
URL = re.compile(r"\bhttps?://\S+", re.IGNORECASE)
TRAILER = re.compile(r"(?:BREAKING CHANGE|[\w-]+)(?:: | #)\S")


@dataclass(frozen=True)
class WidthViolation:
  """The measured width and original one-based line number."""

  line: int
  width: int


def display_width(text: str, *, ambiguous_width: AmbiguousWidth = 1) -> int:
  """Measure text in logical columns after NFC normalization."""
  width = 0
  for char in unicodedata.normalize("NFC", text):
    if char == "\t":
      width += TAB_WIDTH - width % TAB_WIDTH
      continue
    if unicodedata.category(char) in {"Mn", "Me", "Cf", "Cc"}:
      continue
    east_asian = unicodedata.east_asian_width(char)
    if east_asian in {"W", "F"}:
      width += 2
    elif east_asian == "A":
      width += ambiguous_width
    else:
      width += 1
  return width


def _body_end(lines: list[str]) -> int:
  """Find the end of the body, excluding a final trailer paragraph."""
  last_paragraph = len(lines) - 1
  while last_paragraph > 1 and lines[last_paragraph - 1]:
    last_paragraph -= 1
  if last_paragraph > 1 and TRAILER.match(lines[last_paragraph]):
    return last_paragraph
  return len(lines)


def check_width(
  message: str,
  *,
  max_width: int = DEFAULT_MAX_WIDTH,
  ambiguous_width: AmbiguousWidth = 1,
  scope: Scope = "body",
) -> list[WidthViolation]:
  """Report lines exceeding the inclusive limit in the selected scope."""
  normalized_message = message.replace("\r\n", "\n")
  lines = normalized_message.rstrip("\n").split("\n")
  if scope == "body":
    selected_lines = enumerate(lines[1 : _body_end(lines)], start=2)
  else:
    selected_lines = enumerate(lines, start=1)

  violations = []
  for line_number, text in selected_lines:
    if scope == "body":
      text = URL.sub("", text)
    width = display_width(text, ambiguous_width=ambiguous_width)
    if width > max_width:
      violations.append(WidthViolation(line_number, width))
  return violations
