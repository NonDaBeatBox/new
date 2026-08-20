# 1of1 — the differentiation engine

> Working name. Check domains and handles before printing shirts.

An AI engine that finds what makes a business **one of a kind**, levels it
up for the exact people it serves, and tracks its progress in a living
file. Run by students on the ground in Bangkok and the US.

Small businesses get generic advice. AI tools give everyone the same
answers, so every shop ends up looking like every other shop. This engine
does the opposite: it locks **who the business actually serves**, then aims
every module at that one group.

## The pipeline

```
                        ┌────────────────────┐
         intake ──────► │  THE AUDIENCE LOCK │  one specific group, never "everyone"
     (public data +     └─────────┬──────────┘
      owner's story)              │ every stage below aims at this group
          ┌───────────────────────┴──────────────┐
          ▼ audit door                           ▼ compass door
┌─────────────────────────────────────┐   ┌──────────────────┐
│ REPORT CARD    LENS PANEL           │   │ TWIN STUDY       │
│ 1of1 Score +   simulated eyes,      │   │ what wins with   │
│ Sameness Score matched to the crowd │   │ this crowd       │
│                                     │   │ elsewhere        │
│ TWIN STUDY: what wins elsewhere     │   └────────┬─────────┘
└───────┬─────────────────────┬───────┘            │
        │ report card         │ twin study         ▼
        ▼                     ▼            ┌──────────────────┐
┌────────────────────────────────────┐     │ THE COMPASS      │
│ SIGNATURE ENGINE                   │     │ direction +      │
│ sameness map + owner's own story   │     │ first 30 moves   │
│ = 2-3 moves only they could own    │     └────────┬─────────┘
└────────────────┬───────────────────┘              │
                 ▼                                  ▼
        ┌─────────────────────────────────────────────────────┐
        │ PROGRESS FILE (living file, re-audited monthly)     │
        │ PLAYBOOK DB (what worked, for whom — the moat)      │
        └─────────────────────────────────────────────────────┘
```

Two doors in:

- **Starting from zero** → `1of1 compass`: area + market + culture research
  turned into a starting direction and the first 30 moves.
- **Already running** → `1of1 audit`: the full audit above. The free
  teaser (`1of1 teaser`) is the marketing.

## Quickstart

```bash
pip install -e ".[dev]"

# Try the whole pipeline with canned outputs — no API key, no cost:
1of1 audit examples/us-barbershop.yaml --mock --print

# Real runs need a Claude API key (see .env.example):
export ANTHROPIC_API_KEY=sk-ant-...
1of1 new shops/my-first-shop.yaml     # fill it in from the street
1of1 teaser shops/my-first-shop.yaml  # the free report card
1of1 audit shops/my-first-shop.yaml   # the full thing
```

Every audit writes a client folder:

```
clients/<slug>/
  report.md       the latest report (teaser or full)
  progress.md     the living file: score over time, changes, next moves
  history.json    machine-readable score history
  intake.yaml     the intake that produced it
```

Re-running `1of1 audit` on the same intake **is** the monthly re-audit —
it appends to the history. Pass what the owner changed so the living file
stays honest:

```bash
1of1 audit shops/my-first-shop.yaml --changed "Replied to 10 reviews" --changed "Started the 10:45 LINE post"
```

## One file, the whole engine

Everything above also ships combined into a single runnable file:
**`1of1.py`** at the repo root. It's the entire engine — config,
guardrails, schemas, the Claude layer, mocks, prompts, playbook, founder
study, renderer, progress files, and the CLI — in one flat file you can
read top to bottom, copy anywhere, or send to someone:

```bash
python 1of1.py audit examples/us-barbershop.yaml --mock --print
python 1of1.py founders research --mock
```

It's generated, not hand-maintained: `python tools/bundle.py` rebuilds it
from `src/oneofone/`, and a test fails CI if the committed copy ever
drifts from the package — so the one-file version is always the current
engine, never a stale copy. Edit the package, rerun the bundler.

## The commands

| Command | What it does |
|---|---|
| `1of1 new <path>` | Write a blank intake to fill in from the street |
| `1of1 teaser <intake>` | Free report card: Audience Lock + Report Card only |
| `1of1 audit <intake>` | Full audit: every module, plus playbook learning |
| `1of1 compass <intake>` | Starting-from-zero: direction + first 30 moves |
| `1of1 progress <slug>` | Print a client's living file |
| `1of1 playbook` | What the engine has learned across all clients |
| `1of1 street "<name>" a.yaml b.yaml ...` | The Street Index: teaser a whole street into a public scoreboard |
| `1of1 founders research [--count N] [--focus cafe]` | Study a new batch of successful entrepreneurs |
| `1of1 founders list [--category cafe]` | Browse the founder library |

Flags shared by the run commands (`teaser`, `audit`, `compass`, `street`):
`--mock` (canned outputs, no API), `--model` (override the Claude model),
`--home` (where `clients/` and `playbook/` land), `--print` (dump the
markdown to the terminal). `progress` and `playbook` take `--home` only.

