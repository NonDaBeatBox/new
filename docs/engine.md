# How the engine works

A map of the code for whoever joins the team next. Read
[concept.md](concept.md) first — this file explains how that brief became
these modules.

## One run, stage by stage

Every stage is one structured Claude API call. The Pydantic model in
`schemas.py` *is* the contract: the API's structured-output mode
guarantees the response parses into it, so a report card cannot come back
without a score, and a signature move cannot come back without
`desire_served` — the one question every move must answer.

### 0. Audience Lock — `pipeline.Engine.audience_lock`

Input: the intake. Output: `AudienceLock` — one named group, its desires,
the platforms it actually lives on in that city, the evidence, and a
`youth_audience` flag. Runs first on both doors; its output is injected
verbatim into every later prompt with the instruction *"already decided —
do not re-litigate it."* That injection is how "every module aims at the
locked audience" is enforced, rather than hoped for.

### 1. Report Card — `Engine.report_card`

`ReportCard`: 1of1 Score, Sameness Score, cheeky headline, 4-6 evidence-
cited grades, strengths, weaknesses, quick wins. The teaser
(`run_teaser`) stops after this stage — free value first; the rest is the
paid upgrade.

### 2. Lens Panel — `Engine.lens_panel`

The persona set switches on `audience.youth_audience`, exactly per the
brief: youth panel (regular, walk-in, tourist, rival owner, "the
internet") vs adult panel (45-year-old regular, parent with kids, office
worker, retiree, rival owner). The **renderer** adds the "simulated
perspectives" label — the trust rule lives in code the model can't
forget, and a test fails if it disappears.

### 3. Twin Study — `Engine.twin_study`

2-3 businesses winning with the same crowd elsewhere, public info only.
The prompt requires honest composites over invented-but-real-sounding
names, and each technique carries its fundamental (`why_it_works`) plus
`adaptation` — how *this* shop runs the mechanic in its own skin. Copy
the mechanics, never the soul.

### 4. Signature Engine — `Engine.signature_engine`

Gets the report card, the twin study, the owner's story/quirks, **and the
playbook notes** (below). Produces the sameness map (the do-not-copy
list) and 2-3 moves, each rooted in `only_them_because` and answering
`desire_served`.

### The Founder Study — `Engine.founder_research`

The one stage that isn't about a single client: it studies successful
entrepreneurs from the public record — origin, arc, 3-5 skills each with
`for_a_local_shop` (the this-month translation that makes a skill usable
instead of trivia), and the lesson in one line. It runs at the engine's
deepest effort setting (`xhigh`), receives the list of already-studied
names so batches never repeat, and `founders.record()` refuses duplicates
by normalized name as a second guard. Profiles live in
`founders/founders.jsonl` — committed, unlike clients/ and playbook/,
because founders are public figures and the every-2-days scheduled
workflow needs to commit its findings.

`founders.lessons_for()` injects category-matched lessons into the
Signature Engine and Compass prompts ("translate, don't name-drop"), so
studied skills become client advice. Unpriced for now, per the founders'
call — it ships inside audits until it earns its own line.

### The Compass — `Engine.run_compass`

The zero-to-one door: audience lock → twin study → `Compass` with a
direction, a positioning line, the area read, culture signals, the most
likely way the idea dies, and exactly 30 ordered moves — cheap reality
checks first, so a bad idea dies by move 10 for the price of a bus fare.

## The learning loop (the moat)

`playbook.py` appends every extracted twin technique and every accepted
signature move to `playbook/playbook.jsonl` with its city, category, and
audience — those are the *proposals*. Re-audits add the *outcomes*: when
an owner reports what they changed (`--changed`), each change lands in
the playbook with the 1of1-score movement observed afterwards (source
`progress`), so "what actually worked" accumulates next to "what we
suggested." Before the Signature Engine and Compass stages run,
`playbook.notes_for()` pulls up to 12 matching lines — same category, or
audience overlap (one shared meaningful word in English; Thai has no
spaces between words, so any shared 4+ character run counts instead) —
and injects them as *"leads, not law."* So the tenth cafe audit is
sharper than the first, and a Bangkok learning can surface in a Maryland
report. This file is gitignored: learnings and client data live in
private storage.

## The living file

`progress.py` owns `clients/<slug>/`. Every audit appends a
`ProgressEntry` (date, both scores, headline, what the owner changed,
next moves) to `history.json` and rewrites `progress.md`. Running
`1of1 audit` again on the same intake *is* the monthly re-audit. v1 of
the client-facing file is copy-paste into their Notion/Google Doc; the
dashboard waits until ten files are alive.

## Guardrails and where each one is enforced

| Rule | Enforced in |
|---|---|
| One audience, never "everyone" | prompt injection of the lock + `guardrails.py` |
| Simulated labeled as simulated | `render.py` (hardcoded banner) + test |
| Public info only, learn-from-never-trash | `guardrails.py` in every system prompt |
| Every move answers "what desire does this serve?" | `SignatureMove.desire_served` is a required schema field |
| No promised results | `render.py` footer on every report + test |
| Student-run + AI-powered said out loud | `render.py` footer on every report + test |
| Prices public | price tables render into every teaser/compass |

## The API layer

`llm.py` is the only file that talks to Claude:

- Model: `claude-fable-5` — the smartest widely available Claude model
  (override with `ONEOFONE_MODEL` or `--model`). Thinking is always on
  for this model tier, so no thinking configuration is sent.
- On the top model tier, calls go through the beta surface with
  **server-side fallback** (`fallbacks="default"`): a declined stage is
  re-run on the next-best model inside the same call. Disable with
  `ONEOFONE_NO_FALLBACKS=1`; other models use the plain surface.
- `messages.parse(..., output_format=<PydanticModel>)` for structured
  output — no JSON parsing by hand. Per-stage `effort` rides along via
  `output_config` (founder research runs at `xhigh`).
- A `stop_reason == "refusal"` (the whole fallback chain declined) is
  surfaced as a plain-language error, not a crash.
- Errors map to owner-readable messages (missing key → "run with --mock",
  rate limit → "wait a minute, finished stages are cheap to redo").

Costs: a full audit is 5 calls, a teaser 2, a compass 3, a founder batch
1 deep call. On the top-tier model expect roughly tens-of-cents per
teaser and around a dollar per full audit — still sane for a $0 teaser
and a $79/1,490฿ report; drop `ONEOFONE_MODEL` to `claude-opus-5` to
halve it.

## Mock mode

`--mock` (or `ONEOFONE_MOCK=1`) swaps the API for `mocks.py`: a
handcrafted, realistic Bangkok-cafe run. Demos, the whole test suite, and
a new teammate's first hour all work with zero keys and zero cost. Mock
content is intentionally English-only; language switching only changes
the rendered labels there. Live runs write field content in the intake's
language (`language: th` → Thai prose from the model, Thai labels from
the renderer).

## What's deliberately not built yet

The expanding menu (Review Radar, Google Business tune-up, content
calendar, trend alerts, rival watch, What-If Simulator) — each is a new
stage function + schema + renderer section on this same skeleton, turned
on when demand shows up, not before. The What-If Simulator, for example,
is the Lens Panel prompt with a "proposed change" block injected.
