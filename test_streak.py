import datetime as dt
import unittest
import xml.dom.minidom

from streak import THEMES, current_streak, longest_streak, render

D0 = dt.date(2026, 1, 1)


def days(*counts):
    """Calendar days from D0 with the given contribution counts."""
    return [(D0 + dt.timedelta(i), n) for i, n in enumerate(counts)]


class CurrentStreak(unittest.TestCase):
    def test_counts_back_from_today(self):
        self.assertEqual(current_streak(days(0, 1, 2, 3)), (3, D0 + dt.timedelta(1), D0 + dt.timedelta(3)))

    def test_today_without_contributions_keeps_yesterdays_streak(self):
        self.assertEqual(current_streak(days(1, 1, 0)), (2, D0, D0 + dt.timedelta(1)))

    def test_gap_yesterday_ends_the_streak(self):
        self.assertEqual(current_streak(days(1, 0, 0)), (0, None, None))

    def test_input_order_does_not_matter(self):
        self.assertEqual(current_streak(list(reversed(days(0, 1, 1)))), current_streak(days(0, 1, 1)))

    def test_empty_calendar(self):
        self.assertEqual(current_streak([]), (0, None, None))


class LongestStreak(unittest.TestCase):
    def test_picks_the_longest_run(self):
        self.assertEqual(longest_streak(days(1, 1, 0, 1, 1, 1, 0, 1)),
                         (3, D0 + dt.timedelta(3), D0 + dt.timedelta(5)))

    def test_first_of_equal_runs_wins(self):
        self.assertEqual(longest_streak(days(1, 1, 0, 1, 1)), (2, D0, D0 + dt.timedelta(1)))

    def test_no_contributions(self):
        self.assertEqual(longest_streak(days(0, 0)), (0, None, None))


class Render(unittest.TestCase):
    def test_every_theme_and_layout_is_well_formed_svg(self):
        for theme in THEMES:
            for layout in ("compact", "full"):
                for cal in (days(0, 3, 1, 2), days(0, 0), []):
                    with self.subTest(theme=theme, layout=layout, cal=cal):
                        xml.dom.minidom.parseString(render(cal, theme, layout))

    def test_full_layout_shows_total_and_longest(self):
        svg = render(days(1, 1, 0, 4, 0, 0), layout="full")
        self.assertIn(">6</text>", svg)  # total
        self.assertIn("Longest Streak", svg)
        self.assertIn("No active streak", svg)

    def test_unknown_theme_or_layout_is_rejected(self):
        with self.assertRaises(SystemExit):
            render(days(1), theme="neon")
        with self.assertRaises(SystemExit):
            render(days(1), layout="wide")


if __name__ == "__main__":
    unittest.main()
