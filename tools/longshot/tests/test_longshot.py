"""Offline tests: no network, no gh. Run with `python3 -m unittest discover -s tests`."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import longshot  # noqa: E402


def pr(login, assoc, created, merged=None, touches=(), bot=False, state=None):
    return {"author": {"login": login, "__typename": "Bot" if bot else "User"}, "authorAssociation": assoc,
            "createdAt": created, "mergedAt": merged, "state": state or ("MERGED" if merged else "CLOSED"),
            "comments": {"nodes": [{"authorAssociation": a, "createdAt": t, "author": {"login": who, "__typename": "User"}}
                                   for who, a, t in touches]},
            "reviews": {"nodes": []}}


class SummarizeTest(unittest.TestCase):
    def test_counts_open_prs_and_excludes_regulars_bots_and_maintainers(self):
        regular = [pr("staff", "CONTRIBUTOR", "2026-12-01T00:00:00Z", "2026-12-01T02:00:00Z") for _ in range(3)]
        opened = regular + [
            pr("a", "CONTRIBUTOR", "2026-12-01T00:00:00Z", "2026-12-02T00:00:00Z", [("m", "MEMBER", "2026-12-01T10:00:00Z")]),
            pr("b", "NONE", "2026-12-01T00:00:00Z"),
            pr("c", "FIRST_TIME_CONTRIBUTOR", "2026-12-01T00:00:00Z", state="OPEN"),
            pr("renovate", "NONE", "2026-12-01T00:00:00Z", "2026-12-01T01:00:00Z", bot=True),
            pr("owner", "OWNER", "2026-12-01T00:00:00Z", "2026-12-01T01:00:00Z"),
        ]
        s = longshot.summarize(opened)
        self.assertEqual(s["outside_opened"], 6)  # the 3 by "staff" are outside but not drive-by (more than 2 PRs)
        self.assertEqual((s["driveby_opened"], s["driveby_merged"], s["driveby_merge_rate"]), (3, 1, 0.33))
        self.assertEqual((s["driveby_still_open"], s["driveby_never_touched"]), (1, 2))
        self.assertEqual((s["median_h_to_merge"], s["median_h_to_maintainer"]), (24, 10))

    def test_the_author_replying_to_their_own_pr_is_not_a_touch(self):
        p = pr("a", "CONTRIBUTOR", "2026-12-01T00:00:00Z", touches=[("a", "CONTRIBUTOR", "2026-12-01T01:00:00Z")])
        self.assertIsNone(longshot.first_maintainer_touch(p))

    def test_empty_window(self):
        s = longshot.summarize([])
        self.assertIsNone(s["driveby_merge_rate"])
        self.assertIn("no drive-by", longshot.verdict(s))


class VerdictTest(unittest.TestCase):
    def s(self, rate, touch):
        return self.counts(round(rate * 100), 100, touch)

    def counts(self, merged, opened, touch):
        return {"driveby_merged": merged, "driveby_opened": opened, "median_h_to_maintainer": touch}

    def test_thresholds(self):
        self.assertTrue(longshot.verdict(self.s(0.6, 24)).startswith("good odds"))
        self.assertTrue(longshot.verdict(self.s(0.6, 200)).startswith("middling"))  # merges, but nobody answers for days
        self.assertTrue(longshot.verdict(self.s(0.3, 24)).startswith("middling"))
        self.assertTrue(longshot.verdict(self.s(0.1, 2)).startswith("longshot"))

    def test_a_rate_just_under_a_threshold_is_not_rounded_up(self):
        self.assertTrue(longshot.verdict(self.counts(31, 126, 24)).startswith("longshot"))  # 24.6%
        self.assertTrue(longshot.verdict(self.counts(124, 249, 24)).startswith("middling"))  # 49.8%
        self.assertTrue(longshot.verdict(self.counts(1, 4, 24)).startswith("middling"))
        self.assertTrue(longshot.verdict(self.counts(1, 2, 24)).startswith("good odds"))


if __name__ == "__main__":
    unittest.main()
