import unittest

from commit_message_check.width import (
  WidthViolation,
  check_width,
  display_width,
)


class DisplayWidthTest(unittest.TestCase):
  def test_width_categories_and_ambiguity(self):
    for value, narrow, wide in [
      ("abc", 3, 3),
      ("한글", 4, 4),
      ("Ａ", 2, 2),
      ("¡·é", 3, 6),
      ("a\u200db", 2, 2),
    ]:
      with self.subTest(value=value):
        self.assertEqual(display_width(value), narrow)
        self.assertEqual(display_width(value, ambiguous_width=2), wide)

  def test_nfc_is_used_for_measurement(self):
    self.assertEqual(display_width("한"), display_width("한"))
    self.assertEqual(
      display_width("e\u0301", ambiguous_width=2),
      display_width("é", ambiguous_width=2),
    )

  def test_tabs_advance_to_the_next_eight_column_stop(self):
    self.assertEqual(display_width("a" * 70 + "\tb"), 73)
    self.assertEqual(display_width("한" * 4 + "\t"), 16)

  def test_body_checks_only_the_selected_original_lines(self):
    message = (
      "x" * 75 + "\n\n" + "한" * 36 + "\n" + "한" * 37 + "\n\n"
      "Refs: " + "x" * 75 + "\n"
    )
    self.assertEqual(check_width(message), [WidthViolation(4, 74)])
    self.assertEqual(
      check_width(message, scope="all"),
      [WidthViolation(1, 75), WidthViolation(4, 74), WidthViolation(6, 81)],
    )

  def test_body_excludes_urls_but_keeps_adjacent_space(self):
    url = "HTTPS://example.test/" + "x" * 100
    message = f"Subject\n\n{'x' * 71} {url} y\n"
    self.assertEqual(check_width(message), [WidthViolation(3, 74)])

  def test_scope_changes_how_urls_and_trailers_are_checked(self):
    url = "https://example.test/" + "x" * 100
    message = f"Subject\n\n{url}\n\nRefs: {url}\n"
    self.assertEqual(check_width(message), [])
    self.assertEqual(
      check_width(message, scope="all"),
      [WidthViolation(3, len(url)), WidthViolation(5, len(url) + 6)],
    )

  def test_short_or_unseparated_messages(self):
    self.assertEqual(check_width(""), [])
    self.assertEqual(check_width("Title"), [])
    self.assertEqual(
      check_width("Title\n" + "x" * 73), [WidthViolation(2, 73)]
    )

  def test_trailer_must_start_a_separate_final_paragraph(self):
    trailer = "Refs: " + "x" * 75
    self.assertEqual(check_width(f"Title\n\n{trailer}"), [])
    self.assertEqual(
      check_width(f"Title\n\nBody\n{trailer}"), [WidthViolation(4, 81)]
    )
    self.assertEqual(
      check_width(f"Title\n\n{trailer}\n\nBody"), [WidthViolation(3, 81)]
    )
