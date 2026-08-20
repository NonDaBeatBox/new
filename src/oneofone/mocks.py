"""Canned stage outputs for mock mode.

Used when ONEOFONE_MOCK=1 or --mock is passed: the pipeline, renderers,
progress files, and tests all run without an API key or network. The
content is a plausible Bangkok cafe so demo output reads like the real
thing (in English, whatever the intake language — mock mode is for
plumbing, not prose).
"""

from __future__ import annotations

from typing import Type, TypeVar

from pydantic import BaseModel

from . import schemas

T = TypeVar("T", bound=BaseModel)

_AUDIENCE = schemas.AudienceLock(
    audience="Bangkok office workers on weekday lunch breaks",
    profile=(
        "25-45, works within 400m, has 45 minutes and a group chat deciding "
        "where to eat. Spends 60-120 baht at lunch without thinking, but will "
        "not queue twice for a place that was slow once."
    ),
    desires=[
        "In and out in under 30 minutes",
        "A lunch set that removes the deciding",
        "Somewhere air-conditioned to sit with two colleagues",
        "A reason to pick this place in the group chat",
    ],
    platforms=[
        "LINE — Bangkok office lunches are organized in LINE groups",
        "Facebook — where this crowd still checks opening hours and menus",
        "Google Maps — the tiebreaker when the group can't decide",
    ],
    evidence=(
        "Reviews mention 'lunch', 'work', and 'slow at noon' repeatedly; the "
        "street is office towers; weekday 11:30-13:00 is the visible rush."
    ),
    youth_audience=False,
    confidence="medium — a weekday lunch-hour headcount would make it high",
)

_REPORT_CARD = schemas.ReportCard(
    one_of_one_score=54,
    sameness_score=71,
    headline=(
        "A genuinely good kitchen wearing the same outfit as every cafe on "
        "the street."
    ),
    grades=[
        schemas.CategoryGrade(
            area="Reviews & reputation",
            grade="B",
            note="4.3 stars and people love the khao soi — but the last owner reply was 8 months ago.",
        ),
        schemas.CategoryGrade(
            area="Menu & pricing",
            grade="B-",
            note="Fair prices, but 62 items deep — lunch crowds don't read novels.",
        ),
        schemas.CategoryGrade(
            area="Social presence",
            grade="D",
            note="Last post 6 weeks ago, and it was a stock photo. The kitchen deserves better.",
        ),
        schemas.CategoryGrade(
            area="Distinctiveness",
            grade="C-",
            note="Swap the sign with the cafe two doors down and nobody would notice by Friday.",
        ),
    ],
    strengths=[
        "The khao soi gets named in a third of reviews — that's a signature hiding in plain sight",
        "Regulars mention staff by name",
    ],
    weaknesses=[
        "Nothing on the street-facing side says what to order or why to care",
        "No answer to 'why here' that a first-timer could repeat to a friend",
    ],
    quick_wins=[
        "Reply to the 10 most recent Google reviews this week, in the owner's voice",
        "Put one dish — the khao soi — on a sign at the door with a price",
        "Post the day's lunch set to the shop's LINE at 10:45, every weekday",
    ],
    sameness_evidence=(
        "Same pastel interior, same 60-item menu, same silent socials as four "
        "neighboring cafes within 200 meters."
    ),
)

_LENS_PANEL = schemas.LensPanel(
    reviews=[
        schemas.LensReview(
            persona="Office regular",
            persona_detail="Simulated: 34, accountant two buildings over, eats out every workday.",
            first_impression="Line looks slow. Menu board has too many words to read from the door.",
            verdict="Food's honestly good, but I pick places my group chat can decide on in one message.",
            would_return=True,
            one_fix="A fixed lunch set with a name I can type in the group chat.",
        ),
        schemas.LensReview(
            persona="First-time walk-in",
            persona_detail="Simulated: 28, new to the neighborhood, choosing by storefront.",
            first_impression="Can't tell what this place is best at from outside.",
            verdict="It read as 'another cafe', so I almost walked past it.",
            would_return=True,
            one_fix="One hero dish photo at eye level by the door.",
        ),
        schemas.LensReview(
            persona="Office lunch group organizer",
            persona_detail="Simulated: 41, picks lunch for six colleagues daily in LINE.",
            first_impression="No menu I can forward. I'm not typing 62 items into chat.",
            verdict="If I can't forward it, it doesn't exist at noon.",
            would_return=False,
            one_fix="A daily one-image lunch-set post I can forward as-is.",
        ),
        schemas.LensReview(
            persona="Rival owner",
            persona_detail="Simulated: runs a competing cafe 300m away.",
            first_impression="Their khao soi could hurt me if they ever pointed at it.",
            verdict="They're not my problem until they pick a lane. Right now they're everyone's second choice.",
            would_return=False,
            one_fix="Stop being a general cafe; be the khao soi lunch place.",
        ),
    ],
    shared_complaint="Nobody can say — or forward — what this place is best at.",
)

