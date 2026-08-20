"""Typed data models for the 1of1 engine.

Every pipeline stage takes and returns one of these models. The LLM layer
uses them as structured-output schemas, so the model literally cannot hand
back a report card without a score or a signature move without the desire
it serves.
"""

from __future__ import annotations

import unicodedata
from datetime import date
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Intake
# ---------------------------------------------------------------------------

class Door(str, Enum):
    """Which door the client walks in through."""

    COMPASS = "compass"  # starting from zero: idea, no direction yet
    AUDIT = "audit"      # already running: full audit


class Language(str, Enum):
    EN = "en"
    TH = "th"


class Country(str, Enum):
    US = "us"
    TH = "th"


class Category(str, Enum):
    CAFE = "cafe"
    BOBA = "boba"
    RESTAURANT = "restaurant"
    BARBERSHOP = "barbershop"
    STREETWEAR = "streetwear"
    FAMILY_RESTAURANT = "family_restaurant"
    OFFICE_LUNCH = "office_lunch"
    OTHER = "other"


class PublicData(BaseModel):
    """What we could see from the street and the internet. Public info only."""

    reviews: str = Field(
        default="",
        description="Pasted review excerpts (Google, Yelp, Wongnai...) with star context.",
    )
    socials: str = Field(
        default="",
        description="What their social presence looks like: platforms, posting rhythm, formats, follower counts.",
    )
    menu: str = Field(
        default="",
        description="Menu / product list with prices, as observed.",
    )
    pricing_notes: str = Field(
        default="",
        description="How their prices sit against the street: neighbors' comparable prices.",
    )
    street: str = Field(
        default="",
        description="The neighborhood: who walks by, what's nearby, what every shop on the street already does.",
    )


class BusinessIntake(BaseModel):
    """Everything the engine needs to run. Filled by hand for now; that's the point —
    a student walked the street or read the reviews to fill it."""

    name: str = Field(description="Business name (or working name for compass clients).")
    slug: str = Field(
        default="",
        description="Folder-safe id, e.g. 'baan-kafae-ari'. Derived from name if empty.",
    )
    door: Door = Field(default=Door.AUDIT)
    category: Category = Field(default=Category.OTHER)
    city: str = Field(description="City / neighborhood, e.g. 'Ari, Bangkok' or 'Silver Spring, MD'.")
    country: Country = Field(default=Country.US, description="Drives currency and price list.")
    language: Language = Field(default=Language.EN, description="Report output language.")
    audience_hint: str = Field(
        default="",
        description="Owner's guess at who they serve (the engine verifies or overrides it).",
    )
    owner_story: str = Field(
        default="",
        description="The owner's own story: why they started, what they care about.",
    )
    quirks: str = Field(
        default="",
        description="Oddities only this business has: the cat, the grandma recipe, the 4am dough.",
    )
    idea: str = Field(
        default="",
        description="Compass door only: the idea as the founder describes it.",
    )
    public_data: PublicData = Field(default_factory=PublicData)

    def resolved_slug(self) -> str:
        if self.slug:
            return self.slug
        # Combining marks (Thai tone/vowel marks) fail isalnum() but are part
        # of the word — keep them so บ้าน and บ่าน get distinct slugs.
        keep = [
            c.lower()
            if c.isalnum() or unicodedata.category(c) in ("Mn", "Mc")
            else "-"
            for c in self.name
        ]
        slug = "".join(keep)
        while "--" in slug:
            slug = slug.replace("--", "-")
        return slug.strip("-") or "client"


# ---------------------------------------------------------------------------
# Stage 0 — The Audience Lock
# ---------------------------------------------------------------------------

class AudienceLock(BaseModel):
    """Who this business actually serves, or should serve. One specific group.
    Runs before everything; every other stage aims at this group."""

    audience: str = Field(
        description="One specific group, named plainly. Never 'everyone'.",
    )
    profile: str = Field(
        description="Two or three sentences on who they are, their day, their money, their taste.",
    )
    desires: List[str] = Field(
        description="What this group actually wants from a place like this (3-6 items).",
    )
    platforms: List[str] = Field(
        description="Where this group actually lives online, with a word on why (e.g. 'LINE — Bangkok office workers organize lunch there').",
    )
    evidence: str = Field(
        description="Why we locked this group: signals from reviews, street, socials, or the owner's hint.",
    )
    youth_audience: bool = Field(
        description="True if the locked group is teens / Gen-Z — switches the lens panel and the human-layer testers.",
    )
    confidence: str = Field(
        description="'high', 'medium', or 'low' plus one clause on what would raise it.",
    )


