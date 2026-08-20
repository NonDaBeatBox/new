# The founder library

`founders.jsonl` holds one studied entrepreneur per line: who they are,
how they started, 3-5 extractable skills each translated to what a small
local shop can do with it, and the lesson in one line.

Unlike `clients/` and `playbook/` (gitignored — client data and paid
learnings stay private), this library **is committed**: founders are
public figures studied from the public record, and the scheduled research
loop (`.github/workflows/founder-research.yml`, every 2 days) commits new
batches here so both sides of the team share one growing library.

- Study a batch by hand: `1of1 founders research` (add `--focus cafe` to lean it)
- Browse it: `1of1 founders list [--category cafe]`
- It feeds client work automatically: the Signature Engine and the Compass
  pull matched lessons from here into their prompts.

House rules, enforced in the research prompt: public record only, respect
always (setbacks are lessons, never gossip), and every skill must carry a
this-month translation for a local shop — trivia gets cut.
