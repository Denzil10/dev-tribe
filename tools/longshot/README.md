# longshot

How likely is a GitHub repo to merge a pull request from a stranger? GitHub doesn't show that number. longshot counts it from the API in one command, before you spend an evening on a PR.

```sh
pipx install "git+https://github.com/Denzil10/dev-tribe#subdirectory=tools/longshot"
longshot <owner/repo>
```

Part of [dev-tribe](https://github.com/Denzil10/dev-tribe), which takes you from your first pull request to one a bigger project merges.

What it prints:

```console
$ longshot simonw/llm comet-ml/opik
simonw/llm: 7 of 73 drive-by PRs merged (10%), 63 still open, 67 never touched by a maintainer; median 76 h to merge, 50 h to first maintainer touch
  -> longshot: open an issue with a repro first
comet-ml/opik: 36 of 58 drive-by PRs merged (62%), 5 still open, 2 never touched by a maintainer; median 95 h to merge, 61 h to first maintainer touch
  -> good odds: send the PR
```

*Run on 26 December 2026: PRs opened 12 November to 12 December, each given two weeks to land.*

## Merge odds for popular AI repos

<!-- odds:start -->
Drive-by PRs opened 10 November to 10 December 2026, read on 24 December. Of the 31 repos with a usable rate, **6 merged at least half, 4 merged a quarter to a half, and 21 merged under a quarter**.

| Repo | Stars | Drive-by PRs merged | Rate | Still open | No reply yet |
|---|---|---|---|---|---|
| [microsoft/PyRIT](https://github.com/microsoft/PyRIT) | 5k | 101 of 130 | 78% | 4 | 3 |
| [harry0703/MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo) | 151k | 32 of 49 | 65% | 14 | 9 |
| [MakazhanAlpamys/Soup](https://github.com/MakazhanAlpamys/Soup) | 11k | 29 of 45 | 64% | 9 | 4 |
| [comet-ml/opik](https://github.com/comet-ml/opik) | 24k | 35 of 55 | 64% | 4 | 2 |
| [UKGovernmentBEIS/inspect_ai](https://github.com/UKGovernmentBEIS/inspect_ai) | 4k | 74 of 127 | 58% | 29 | 22 |
| [Arize-ai/phoenix](https://github.com/Arize-ai/phoenix) | 13k | 33 of 63 | 52% | 12 | 19 |
| [D4Vinci/Scrapling](https://github.com/D4Vinci/Scrapling) | 110k | 9 of 21 | 43% | 0 | 3 |
| [ruvnet/RuView](https://github.com/ruvnet/RuView) | 110k | 6 of 19 | 32% | 12 | 16 |
| [mlflow/mlflow](https://github.com/mlflow/mlflow) | 29k | 35 of 125 | 28% | 31 | 82 |
| [dataelement/bisheng](https://github.com/dataelement/bisheng) | 13k | 3 of 12 | 25% | 7 | 10 |
| [promptfoo/promptfoo](https://github.com/promptfoo/promptfoo) | 29k | 26 of 115 | 23% | 80 | 81 |
| [confident-ai/deepeval](https://github.com/confident-ai/deepeval) | 20k | 24 of 126 | 19% | 90 | 96 |
| [unclecode/crawl4ai](https://github.com/unclecode/crawl4ai) | 89k | 8 of 46 | 17% | 33 | 36 |
| [OpenHands/OpenHands](https://github.com/OpenHands/OpenHands) | 96k | 15 of 87 | 17% | 60 | 21 |
| [NVIDIA/garak](https://github.com/NVIDIA/garak) | 13k | 9 of 64 | 14% | 50 | 46 |
| [Panniantong/Agent-Reach](https://github.com/Panniantong/Agent-Reach) | 123k | 5 of 37 | 14% | 29 | 35 |
| [simonw/llm](https://github.com/simonw/llm) | 13k | 8 of 69 | 12% | 59 | 62 |
| [traceloop/openllmetry](https://github.com/traceloop/openllmetry) | 8k | 4 of 39 | 10% | 26 | 28 |
| [google-gemini/gemini-cli](https://github.com/google-gemini/gemini-cli) | 110k | 8 of 120 | 7% | 14 | 112 |
| [rtk-ai/rtk](https://github.com/rtk-ai/rtk) | 91k | 5 of 75 | 7% | 61 | 57 |
| [huggingface/smolagents](https://github.com/huggingface/smolagents) | 31k | 4 of 65 | 6% | 0 | 10 |
| [bentoml/BentoML](https://github.com/bentoml/BentoML) | 9k | 1 of 19 | 5% | 17 | 18 |
| [ollama/ollama](https://github.com/ollama/ollama) | 191k | 10 of 285 | 4% | 249 | 272 |
| [Netflix/metaflow](https://github.com/Netflix/metaflow) | 10k | 1 of 29 | 3% | 25 | 28 |
| [firecrawl/firecrawl](https://github.com/firecrawl/firecrawl) | 223k | 3 of 102 | 3% | 87 | 100 |
| [langchain-ai/langchain](https://github.com/langchain-ai/langchain) | 151k | 3 of 108 | 3% | 7 | 105 |
| [modelcontextprotocol/typescript-sdk](https://github.com/modelcontextprotocol/typescript-sdk) | 14k | 1 of 74 | 1% | 52 | 57 |
| [run-llama/llama_index](https://github.com/run-llama/llama_index) | 53k | 3 of 232 | 1% | 170 | 229 |
| [browser-use/browser-use](https://github.com/browser-use/browser-use) | 124k | 1 of 111 | 1% | 95 | 107 |
| [vibrantlabsai/ragas](https://github.com/vibrantlabsai/ragas) | 17k | 0 of 71 | 0% | 65 | 71 |
| [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman) | 128k | 0 of 38 | 0% | 28 | 26 |

*No reply yet: PRs with no comment or review from a maintainer or past contributor. In OpenHands most first replies come from the project's own bot account.*

**No rate, because they also land outside work without the merge button (11).** These maintainers cherry-pick, port or rebuild some outside changes, often with credit, and close the PR. GitHub calls those PRs unmerged, so its count is only a floor. Each repo has at least 3 outside PRs whose closing comment says so (three linked); a repo with one or two stays in the table above. Some linked PRs are by authors with more than two PRs in the window, who are not in the drive-by counts.

- [0xPlaygrounds/rig](https://github.com/0xPlaygrounds/rig), at least 0 of 21: [#3592](https://github.com/0xPlaygrounds/rig/pull/3592), [#3578](https://github.com/0xPlaygrounds/rig/pull/3578), [#3573](https://github.com/0xPlaygrounds/rig/pull/3573)
- [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail), at least 7 of 56: [#1499](https://github.com/DietrichGebert/ponytail/pull/1499), [#1483](https://github.com/DietrichGebert/ponytail/pull/1483), [#1471](https://github.com/DietrichGebert/ponytail/pull/1471)
- [Ebony-Vinyl/dsh-our-free-model](https://github.com/Ebony-Vinyl/dsh-our-free-model), at least 7 of 39: [#935](https://github.com/Ebony-Vinyl/dsh-our-free-model/pull/935), [#934](https://github.com/Ebony-Vinyl/dsh-our-free-model/pull/934), [#928](https://github.com/Ebony-Vinyl/dsh-our-free-model/pull/928)
- [Graphify-Labs/graphify](https://github.com/Graphify-Labs/graphify), at least 0 of 102: [#5998](https://github.com/Graphify-Labs/graphify/pull/5998), [#5969](https://github.com/Graphify-Labs/graphify/pull/5969), [#5966](https://github.com/Graphify-Labs/graphify/pull/5966)
- [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill), at least 3 of 15: [#240](https://github.com/Leonxlnx/taste-skill/pull/240), [#226](https://github.com/Leonxlnx/taste-skill/pull/226), [#225](https://github.com/Leonxlnx/taste-skill/pull/225)
- [affaan-m/ECC](https://github.com/affaan-m/ECC), at least 25 of 82: [#4258](https://github.com/affaan-m/ECC/pull/4258), [#4241](https://github.com/affaan-m/ECC/pull/4241), [#4236](https://github.com/affaan-m/ECC/pull/4236)
- [farion1231/cc-switch](https://github.com/farion1231/cc-switch), at least 68 of 172: [#10062](https://github.com/farion1231/cc-switch/pull/10062), [#10039](https://github.com/farion1231/cc-switch/pull/10039), [#9706](https://github.com/farion1231/cc-switch/pull/9706)
- [garrytan/gstack](https://github.com/garrytan/gstack), at least 0 of 38: [#4500](https://github.com/garrytan/gstack/pull/4500), [#4411](https://github.com/garrytan/gstack/pull/4411), [#4326](https://github.com/garrytan/gstack/pull/4326)
- [rocketride-org/rocketride-server](https://github.com/rocketride-org/rocketride-server), at least 1 of 28: [#3481](https://github.com/rocketride-org/rocketride-server/pull/3481), [#3477](https://github.com/rocketride-org/rocketride-server/pull/3477), [#3476](https://github.com/rocketride-org/rocketride-server/pull/3476)
- [ruvnet/ruflo](https://github.com/ruvnet/ruflo), at least 20 of 35: [#5171](https://github.com/ruvnet/ruflo/pull/5171), [#5122](https://github.com/ruvnet/ruflo/pull/5122), [#5109](https://github.com/ruvnet/ruflo/pull/5109)
- [tt-a1i/archify](https://github.com/tt-a1i/archify), at least 19 of 36: [#1395](https://github.com/tt-a1i/archify/pull/1395), [#1388](https://github.com/tt-a1i/archify/pull/1388), [#1385](https://github.com/tt-a1i/archify/pull/1385)

**No PR from anyone was merged with the button in the window:** [Portkey-AI/gateway](https://github.com/Portkey-AI/gateway) (38 opened), [TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents) (67 opened).

<details><summary>How the 71 repos were picked, and the 27 not measured</summary>

The rule was fixed before any merge count was read: for each of the GitHub topics `llm`, `ai-agents`, `mcp` and `llmops`, the 20 most-starred unarchived repos whose main language is Python, TypeScript, JavaScript, Go or Rust, plus the 13 repos of [an earlier count](https://denzil10.github.io/blog/drive-by-pr-merge-odds/).

- Over GitHub's 1,000-result search limit for the month (19): BerriAI/litellm, NousResearch/hermes-agent, Significant-Gravitas/AutoGPT, career-ops-hq/career-ops, cheaper-inference/OmniRoute, heygen-com/hyperframes, huggingface/transformers, infiniflow/ragflow, koala73/worldmonitor, langfuse/langfuse, langgenius/dify, lobehub/lobehub, morluto/rea, n8n-io/n8n, paperclipai/paperclip, pydantic/pydantic-ai, stablyai/orca, thedotmack/claude-mem, vllm-project/vllm.
- Under 10 drive-by PRs, too few for a rate (6): ComposioHQ/composio (4 of 9), Snailclimb/JavaGuide (5 of 6), TransformerOptimus/SuperAGI (0 of 2), bentoml/OpenLLM (0 of 2), clearml/clearml (2 of 5), katanemo/plano (1 of 5).
- No PRs in the window (2): deepseek-ai/deepseek-harness, raga-ai-hub/RagaAI-Catalyst.

</details>

Every count is in [`odds/2026-12-10.json`](odds/2026-12-10.json). A low rate is not a verdict on the maintainers: 11 of these 31 repos got more than 100 drive-by PRs in the month. It is one month, and a PR landed by hand without a comment saying so still counts as unmerged here. I have sent PRs of my own to PyRIT, promptfoo and llama_index.

*Corrected 2 January 2027: caveman moved from the by-hand list into the table: its maintainer cherry-picked the three PRs this page had linked into [#1529](https://github.com/JuliusBrussee/caveman/pull/1529), which is still open; one more outside PR from the month ([#1517](https://github.com/JuliusBrussee/caveman/pull/1517)) did land, which is below the three this list asks for. For cc-switch, #10168 was a wrong example (the maintainer chose a different fix); #10062 replaces it.*
<!-- odds:end -->

## Run it

Needs Python 3.9+ and the [GitHub CLI](https://cli.github.com) signed in (`gh auth login`). Standard library only.

As a command:

```sh
pipx install "git+https://github.com/Denzil10/dev-tribe#subdirectory=tools/longshot"
longshot <owner/repo> [<owner/repo> ...]
```

Or the script alone, nothing to install:

```sh
curl -O https://raw.githubusercontent.com/Denzil10/dev-tribe/main/tools/longshot/longshot.py
python3 longshot.py <owner/repo> [<owner/repo> ...]
```

| option | default | what |
|---|---|---|
| `--days` | 30 | length of the window of PRs to count |
| `--settle` | 14 | days a PR gets to merge before it counts as not merged; the window ends this many days ago |
| `--json` | off | one JSON object per repo, with every count |
| `--closed N` | off | also list the N newest outside PRs that were closed without the merge button and got an answer, with that answer |

### When the rate says 0%

Some maintainers land a stranger's change by hand and close the PR, and GitHub counts that as unmerged. `--closed` shows what they said, so you can tell a no from a quiet yes:

```console
$ longshot garrytan/gstack --days 7 --closed 4
garrytan/gstack: 0 of 13 drive-by PRs merged (0%), 1 still open, 13 never touched by a maintainer; median n/a to merge, n/a to first maintainer touch
  -> longshot: open an issue with a repro first
  closed without the merge button: the newest 4 with an answer (2 without one skipped)
  [...]
  https://github.com/garrytan/gstack/pull/5578  test(browse): clean up the read-only fixture when an assertion fails
      capy-ai: Thanks again for the reference fix on #5541, @aphasiadev! The independent rebuild from #5603 (`8ba91071`, crediting @grtninja and @aphasiadev) is now both **merged on `main`** and **released on `stable` in `v1.113.0.0`**, so closing this reference PR cleanly.
```

*Run on 2 January 2027, PRs opened 12 to 19 December; the first three of the four are cut here.* The rate and the verdict do not change: longshot prints the answers and leaves the reading to you. "Adopted in #12" can also mean #12 is still open, which is a mistake [the table above](#merge-odds-for-popular-ai-repos) made once. It looks at the newest 200 closed PRs at most, and a bot's comment counts only if that bot closed the PR.

## What it counts

- **Every PR opened in the window**, whatever happened to it. A PR still open, or closed without a word, counts against the repo. Ranking repos by how fast their *merged* outside PRs merged is survivorship bias: in a flooded repo, the PRs that never merged are almost all of them.
- **Drive-by**: an author who is not the owner, a member or a collaborator, is not a bot, and opened at most 2 PRs in the window. It goes by PR count because GitHub's `authorAssociation` is today's value: a newcomer whose PR merged now reads `CONTRIBUTOR` on every PR they ever opened, and so does staff with private org membership.
- **Merge rate**: drive-bys merged divided by drive-bys opened.
- **First maintainer touch**: the first comment or review by someone other than the author who is an owner, member, collaborator or past contributor.
- **Verdict**: at least half merged and a median first touch inside four days, "good odds"; under a quarter, "longshot": open an issue with a repro instead, which a maintainer can use without reviewing your code.

**Check a low rate by hand.** Some repos cherry-pick or rebuild outside changes, credit the author and close the PR. GitHub reports those PRs as unmerged, and longshot counts what GitHub reports. Read the last comment on a few closed PRs (`--closed 10`) before you believe a 0%. The median first touch covers only PRs that got one, so read it next to the never-touched count.

Other limits: GitHub search returns at most 1,000 results, so a busy repo's count covers the first 1,000 PRs the search returned (longshot says so; shorten `--days`). One month is a small sample. A regular who sent only two PRs that month counts as a drive-by. And a merge rate says nothing about whether one particular issue wants an outside fix: read the issue to its last comment.

A GitHub CLI extension, [gh-odds](https://github.com/CedricConday/gh-odds), answers the same question from a different sample: the 100 most recently updated closed PRs, with the open ones reported beside the rate. longshot takes every PR opened in a fixed month and counts the ones still open as unmerged, so expect lower rates here in a repo with a backlog.

## Why it exists

My unattended coding agents opened three PRs to AI repos in November and none merged; one was closed in a sentence. So I counted every PR opened in 13 AI and eval repos over a month: by GitHub's merge flag, nine merged under a quarter of their drive-by PRs and three merged over half. The table, the mistakes in my first count, and the rules my agent follows now: [Most AI repos merge under a quarter of drive-by PRs. Check the number before you send one.](https://denzil10.github.io/blog/drive-by-pr-merge-odds/)

## Tests

```sh
python3 -m unittest discover -s tests
```

Offline: the counting runs on fixed PR records, no network.

MIT license. By [Denzil Nelson](https://denzil10.github.io/).