# ---------------------------------------------------------------------------
# Stage 1 — The Report Card
# ---------------------------------------------------------------------------

class CategoryGrade(BaseModel):
    area: str = Field(description="What's being graded, e.g. 'Reviews & reputation', 'Menu & pricing'.")
    grade: str = Field(description="Letter grade A-F, plus/minus allowed.")
    note: str = Field(description="One honest, specific sentence. Fun is fine; vague is not.")


class ReportCard(BaseModel):
    """The audit. Fun, honest, a little cheeky — never cruel."""

    one_of_one_score: int = Field(
        ge=0, le=100,
        description="Overall game, 0-100. How strong is this business at being itself?",
    )
    sameness_score: int = Field(
        ge=0, le=100,
        description="0-100, higher = more generic. How confusable are they with every neighbor?",
    )
    headline: str = Field(
        description="One cheeky, honest line that sums the business up. The line an owner reads out loud.",
    )
    grades: List[CategoryGrade] = Field(
        description="4-6 graded areas from the public data.",
    )
    strengths: List[str] = Field(description="What's genuinely working (2-4).")
    weaknesses: List[str] = Field(description="What's costing them (2-4), said straight.")
    quick_wins: List[str] = Field(
        description="2-3 things fixable this week, each one concrete.",
    )
    sameness_evidence: str = Field(
        description="What specifically makes them blend in with the street, from the data.",
    )


# ---------------------------------------------------------------------------
# Stage 2 — The Lens Panel
# ---------------------------------------------------------------------------

class LensReview(BaseModel):
    persona: str = Field(description="Short label, e.g. 'Gen-Z regular', 'Parent with two kids'.")
    persona_detail: str = Field(description="One sentence of who this simulated person is.")
    first_impression: str = Field(description="What they notice in the first 60 seconds.")
    verdict: str = Field(description="Their honest take, in their own voice.")
    would_return: bool = Field(description="Would this person come back?")
    one_fix: str = Field(description="The single change that would win this person over.")


class LensPanel(BaseModel):
    """The same business through different simulated eyes, matched to the locked
    audience. ALWAYS labeled as simulated — these are AI role-plays, not people."""

    reviews: List[LensReview] = Field(description="4-5 personas matched to the audience lock.")
    shared_complaint: str = Field(
        description="The one thing multiple lenses agreed on — the loudest signal.",
    )


# ---------------------------------------------------------------------------
# Stage 3 — The Twin Study
# ---------------------------------------------------------------------------

class TwinTechnique(BaseModel):
    technique: str = Field(description="The mechanic, named plainly, e.g. 'posts the day's tray at 11:30 sharp'.")
    kind: str = Field(
        description="One of: posting_rhythm, pricing_psychology, loyalty_mechanics, format.",
    )
    why_it_works: str = Field(description="The fundamental underneath — why this moves the audience.")
    adaptation: str = Field(
        description="How THIS business runs the same mechanic without copying the twin's soul.",
    )


class Twin(BaseModel):
    name: str = Field(description="A real or composite business winning with the same crowd elsewhere. Public info only.")
    where: str = Field(description="City / scene, e.g. 'Bushwick, NYC' or 'Yongkang St, Taipei'.")
    what_they_win_with: str = Field(description="One sentence on their edge.")
    techniques: List[TwinTechnique] = Field(description="1-3 extractable fundamentals.")


class TwinStudy(BaseModel):
    """Businesses winning with the same crowd elsewhere. We extract fundamentals
    from public info only. Learn from, never trash. Copy the mechanics, never the soul."""

    twins: List[Twin] = Field(description="2-3 twins.")
    pattern: str = Field(
        description="The through-line across the twins: the shared fundamental this category+audience rewards.",
    )


# ---------------------------------------------------------------------------
# Stage 4 — The Signature Engine
# ---------------------------------------------------------------------------

class SignatureMove(BaseModel):
    name: str = Field(description="A name the owner would actually say out loud.")
    move: str = Field(description="What it is, concretely — what a customer sees, tastes, or gets.")
    desire_served: str = Field(
        description="REQUIRED ANSWER: which locked-audience desire does this serve? Name it.",
    )
    only_them_because: str = Field(
        description="The root in the owner's own story or quirks that makes this uncopyable.",
    )
    first_step: str = Field(description="The first concrete step, doable within a week.")
    cost: str = Field(description="'free', 'cheap', or 'investment' plus a phrase.")