## The Founder Study

The engine doesn't just study shops — it studies the people who've already
won. `1of1 founders research` has the engine's deepest research setting
study a batch of successful entrepreneurs from the public record: how they
started, the 3-5 skills that actually did the work, and — the part that
matters — each skill translated to what a small local shop can do with it
this month. Profiles land in `founders/founders.jsonl` (committed to the
repo: founders are public figures, there's no client data here).

Their skills reach clients automatically: the Signature Engine and the
Compass pull category-matched founder lessons into their prompts as leads
— translate, don't name-drop. So a Bangkok cafe's signature moves can
carry the working habits of someone who started with one stall.

**The loop runs itself.** A scheduled workflow
(`.github/workflows/founder-research.yml`) studies a fresh batch every 2
days and commits it, so the library keeps growing without anyone
remembering to run it. To turn it on: merge to the default branch and add
`ANTHROPIC_API_KEY` as a repository Actions secret; without the secret it
skips quietly. House rules are in the research prompt: public record only,
respect always, no invented quotes or numbers, and duplicates are refused
by name.

The Founder Study is **unpriced for now** — it ships inside audits and
compass runs while we test it, and gets a price only if it earns one.

## The engine's brain

The whole pipeline runs on `claude-fable-5` — the smartest widely
available Claude model — with two upgrades wired in:

- **Server-side fallback**: if a stage is ever declined, the API re-runs
  it on the next-best model inside the same call instead of failing the
  audit (disable with `ONEOFONE_NO_FALLBACKS=1`).
- **Effort control**: founder research runs at the model's deepest
  `xhigh` setting; regular stages run at the default depth.

Override the model per-run with `--model` or `ONEOFONE_MODEL`.

## How it gets smarter

Every audit and compass run appends what it learned — technique, why it
works, for which kind of shop, in which city — to `playbook/playbook.jsonl`,
and every re-audit adds outcomes: what the owner actually changed, with the
score movement observed afterwards. Later runs for similar shops get those
lines injected into their prompts.
Running in Bangkok and the US at the same time doubles the learning. That
database is the moat, which is why `playbook/` and `clients/` are
**gitignored**: client data and learnings live in private storage, never in
a shared repo.

## Trust rules (built into the code, not the pitch)

- **Simulated means simulated.** The Lens Panel is AI role-play and the
  renderer labels it that way in every report — the model can't forget it,
  because the label isn't the model's job.
- **No promised results.** Every report ends with: we promise the research,
  the plan, the moves, and the tracking file. Outcomes belong to the owner.
  There is a test that fails if that footer ever disappears.
- **Public info only.** The Twin Study extracts fundamentals (posting
  rhythm, pricing psychology, loyalty mechanics, formats) — never a
  business's soul. Learn from, never trash.
- **Student-run and AI-powered, said out loud.** It's in the footer of
  every report; it explains the price honestly.
- **Prices public.** Both price lists are published here and on the site;
  each teaser renders the list matching the intake's country:

| | US | Thailand |
|---|---|---|
| Teaser report card | Free | ฟรี |
| Full report (Compass or full audit) | US $79 | 1,490 บาท |
| Monthly (content engine + Progress File + re-audit) | US $39 | 790 บาท |
| Field layer (visit, real testers, filming) | US $199 | 3,900 บาท |

No contracts. Card/Stripe in the US; PromptPay QR or bank transfer in
Thailand. Real receipts.

## The first test (2 weeks)

Each side picks one street. Hand-make **5 free report cards per city**
(`1of1 street` exists for exactly this) and deliver them to real owners.
Count replies and count who asks *"how do I fix this."* Replies are the
vote. If nobody bites after real pushes, re-aim before sinking a semester
into it.

## Repo layout

```
src/oneofone/
  schemas.py     typed models for intake + every stage output
  config.py      runtime settings: model, mock, home (env-overridable)
  pipeline.py    the engine: stages + the two doors
  prompts.py     per-stage prompts (audience lock injected everywhere)
  guardrails.py  the non-negotiables, injected into every prompt
  llm.py         the one place we call Claude (structured outputs)
  mocks.py       canned outputs so everything runs keyless
  render.py      bilingual markdown: reports, progress, street index
  progress.py    the living file per client
  playbook.py    the shared learnings database
  founders.py    the Founder Study library (entrepreneur skills)
  cli.py         the 1of1 command
examples/        three filled intakes to play with
founders/        the committed founder library (auto-grown every 2 days)
1of1.py          the whole engine as ONE file (generated — see tools/bundle.py)
tools/bundle.py  rebuilds 1of1.py from the package
tests/           the whole pipeline in mock mode, incl. trust-rule tests
docs/            the founding brief + how the engine works
```

## Team

Bangkok side (ISB ×2): Thai outreach, Bangkok field work, Thai-language
everything. US side (Blair): US outreach, US field work, product and AI
pipeline. Everyone feeds the playbook database.
