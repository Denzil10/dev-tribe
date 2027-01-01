#!/usr/bin/env python3
"""longshot: the odds that a GitHub repo merges a pull request from a stranger.

  python3 longshot.py <owner/repo> [<owner/repo> ...] [--days 30] [--settle 14] [--json] [--closed N]

Counts every PR opened in a window that ended --settle days ago, whatever its state now, so PRs
nobody looked at count against the repo. A drive-by is an outside author (not OWNER, MEMBER or
COLLABORATOR, not a bot) with at most 2 PRs in the window. Prints the drive-by merge rate, how many
are still open or were never touched, the median hours to merge, and the median hours until someone
other than the author who is a maintainer or a past contributor first comments or reviews.

--closed N also lists the N newest outside PRs that were closed without the merge button and got an answer,
each with the last thing said by someone other than the author. Some repos land a PR by hand and then close it; GitHub
calls that unmerged, and only the closing comment says otherwise. Read them before you trust a low rate.

Needs Python 3.9+ and the GitHub CLI (gh), signed in. Standard library only.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import statistics
import subprocess
import sys

OUTSIDE = {"NONE", "CONTRIBUTOR", "FIRST_TIME_CONTRIBUTOR", "FIRST_TIMER"}
# authorAssociation is today's value, not the one at PR time: a newcomer whose PR merged now reads
# CONTRIBUTOR, and so does staff with private org membership. So a drive-by is decided by how many PRs
# the author opened in the window, not by the label.
DRIVE_BY = 2
MAINTAINER = {"OWNER", "MEMBER", "COLLABORATOR"}
SEARCH_CAP = 1000  # GitHub search returns at most this many results per query

QUERY = """
query($q: String!, $cursor: String) {
  search(query: $q, type: ISSUE, first: 50, after: $cursor) {
    pageInfo { hasNextPage endCursor }
    nodes { ... on PullRequest {
      number authorAssociation createdAt mergedAt closedAt state
      author { login __typename }
      comments(first: 30) { nodes { authorAssociation createdAt author { login __typename } } }
      reviews(first: 30) { nodes { authorAssociation submittedAt author { login __typename } } }
    } }
  }
}"""

CLOSED_QUERY = """
query($q: String!, $cursor: String) {
  search(query: $q, type: ISSUE, first: 50, after: $cursor) {
    pageInfo { hasNextPage endCursor }
    nodes { ... on PullRequest {
      number url title authorAssociation createdAt
      author { login __typename }
      comments(last: 10) { nodes { body createdAt author { login __typename } } }
      reviews(last: 10) { nodes { body submittedAt author { login __typename } } }
      timelineItems(last: 1, itemTypes: [CLOSED_EVENT]) { nodes { ... on ClosedEvent { actor { login } } } }
    } }
  }
}"""
REMARK_CHARS = 300
CLOSED_PAGES = 4  # --closed looks at the newest 200 closed PRs at most


class GhError(RuntimeError):
    pass


def gh_graphql(query: str, **variables: str) -> dict:
    args = ["gh", "api", "graphql", "-f", f"query={query}"]
    for k, v in variables.items():
        args += ["-f", f"{k}={v}"]
    p = subprocess.run(args, capture_output=True, text=True)
    if p.returncode != 0:
        raise GhError((p.stderr or p.stdout).strip() or f"gh exited {p.returncode}")
    return json.loads(p.stdout)["data"]


def check_repo(repo: str) -> None:
    """Search returns nothing, not an error, for a repo that does not exist or is misspelled."""
    owner, _, name = repo.partition("/")
    if not owner or not name:
        raise GhError("expected owner/repo")
    gh_graphql("query($o: String!, $n: String!) { repository(owner: $o, name: $n) { id } }", o=owner, n=name)


def fetch(repo: str, q: str, pages: int = SEARCH_CAP // 50, query: str = QUERY, enough: int | None = None) -> list[dict]:
    """All PRs of a search, or only as many pages as it takes to hold `enough` answered outside ones."""
    nodes: list[dict] = []
    cursor = None
    for _ in range(pages):
        kw = {"q": f"repo:{repo} is:pr {q}"}
        if cursor:
            kw["cursor"] = cursor
        s = gh_graphql(query, **kw)["search"]
        nodes += [n for n in s["nodes"] if n]
        if not s["pageInfo"]["hasNextPage"] or (enough and sum(is_outside(n) and last_remark(n) is not None for n in nodes) >= enough):
            break
        cursor = s["pageInfo"]["endCursor"]
    return nodes


def _t(s: str) -> dt.datetime:
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def is_outside(pr: dict) -> bool:
    a = pr.get("author") or {}
    return pr["authorAssociation"] in OUTSIDE and a.get("__typename") != "Bot" and not str(a.get("login", "")).endswith("[bot]")


def first_maintainer_touch(pr: dict) -> dt.datetime | None:
    """First comment or review by someone other than the author who is a maintainer or a past
    contributor (staff with private org membership show up as CONTRIBUTOR)."""
    author = (pr.get("author") or {}).get("login")

    def counts(x: dict) -> bool:
        who = x.get("author") or {}
        return x["authorAssociation"] in MAINTAINER | {"CONTRIBUTOR"} and who.get("__typename") != "Bot" and who.get("login") != author
    times = [_t(c["createdAt"]) for c in pr["comments"]["nodes"] if counts(c)]
    times += [_t(r["submittedAt"]) for r in pr["reviews"]["nodes"] if r.get("submittedAt") and counts(r)]
    return min(times) if times else None


def summarize(opened: list[dict]) -> dict:
    out = [p for p in opened if is_outside(p)]
    per_author: dict[str, int] = {}
    for p in out:
        who = (p.get("author") or {}).get("login", "")
        per_author[who] = per_author.get(who, 0) + 1
    drive = [p for p in out if per_author[(p.get("author") or {}).get("login", "")] <= DRIVE_BY]
    merged = [p for p in drive if p.get("mergedAt")]
    hours_to_merge = [(_t(p["mergedAt"]) - _t(p["createdAt"])).total_seconds() / 3600 for p in merged]
    touches = [(first_maintainer_touch(p), _t(p["createdAt"])) for p in drive]
    hours_to_touch = [(t - c).total_seconds() / 3600 for t, c in touches if t]
    return {
        "opened": len(opened),
        "outside_opened": len(out),
        "driveby_opened": len(drive),
        "driveby_merged": len(merged),
        "driveby_merge_rate": round(len(merged) / len(drive), 2) if drive else None,
        "driveby_still_open": sum(1 for p in drive if p.get("state") == "OPEN"),
        "median_h_to_merge": round(statistics.median(hours_to_merge)) if hours_to_merge else None,
        "median_h_to_maintainer": round(statistics.median(hours_to_touch)) if hours_to_touch else None,
        "driveby_never_touched": sum(1 for t, _ in touches if t is None),
    }


def verdict(s: dict) -> str:
    """The rule the write-up's agent follows: send a PR where at least half of drive-bys merge and a
    maintainer replies inside four days; under a quarter, open an issue with a repro instead."""
    if not s["driveby_opened"]:
        return "no drive-by PRs in the window: no odds to give"
    # From the counts: driveby_merge_rate is rounded, and 31 of 126 (24.6%) is under a quarter.
    rate, touch = s["driveby_merged"] / s["driveby_opened"], s["median_h_to_maintainer"]
    if rate >= 0.5 and touch is not None and touch <= 96:
        return "good odds: send the PR"
    if rate < 0.25:
        return "longshot: open an issue with a repro first"
    return "middling: get a maintainer to say a PR is welcome first"


def line(repo: str, s: dict, capped: bool) -> str:
    rate = "n/a" if s["driveby_merge_rate"] is None else f"{s['driveby_merge_rate']:.0%}"
    merge_h = "n/a" if s["median_h_to_merge"] is None else f"{s['median_h_to_merge']} h"
    touch_h = "n/a" if s["median_h_to_maintainer"] is None else f"{s['median_h_to_maintainer']} h"
    text = (f"{repo}: {s['driveby_merged']} of {s['driveby_opened']} drive-by PRs merged ({rate}), "
            f"{s['driveby_still_open']} still open, {s['driveby_never_touched']} never touched by a maintainer; "
            f"median {merge_h} to merge, {touch_h} to first maintainer touch\n"
            f"  -> {verdict(s)}")
    if capped:
        text += f"\n  (search returned {SEARCH_CAP} PRs, its cap: only those are counted; try a smaller --days)"
    return text


def plain(text: str) -> str:
    """One printable line: no HTML comments, no control or invisible characters (this is other people's text)."""
    text = " ".join(re.sub(r"<!--.*?-->", " ", text, flags=re.S).split())
    return "".join(ch for ch in text if ch.isprintable())


def last_remark(pr: dict) -> tuple[str, str] | None:
    """(who, text) of the newest comment or review text by a person other than the author. A bot counts
    only if it closed the PR: some maintainers answer through one."""
    author = (pr.get("author") or {}).get("login")
    closers = {(e.get("actor") or {}).get("login") for e in pr["timelineItems"]["nodes"]}
    said = [(c["createdAt"], c) for c in pr["comments"]["nodes"]]
    said += [(r["submittedAt"], r) for r in pr["reviews"]["nodes"] if r.get("submittedAt")]
    for _, x in sorted(said, key=lambda t: t[0], reverse=True):
        who, text = x.get("author") or {}, plain(x["body"] or "")
        login = who.get("login") or "ghost"
        if text and login != author and (who.get("__typename") != "Bot" or login in closers):
            return login, text
    return None


def closed_unmerged(prs: list[dict], limit: int) -> tuple[list[dict], int]:
    """The `limit` newest answered outside PRs, and how many unanswered ones were passed on the way.
    Nothing is classified: whether "adopted in #12" means the work shipped is for the reader to check."""
    rows: list[dict] = []
    silent = 0
    for p in sorted(filter(is_outside, prs), key=lambda p: p["createdAt"], reverse=True):
        if len(rows) == limit:
            break
        remark = last_remark(p)
        if remark is None:
            silent += 1
            continue
        rows.append({"number": p["number"], "url": p["url"], "title": plain(p["title"]), "by": remark[0], "said": remark[1]})
    return rows, silent


def closed_lines(rows: list[dict], silent: int) -> str:
    out = [f"  closed without the merge button: the newest {len(rows)} with an answer ({silent} without one skipped)"]
    for r in rows:
        text = r["said"] if len(r["said"]) <= REMARK_CHARS else r["said"][:REMARK_CHARS].rstrip() + "..."
        out += [f"  {r['url']}  {r['title']}", f"      {r['by']}: {text}"]
    return "\n".join(out)


def count(value: str) -> int:
    n = int(value)
    if n < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return n


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repos", nargs="+", metavar="owner/repo")
    ap.add_argument("--days", type=int, default=30, help="window length in days (default 30)")
    ap.add_argument("--settle", type=int, default=14, help="days a PR gets before it counts as unmerged (default 14)")
    ap.add_argument("--json", action="store_true", help="one JSON object per repo")
    ap.add_argument("--closed", type=count, metavar="N", help="also list the N newest outside PRs that were closed unmerged with an answer, and that answer")
    a = ap.parse_args(argv)
    if not shutil.which("gh"):
        print("longshot needs the GitHub CLI: https://cli.github.com, then `gh auth login`", file=sys.stderr)
        return 2
    until = dt.date.today() - dt.timedelta(days=a.settle)
    since = until - dt.timedelta(days=a.days)
    status = 0
    for repo in a.repos:
        try:
            check_repo(repo)
            window = f"created:{since.isoformat()}..{until.isoformat()}"
            prs = fetch(repo, window)
            closed = closed_unmerged(fetch(repo, f"is:closed is:unmerged sort:created-desc {window}", CLOSED_PAGES, CLOSED_QUERY, a.closed),
                                     a.closed) if a.closed else None
        except GhError as err:
            print(f"{repo}: gh failed: {err}", file=sys.stderr)
            status = 1
            continue
        s = summarize(prs)
        capped = len(prs) >= SEARCH_CAP
        if a.json:
            print(json.dumps({"repo": repo, "since": since.isoformat(), "until": until.isoformat(),
                              "search_capped": capped, **s, "verdict": verdict(s),
                              **({} if closed is None else {"closed_unmerged": closed[0], "closed_unanswered": closed[1]})}))
        else:
            print(line(repo, s, capped))
            if closed is not None:
                print(closed_lines(*closed))
    return status


if __name__ == "__main__":
    sys.exit(main())