class SignatureEngine(BaseModel):
    """The anti-copy stage: what everyone nearby does, minus that, plus the owner's
    own story = moves only they could own."""

    sameness_map: List[str] = Field(
        description="What every comparable shop nearby already does (4-8 items). The do-not-copy list.",
    )
    moves: List[SignatureMove] = Field(description="2-3 signature moves. Never more.")


# ---------------------------------------------------------------------------
# The Compass (starting-from-zero door)
# ---------------------------------------------------------------------------

class CompassMove(BaseModel):
    order: int = Field(ge=1, le=30)
    move: str = Field(description="One concrete action.")
    why: str = Field(description="One clause on why it's in the first 30.")


class Compass(BaseModel):
    """For someone with an idea and no direction: area + market + culture research
    turned into a starting direction and the first 30 moves."""

    direction: str = Field(
        description="The starting direction in two sentences: what to open, for whom, angled how.",
    )
    positioning: str = Field(
        description="The one-line position: '<name> is the ___ for ___ who ___'.",
    )
    area_read: str = Field(description="What the area actually supports: foot traffic, gaps, rents-vs-crowd logic.")
    culture_signals: List[str] = Field(
        description="What's moving in culture right now that this idea can ride (2-4).",
    )
    watch_out: str = Field(description="The most likely way this idea dies, said straight.")
    first_30_moves: List[CompassMove] = Field(description="Exactly 30 ordered moves from zero to open.")


# ---------------------------------------------------------------------------
# The Founder Study — skills of people who've already done it
# ---------------------------------------------------------------------------

class FounderSkill(BaseModel):
    skill: str = Field(description="The skill, habit, or principle, named plainly.")
    kind: str = Field(
        description="One of: mindset, marketing, product, operations, money, resilience.",
    )
    how_they_used_it: str = Field(
        description="One concrete, public-record moment where this skill showed up in their journey.",
    )
    for_a_local_shop: str = Field(
        description="The same skill translated to a small local business — something an owner could do this month.",
    )


class FounderProfile(BaseModel):
    """One successful entrepreneur, studied from the public record only."""

    name: str = Field(description="Their real, public name.")
    known_for: str = Field(description="The business or brand they built.")
    origin: str = Field(
        description="Where and how they started — country, scene, starting resources.",
    )
    arc: str = Field(
        description="Their journey in 2-3 sentences, public record only. Respectful, no gossip.",
    )
    skills: List[FounderSkill] = Field(description="3-5 extractable skills.")
    lesson_in_one_line: str = Field(
        description="The takeaway an owner could repeat to themselves on a bad day.",
    )
    relevant_to: List[str] = Field(
        description="Which shop categories this founder's lessons fit best "
        "(cafe, boba, restaurant, barbershop, streetwear, family_restaurant, "
        "office_lunch, other).",
    )
    studied_on: Optional[date] = Field(
        default=None, description="Set by the library when stored; leave null.",
    )


class FounderResearch(BaseModel):
    """One research run: a fresh batch of founders not yet in the library."""

    founders: List[FounderProfile] = Field(description="The batch, 2-4 profiles.")


# ---------------------------------------------------------------------------
# Results, progress, playbook
# ---------------------------------------------------------------------------

class AuditResult(BaseModel):
    """Everything a full audit produces, in one object."""

    intake: BusinessIntake
    audience: AudienceLock
    report_card: ReportCard
    lens_panel: Optional[LensPanel] = None
    twin_study: Optional[TwinStudy] = None
    signature: Optional[SignatureEngine] = None

    @property
    def is_teaser(self) -> bool:
        return self.lens_panel is None


class CompassResult(BaseModel):
    intake: BusinessIntake
    audience: AudienceLock
    twin_study: TwinStudy
    compass: Compass


class ProgressEntry(BaseModel):
    """One row in the living file."""

    day: date
    one_of_one_score: int
    sameness_score: int
    headline: str
    changed: List[str] = Field(default_factory=list, description="What the owner changed since last time.")
    next_moves: List[str] = Field(default_factory=list)


class PlaybookEntry(BaseModel):
    """One learned technique in the shared playbook database — the moat."""

    day: date
    city: str
    country: Country
    category: Category
    audience: str
    technique: str
    kind: str
    why_it_works: str
    source: str = Field(
        description="Where it came from: 'twin_study', 'signature', "
        "'progress' (an owner change with its observed score movement), "
        "or 'field'."
    )
