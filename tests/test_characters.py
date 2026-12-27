import unittest

from commit_message_check.characters import (
  CharacterViolation,
  find_disallowed_character,
)


class CharacterCheckTest(unittest.TestCase):
  def test_printable_ascii_and_supported_letters(self):
    self.assertIsNone(find_disallowed_character("ABC ~éÿ\n\t한글 가"))

  def test_reports_the_first_original_code_point_and_position(self):
    violation = find_disallowed_character("Title\n\n한¡\u0301")
    self.assertEqual(violation, CharacterViolation(3, 2, "¡"))
    assert violation is not None
    self.assertEqual(violation.description, "U+00A1 INVERTED EXCLAMATION MARK")

  def test_checks_before_normalization_or_url_exemption(self):
    for message, violation in [
      ("cafe\u0301", CharacterViolation(1, 5, "\u0301")),
      ("Subject\n\nhttps://example.test/¡", CharacterViolation(3, 22, "¡")),
      ("Subject\n\nRefs: ¡", CharacterViolation(3, 7, "¡")),
    ]:
      with self.subTest(message=message):
        self.assertEqual(find_disallowed_character(message), violation)

  def test_accepts_lf_and_rejects_other_controls_and_fillers(self):
    for value in ("\r", "\u0085", "\x1b", "\xa0", "\u115f", "\u1160"):
      with self.subTest(value=value):
        self.assertEqual(
          find_disallowed_character("Subject" + value),
          CharacterViolation(1, 8, value),
        )
