"""Check original commit message characters against an allowlist."""

from dataclasses import dataclass
from unicodedata import name

CHARACTER_PROFILE = "ascii-latin1-hangul"

ALLOWED_RANGES = (
  (0x0020, 0x007E),  # Printable ASCII
  # The Latin-1 ranges skip the multiplication and division signs.
  (0x00C0, 0x00D6),  # Latin-1 letters from À to Ö
  (0x00D8, 0x00F6),  # Latin-1 letters from Ø to ö
  (0x00F8, 0x00FF),  # Latin-1 letters from ø to ÿ
  # The Hangul Jamo ranges skip the fillers U+115F and U+1160.
  (0x1100, 0x115E),  # Hangul leading Jamo
  (0x1161, 0x11FF),  # Hangul medial and trailing Jamo
  (0xAC00, 0xD7A3),  # Assigned Hangul syllables
)


@dataclass(frozen=True)
class CharacterViolation:
  """An original character and its one-based position in the message."""

  line: int
  column: int
  character: str

  @property
  def description(self) -> str:
    return (
      f"U+{ord(self.character):04X} "
      f"{name(self.character, repr(self.character))}"
    )


def find_disallowed_character(message: str) -> CharacterViolation | None:
  """Return the first character outside the ASCII, Latin-1, Hangul profile."""
  for line_number, line in enumerate(message.split("\n"), start=1):
    for column, char in enumerate(line, start=1):
      if char == "\t":
        continue
      code_point = ord(char)
      if not any(lo <= code_point <= hi for lo, hi in ALLOWED_RANGES):
        return CharacterViolation(line_number, column, char)
  return None
