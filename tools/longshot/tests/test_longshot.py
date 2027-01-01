"""Offline tests: no network, no gh. Run with `python3 -m unittest discover -s tests`."""
import contextlib
import io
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


def closed(number, created, comments=(), reviews=(), login="a", assoc="NONE", closer="owner", title="fix"):
    def who(name):
        return {"login": name, "__typename": "Bot" if name.endswith("bot") else "User"}
    return {"number": number, "url": f"https://github.com/o/r/pull/{number}", "title": title, "authorAssociation": assoc,
            "createdAt": created, "author": who(login),
            "comments": {"nodes": [{"body": b, "createdAt": t, "author": who(n)} for n, t, b in comments]},
            "reviews": {"nodes": [{"body": b, "submittedAt": t, "author": who(n)} for n, t, b in reviews]},
            "timelineItems": {"nodes": [{"actor": {"login": closer}}]}}


class ClosedTest(unittest.TestCase):
    def test_newest_remark_by_someone_else_wins(self):
        p = closed(1, "2026-12-01T00:00:00Z",
                   comments=[("owner", "2026-12-02T00:00:00Z", "Adopted in #9"), ("a", "2026-12-05T00:00:00Z", "thanks"),
                             ("ci-bot", "2026-12-06T00:00:00Z", "stale")],
                   reviews=[("owner", "2026-12-03T00:00:00Z", "Landed as abc123"), ("owner", "2026-12-04T00:00:00Z", "")])
        self.assertEqual(longshot.last_remark(p), ("owner", "Landed as abc123"))

    def test_a_bot_counts_only_when_it_closed_the_pr(self):
        said = [("owner", "2026-12-02T00:00:00Z", "looking"), ("ship-bot", "2026-12-03T00:00:00Z", "Landed in #9")]
        self.assertEqual(longshot.last_remark(closed(1, "2026-12-01T00:00:00Z", said, closer="ship-bot")), ("ship-bot", "Landed in #9"))
        self.assertEqual(longshot.last_remark(closed(1, "2026-12-01T00:00:00Z", said)), ("owner", "looking"))

    def test_lists_newest_answered_outside_prs_and_counts_the_silent(self):
        said = [("owner", "2026-12-10T00:00:00Z", "no")]
        prs = [closed(n, f"2026-12-0{n}T00:00:00Z", said) for n in (1, 3, 2)] + [closed(4, "2026-12-04T00:00:00Z")]
        prs += [closed(8, "2026-12-08T00:00:00Z", said, login="m", assoc="MEMBER"), closed(9, "2026-12-09T00:00:00Z", said, login="dep-bot")]
        rows, silent = longshot.closed_unmerged(prs, 2)
        self.assertEqual(([r["number"] for r in rows], silent), ([3, 2], 1))

    def test_text_cannot_move_the_cursor_or_span_lines(self):
        p = closed(1, "2026-12-01T00:00:00Z", title="a\x1b[2Jb",
                   comments=[("owner", "2026-12-02T00:00:00Z", "<!-- tag\n-->one\n\ntwo\x1b[31m\u202e" + "x" * 400)])
        out = longshot.closed_lines(*longshot.closed_unmerged([p], 5))
        self.assertEqual(len(out.split("\n")), 3)
        self.assertTrue(all(ch.isprintable() for ch in out.replace("\n", "")))
        self.assertIn("owner: one two", out)
        self.assertTrue(out.endswith("..."))

    def test_zero_is_refused(self):
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            longshot.main(["o/r", "--closed", "0"])


if __name__ == "__main__":
    unittest.main()
