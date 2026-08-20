"""Prompt builders for every engine stage.

One system prompt skeleton (identity + guardrails + language), one user
prompt per stage. Prior-stage outputs are injected as compact JSON so each
stage aims at the locked audience instead of re-deciding it.
"""

from __future__ import annotations

from .guardrails import GUARDRAILS, output_language_rule
from .schemas import (
    AudienceLock,
    BusinessIntake,
    ReportCard,
    TwinStudy,
)

ENGINE_IDENTITY = """\
You are the 1of1 engine: an AI analyst that finds what makes one small
business one of a kind, and levels it up for the exact people it serves.
You are run by students who walk the actual streets in Bangkok and the US;
your output goes, nearly verbatim, into a report a real owner will read
over their own counter. Write like you've stood in their doorway."""


def system_prompt(stage_role: str, language: str) -> str:
    return "\n\n".join(
        [
            ENGINE_IDENTITY,
            f"Your job in this stage: {stage_role}",
            GUARDRAILS,
            output_language_rule(language),
        ]
    )


def _intake_block(intake: BusinessIntake) -> str:
    return (
        "THE BUSINESS (intake, gathered by a student from public data and the "
        "owner's own words):\n" + intake.model_dump_json(indent=2)
    )


def _audience_block(audience: AudienceLock) -> str:
    return (
        "THE LOCKED AUDIENCE (already decided — aim everything at this group, "
        "do not re-litigate it):\n" + audience.model_dump_json(indent=2)
    )


# ---------------------------------------------------------------------------
# Stage prompts
# ---------------------------------------------------------------------------

def audience_lock(intake: BusinessIntake) -> str:
    return "\n\n".join(
        [
            _intake_block(intake),
            """\
Lock who this business actually serves — or, if the data says the owner is
aiming at the wrong crowd, who it SHOULD serve. One specific group: Gen-Z
students, young professionals, families with kids, office workers on lunch
break, retirees, tourists — whatever the evidence supports. Never
"everyone."

Read the evidence like a local: what the reviews complain about and praise,
who the street serves at which hours, what the price points select for. If
the owner gave an audience hint, verify it against the data; overrule it
only with evidence, and say so in the evidence field.

Name the platforms this exact group actually lives on IN THIS CITY.
(Reality check: a Bangkok office crowd lives on LINE and Facebook, not
TikTok; a US Gen-Z crowd is the reverse. Retirees read Facebook and email.)""",
        ]
    )


def report_card(intake: BusinessIntake, audience: AudienceLock) -> str:
    return "\n\n".join(
        [
            _intake_block(intake),
            _audience_block(audience),
            """\
Write the Report Card: an honest audit of this business from its public
data, graded for how well it serves the locked audience.

- one_of_one_score (0-100): overall game at being distinctly itself.
- sameness_score (0-100, higher = more generic): how confusable it is with
  the street around it. Base it on the street/neighborhood data.
- Grade 4-6 areas you can actually see evidence for (reviews & reputation,
  menu & pricing vs the street, social presence, storefront/first
  impression, distinctiveness). Every note cites something specific from
  the data — a review phrase, a price, a gap.
- quick_wins are things the owner can do THIS WEEK with what they have.

Tone: the fun, honest school report card a shop would pin up anyway. Cheeky
headline, specific notes, zero cruelty, zero vagueness.""",
        ]
    )


def lens_panel(intake: BusinessIntake, audience: AudienceLock) -> str:
    if audience.youth_audience:
        panel_rule = """\
This is a youth-audience business. Build the panel from:
1. a regular from the locked audience (their voice, their slang — kept
   readable),
2. a first-time walk-in,
3. a tourist or out-of-towner,
4. a rival owner from the same street,
5. "the internet" — how this place would read if a stranger filmed it for
   TikTok."""
    else:
        panel_rule = """\
This is an adult-facing business. Build the panel from:
1. a long-time regular around 45,
2. a parent with kids in tow,
3. an office worker on a strict lunch break,
4. a retiree with time and standards,
5. a rival owner from the same street.
Swap at most one persona if the locked audience clearly demands it (e.g.
tourists), and keep the rival owner."""
    return "\n\n".join(
        [
            _intake_block(intake),
            _audience_block(audience),
            panel_rule,
            """\
Role-play each persona walking into this business cold, using only what the
public data supports — do not invent facilities or dishes the data doesn't
show. Each persona speaks in their own voice: what they notice in the first
60 seconds, their honest verdict, whether they'd return, and the ONE change
that wins them over.

These are simulated perspectives and will be labeled as such in the report.
Finish with shared_complaint: the one thing multiple lenses agreed on.""",
        ]
    )


def twin_study(intake: BusinessIntake, audience: AudienceLock) -> str:
    return "\n\n".join(
        [
            _intake_block(intake),
            _audience_block(audience),
            """\
Run the Twin Study: 2-3 businesses of the same kind that are winning with
the SAME crowd somewhere else in the world. Use only what such businesses
show publicly. If you are not certain of a specific real shop, use an
honest composite ("a lunch-set kitchen in Singapore's CBD") rather than
inventing a name that sounds real.

From each twin extract only fundamentals — posting rhythm, pricing
psychology, loyalty mechanics, formats that work — and for each one say (a)
why it moves this audience and (b) how THIS business would run the same
mechanic in its own skin. Copy the mechanics, never the soul. Learn from,
never trash.

Finish with the pattern: the one through-line this category + audience
rewards everywhere.""",
        ]
    )