_TWIN_STUDY = schemas.TwinStudy(
    twins=[
        schemas.Twin(
            name="A lunch-set kitchen near Tanjong Pagar",
            where="Singapore CBD",
            what_they_win_with="One rotating set menu, photographed and posted at the same time every workday.",
            techniques=[
                schemas.TwinTechnique(
                    technique="Posts the day's set at 10:45 sharp, same frame, same angle",
                    kind="posting_rhythm",
                    why_it_works="Office groups decide lunch between 10:30 and 11:30; the post arrives inside the decision window.",
                    adaptation="Post the khao soi set to LINE and Facebook at 10:45 with the day's side dish.",
                ),
                schemas.TwinTechnique(
                    technique="Set price ends in 9 and includes a drink",
                    kind="pricing_psychology",
                    why_it_works="Bundling kills the second decision; one number is forwardable.",
                    adaptation="129-baht khao soi set with Thai tea; one number on the sign, same number in the post.",
                ),
            ],
        ),
        schemas.Twin(
            name="A barbacoa counter with a Tuesday-only item",
            where="Austin, TX",
            what_they_win_with="Scarcity with a schedule: one item exists one day a week, and the neighborhood knows which.",
            techniques=[
                schemas.TwinTechnique(
                    technique="A named weekly special that never changes its day",
                    kind="format",
                    why_it_works="A recurring ritual is a reason to return on a schedule — loyalty without a punch card.",
                    adaptation="'Friday Braise' — one northern dish that only exists Fridays, announced Thursday.",
                ),
            ],
        ),
    ],
    pattern=(
        "Winners with office crowds compress choice: one set, one number, one "
        "time of day — repeated until it's a habit."
    ),
)

_SIGNATURE = schemas.SignatureEngine(
    sameness_map=[
        "Pastel minimal interior with one neon sign",
        "60+ item menu covering every Thai and Western standard",
        "Instagram of latte art close-ups, posted whenever",
        "10%-off loyalty card nobody carries",
        "The word 'homemade' on the window",
    ],
    moves=[
        schemas.SignatureMove(
            name="The 11:45 Pot",
            move=(
                "One pot of the grandmother's khao soi recipe, finished at 11:45 "
                "daily, served until the pot is empty. The pot itself sits visible "
                "on the counter."
            ),
            desire_served="A lunch set that removes the deciding — and a reason to pick this place in the group chat.",
            only_them_because="The recipe is the owner's grandmother's from Lampang; the story is already in their reviews.",
            first_step="This week: run it Thursday and Friday only, count portions, photograph the empty pot.",
            cost="cheap — one extra prep hour and a counter burner",
        ),
        schemas.SignatureMove(
            name="The Forwardable Lunch Card",
            move=(
                "One image, remade daily: today's set, one price, pickup time. "
                "Designed to be forwarded into office LINE groups as-is."
            ),
            desire_served="In and out in under 30 minutes — the decision happens before they leave the desk.",
            only_them_because="They already have the lunch crowd's trust; no neighbor posts anything forwardable.",
            first_step="Make Monday's card tonight from a phone template; post at 10:45.",
            cost="free — 15 minutes a day",
        ),
    ],
)

