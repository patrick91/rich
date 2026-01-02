import string

from rich import cells
from rich.cells import _is_single_cell_widths, chop_cells


def test_cell_len_long_string():
    # Long strings don't use cached cell length implementation
    assert cells.cell_len("abc" * 200) == 3 * 200
    # Boundary case
    assert cells.cell_len("a" * 512) == 512


def test_cell_len_short_string():
    # Short strings use cached cell length implementation
    assert cells.cell_len("abc" * 100) == 3 * 100
    # Boundary case
    assert cells.cell_len("a" * 511) == 511


def test_set_cell_size():
    assert cells.set_cell_size("foo", 0) == ""
    assert cells.set_cell_size("f", 0) == ""
    assert cells.set_cell_size("", 0) == ""
    assert cells.set_cell_size("😽😽", 0) == ""
    assert cells.set_cell_size("foo", 2) == "fo"
    assert cells.set_cell_size("foo", 3) == "foo"
    assert cells.set_cell_size("foo", 4) == "foo "
    assert cells.set_cell_size("😽😽", 4) == "😽😽"
    assert cells.set_cell_size("😽😽", 3) == "😽 "
    assert cells.set_cell_size("😽😽", 2) == "😽"
    assert cells.set_cell_size("😽😽", 1) == " "
    assert cells.set_cell_size("😽😽", 5) == "😽😽 "


def test_set_cell_size_infinite():
    for size in range(38):
        assert (
            cells.cell_len(
                cells.set_cell_size(
                    "เป็นเกมที่ต้องมีความอดทนมากที่สุดตั้งเเต่เคยเล่นมา", size
                )
            )
            == size
        )


def test_chop_cells():
    """Simple example of splitting cells into lines of width 3."""
    text = "abcdefghijk"
    assert chop_cells(text, 3) == ["abc", "def", "ghi", "jk"]


def test_chop_cells_double_width_boundary():
    """The available width lies within a double-width character."""
    text = "ありがとう"
    assert chop_cells(text, 3) == ["あ", "り", "が", "と", "う"]


def test_chop_cells_mixed_width():
    """Mixed single and double-width characters."""
    text = "あ1り234が5と6う78"
    assert chop_cells(text, 3) == ["あ1", "り2", "34", "が5", "と6", "う7", "8"]


def test_is_single_cell_widths() -> None:
    # Check _is_single_cell_widths reports correctly
    for character in string.printable:
        if ord(character) >= 32:
            assert _is_single_cell_widths(character)

    BOX = "┌─┬┐│ ││├─┼┤│ ││├─┼┤├─┼┤│ ││└─┴┘"

    for character in BOX:
        assert _is_single_cell_widths(character)

    for character in "💩😽":
        assert not _is_single_cell_widths(character)

    for character in "わさび":
        assert not _is_single_cell_widths(character)


def test_cell_len_variation_selector_16():
    """Test that characters followed by VS-16 (U+FE0F) are treated as 2-cell wide emoji.

    See https://github.com/Textualize/rich/issues/3897
    When a character is followed by the variation selector U+FE0F, it requests
    emoji presentation and should render as 2 cells wide in terminals that
    support it (e.g., Ghostty, iTerm2).
    """
    # Characters without VS-16 should be 1 cell wide (text presentation)
    assert cells.cell_len("\u2B07") == 1  # ⬇ downwards arrow
    assert cells.cell_len("\u267B") == 1  # ♻ recycling symbol
    assert cells.cell_len("\u2600") == 1  # ☀ sun
    assert cells.cell_len("\u2764") == 1  # ❤ heart
    assert cells.cell_len("\u260E") == 1  # ☎ telephone
    assert cells.cell_len("\u2702") == 1  # ✂ scissors

    # Characters WITH VS-16 (U+FE0F) should be 2 cells wide (emoji presentation)
    assert cells.cell_len("\u2B07\uFE0F") == 2  # ⬇️ downwards arrow emoji
    assert cells.cell_len("\u267B\uFE0F") == 2  # ♻️ recycling symbol emoji
    assert cells.cell_len("\u2600\uFE0F") == 2  # ☀️ sun emoji
    assert cells.cell_len("\u2764\uFE0F") == 2  # ❤️ heart emoji
    assert cells.cell_len("\u260E\uFE0F") == 2  # ☎️ telephone emoji
    assert cells.cell_len("\u2702\uFE0F") == 2  # ✂️ scissors emoji

    # String with multiple VS-16 emoji should sum correctly
    assert cells.cell_len("\u2B07\uFE0F\u267B\uFE0F") == 4  # ⬇️♻️

    # Mixed content: text + VS-16 emoji + text
    assert cells.cell_len("a\u2764\uFE0Fb") == 4  # a❤️b = 1 + 2 + 1
