from pathlib import Path

import pytest

from oneofone.config import Settings
from oneofone.schemas import BusinessIntake, Category, Country, Door, Language, PublicData


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings(mock=True, home=tmp_path)


@pytest.fixture
def audit_intake() -> BusinessIntake:
    return BusinessIntake(
        name="Baan Kafae",
        slug="baan-kafae-ari",
        door=Door.AUDIT,
        category=Category.CAFE,
        city="Ari, Bangkok",
        country=Country.TH,
        language=Language.EN,
        audience_hint="everyone who likes coffee",
        owner_story="Grandmother's khao soi recipe from Lampang.",
        quirks="Terrazzo floor, a cat named Mango.",
        public_data=PublicData(
            reviews="4.3 stars; khao soi praised; slow at lunch.",
            socials="IG quiet for 6 weeks; no LINE OA.",
            menu="62 items; khao soi 119 THB.",
            pricing_notes="Coffee priced with the street.",
            street="Office towers within 400m; four pastel cafes nearby.",
        ),
    )


@pytest.fixture
def compass_intake() -> BusinessIntake:
    return BusinessIntake(
        name="Morning Pot",
        door=Door.COMPASS,
        category=Category.RESTAURANT,
        city="Phrom Phong, Bangkok",
        country=Country.TH,
        language=Language.EN,
        idea="A morning-only congee counter near office towers.",
        public_data=PublicData(street="Three office towers within 300m."),
    )