_COMPASS = schemas.Compass(
    direction=(
        "Open a six-seat morning-only congee counter aimed at the office crowd "
        "that starts work before the malls open. Own 6:30-10:30 and close by noon."
    ),
    positioning="The counter is the 15-minute hot breakfast for office workers who hate skipping breakfast.",
    area_read=(
        "Three office towers within 300m, no sit-down breakfast within 500m; "
        "rents on the soi drop sharply one block off the main road, which the "
        "morning crowd will walk."
    ),
    culture_signals=[
        "Breakfast-as-ritual content is outperforming dinner content this year",
        "Office workers post 'small joys' formats — a named regular order fits it",
    ],
    watch_out=(
        "The most likely death: opening at mall hours and missing the only "
        "window this crowd exists in."
    ),
    first_30_moves=[
        schemas.CompassMove(order=n, move=m, why=w)
        for n, m, w in [
            (1, "Stand on the target soi 7:00-9:00 on a weekday and count walkers", "The whole idea rests on this number"),
            (2, "Count again on a rainy day", "Rain is the real Bangkok stress test"),
            (3, "List every breakfast option within 500m with prices", "You need the gap on paper"),
            (4, "Pick the one congee you'd defend forever", "One dish is a direction; five is a menu"),
            (5, "Cook it for 10 strangers, charge 20 baht, watch faces", "Paid faces tell the truth free ones won't"),
            (6, "Name the shop something a tired person can say", "The name travels by mouth at 7am"),
            (7, "Check the name against domains and social handles", "Working names die in registration"),
            (8, "Price the set: congee + patongo + tea, one number", "One number is forwardable"),
            (9, "Find the landlord one block off the main road", "The crowd walks a block; the rent doesn't"),
            (10, "Negotiate a 6-month term with a morning-only story", "Short terms fit unproven ideas"),
            (11, "Buy two rice pots before any decor", "The pot is the product; the decor is not"),
            (12, "Set up PromptPay and a printed QR", "The queue moves at payment speed"),
            (13, "Open a LINE Official Account", "This crowd organizes life in LINE"),
            (14, "Photograph the bowl in morning light, once, properly", "One great photo beats thirty passable ones"),
            (15, "Print one sign: the dish, the price, the hours", "The storefront should answer 'what and when'"),
            (16, "Soft-open for one tower's workers only, via one contact", "A contained first day surfaces fixable problems"),
            (17, "Time every order from hello to handoff", "The promise is 15 minutes; measure it"),
            (18, "Fix the single slowest step before day two", "Speed compounds; so does slowness"),
            (19, "Run week one Tuesday-Thursday only", "Three good days beat five ragged ones"),
            (20, "Learn ten regulars' orders by name", "Memory is the loyalty program"),
            (21, "Post the morning pot to LINE at 6:15 daily", "The decision happens on the walk in"),
            (22, "Ask every fifth customer what almost stopped them", "Objections are the growth list"),
            (23, "Add ONE side dish only when asked twice in a day", "Demand pulls the menu; boredom pushes it"),
            (24, "Set a weekly pot count and publish sellouts honestly", "Scarcity you can prove builds trust"),
            (25, "Invite the tower's office managers for a free Friday bowl", "One organizer brings twelve mouths"),
            (26, "Review prices after 200 bowls, not before", "Data over doubt"),
            (27, "Write down the opening checklist as it actually runs", "The playbook starts on paper"),
            (28, "Take one full day off; watch what breaks", "If it breaks without you, fix the system"),
            (29, "Hold a 'regulars name the next side' vote in LINE", "Ownership turns customers into recruiters"),
            (30, "Decide with the numbers: extend the lease or exit clean", "The first 30 moves end with a decision, not a drift"),
        ]
    ],
)


def _mock_by_model(output_model: Type[BaseModel]) -> BaseModel | None:
    table = {
        schemas.AudienceLock: _AUDIENCE,
        schemas.ReportCard: _REPORT_CARD,
        schemas.LensPanel: _LENS_PANEL,
        schemas.TwinStudy: _TWIN_STUDY,
        schemas.SignatureEngine: _SIGNATURE,
        schemas.Compass: _COMPASS,
    }
    return table.get(output_model)


def build(stage: str, output_model: Type[T]) -> T:
    canned = _mock_by_model(output_model)
    if canned is None:
        raise ValueError(f"No mock output defined for stage '{stage}' ({output_model.__name__})")
    return canned.model_copy(deep=True)