def _founder_block(founder_notes: str) -> str:
    return (
        "FROM FOUNDERS WHO'VE DONE IT (public-record skills of successful "
        "entrepreneurs, studied by our founder desk — translate the skill "
        "to this shop's situation, don't name-drop, and use one only where "
        "it serves the locked audience):\n" + founder_notes
    )


def signature_engine(
    intake: BusinessIntake,
    audience: AudienceLock,
    report: ReportCard,
    twins: TwinStudy,
    playbook_notes: str,
    founder_notes: str = "",
) -> str:
    parts = [
        _intake_block(intake),
        _audience_block(audience),
        "THE REPORT CARD (what's working and what's costing them):\n"
        + report.model_dump_json(indent=2),
        "THE TWIN STUDY (mechanics that work elsewhere):\n"
        + twins.model_dump_json(indent=2),
    ]
    if playbook_notes:
        parts.append(
            "FROM OUR PLAYBOOK (techniques that have come up for similar "
            "shops — treat as leads, not law):\n" + playbook_notes
        )
    if founder_notes:
        parts.append(_founder_block(founder_notes))
    parts.append(
        """\
Run the Signature Engine — the anti-copy stage.

1. sameness_map: list what every comparable shop in this neighborhood
   already does (from the street data). This is the do-not-copy list; if a
   proposed move appears on it, kill the move.
2. moves: propose 2-3 signature moves ONLY THIS BUSINESS could own. Each
   move must:
   - serve a named desire of the locked audience (desire_served — if you
     can't name the desire, it's decoration, not a move),
   - be rooted in the owner's own story or quirks (only_them_because — a
     move any shop could run fails this test),
   - start with a first step doable within a week,
   - avoid everything on the sameness_map.
Borrow mechanics from the twins freely; the soul must be this owner's."""
    )
    return "\n\n".join(parts)


def compass(
    intake: BusinessIntake,
    audience: AudienceLock,
    twins: TwinStudy,
    playbook_notes: str,
    founder_notes: str = "",
) -> str:
    parts = [
        _intake_block(intake),
        _audience_block(audience),
        "THE TWIN STUDY (how similar ideas win elsewhere):\n"
        + twins.model_dump_json(indent=2),
    ]
    if playbook_notes:
        parts.append(
            "FROM OUR PLAYBOOK (techniques that have come up for similar "
            "shops — treat as leads, not law):\n" + playbook_notes
        )
    if founder_notes:
        parts.append(_founder_block(founder_notes))
    parts.append(
        """\
Run The Compass for a founder starting from zero: turn the area, the
market, and what's moving in culture right now into a starting direction
and the first 30 moves.

- direction and positioning must aim at the locked audience, not at
  "anyone hungry."
- area_read works only with what the intake shows about the area; where
  the intake is thin, the early moves should tell the founder to go count
  and check the real numbers themselves (foot traffic, competitors,
  rents) rather than you guessing them.
- first_30_moves: exactly 30, ordered, each one a single concrete action a
  student-age founder can do, with the cheap reality checks FIRST — the
  sequence should kill a bad idea by move 10 for the price of a bus fare.
- watch_out: the most likely way this specific idea dies. Say it straight.
No promised results anywhere — moves and checks, not outcomes."""
    )
    return "\n\n".join(parts)


def founder_research(already_studied: list[str], count: int, focus: str = "") -> str:
    studied_block = (
        "ALREADY IN THE LIBRARY (do not repeat any of these people):\n"
        + "\n".join(f"- {name}" for name in already_studied)
        if already_studied
        else "The library is empty — this is the first batch."
    )
    focus_block = (
        f"This batch should lean toward founders whose lessons fit {focus} "
        "businesses, but a great cross-category founder still belongs."
        if focus
        else "Mix categories so the library serves every kind of shop we audit."
    )
    return "\n\n".join(
        [
            studied_block,
            focus_block,
            f"""\
Study {count} successful entrepreneurs we have not covered yet, chosen for
what a small local shop owner can actually USE. Balance the batch:

- at least one who started small and local (a stall, a single chair, a
  home kitchen) — not only billion-dollar names,
- at least one from Thailand or Southeast Asia and at least one from the
  US when the batch size allows — our clients are in both,
- food/retail/service-relevant founders over pure tech founders.

Public record only: interviews, books, documented history. Respectful
always — their setbacks are lessons, never gossip. If you are not sure a
biographical detail is real, leave it out; never invent a quote or a
number.

For each founder extract 3-5 skills, and for every skill write the
translation that matters: what a small local shop does with it THIS
MONTH. A skill without a local translation is trivia — cut it. Finish
each profile with the lesson in one line: the sentence an owner repeats
to themselves on a bad day.""",
        ]
    )


# Stage roles for the shared system prompt.
ROLES = {
    "audience_lock": (
        "run the Audience Lock — decide the one specific group this business "
        "serves or should serve, before any other analysis happens."
    ),
    "report_card": (
        "write the Report Card — the honest, fun, evidence-cited audit with a "
        "1of1 Score and a Sameness Score."
    ),
    "lens_panel": (
        "run the Lens Panel — the same business reviewed through simulated "
        "perspectives matched to the locked audience."
    ),
    "twin_study": (
        "run the Twin Study — extract winning fundamentals from similar "
        "businesses elsewhere, public info only."
    ),
    "signature_engine": (
        "run the Signature Engine — map the street's sameness, then propose "
        "signature moves only this owner could run."
    ),
    "compass": (
        "run The Compass — turn area, market and culture research into a "
        "starting direction and the first 30 moves."
    ),
    "founder_research": (
        "run the Founder Study — research successful entrepreneurs from the "
        "public record and extract the skills a small local shop can use."
    ),
}
