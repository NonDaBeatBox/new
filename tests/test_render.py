"""The trust rules live in the renderer — these tests are the guardrail audit."""

import re

from oneofone import render
from oneofone.pipeline import Engine
from oneofone.schemas import Country, Language


def test_full_report_labels_lens_panel_as_simulated(settings, audit_intake):
    result = Engine(settings).run_audit(audit_intake)
    report = render.full_report(result)
    assert "Simulated perspectives" in report
    assert "not a real customer" in report


def test_reports_never_promise_results(settings, audit_intake):
    result = Engine(settings).run_audit(audit_intake)
    for markdown in (render.full_report(result), render.teaser(result)):
        assert "What we never promise" in markdown
        assert "Outcomes belong to the owner" in markdown
        assert "student-run" in markdown


def test_teaser_withholds_the_paid_modules(settings, audit_intake):
    result = Engine(settings).run_audit(audit_intake)
    teaser = render.teaser(result)
    # The teaser sells the upgrade; it must not give it away.
    assert "Twin Study" not in teaser.replace("the Twin Study (", "")  # CTA may name it
    assert result.signature.moves[0].name not in teaser
    for review in result.lens_panel.reviews:
        assert review.verdict not in teaser
    # And it shows the honest hook: scores, headline, one quick win.
    assert str(result.report_card.one_of_one_score) in teaser
    assert result.report_card.headline in teaser
    assert result.report_card.quick_wins[0] in teaser


def test_thai_intake_gets_thai_labels_and_thai_prices(settings, audit_intake):
    audit_intake.language = Language.TH
    audit_intake.country = Country.TH
    result = Engine(settings).run_teaser(audit_intake)
    teaser = render.teaser(result)
    assert "สมุดพกร้าน" in teaser        # Thai report card header
    assert "1,490 บาท" in teaser          # Thai price list
    assert "พร้อมเพย์" in teaser          # PromptPay, not Stripe
    assert "Stripe" not in teaser


def test_us_intake_gets_us_prices(settings, audit_intake):
    audit_intake.country = Country.US
    result = Engine(settings).run_teaser(audit_intake)
    teaser = render.teaser(result)
    assert "US $79" in teaser
    assert "Stripe" in teaser
    assert "บาท" not in teaser


def test_street_index_ranks_by_score(settings, audit_intake):
    result = Engine(settings).run_teaser(audit_intake)
    low = result.report_card.model_copy(deep=True)
    low.one_of_one_score = 10
    second = audit_intake.model_copy(deep=True)
    second.name = "Blander Cafe"
    index = render.street_index("Ari, Bangkok", [(second, low), (audit_intake, result.report_card)])
    first_pos = index.index(audit_intake.name)
    second_pos = index.index("Blander Cafe")
    assert first_pos < second_pos
    assert re.search(r"\|\s*1\s*\|", index)


def test_compass_report_contains_thirty_moves(settings, compass_intake):
    result = Engine(settings).run_compass(compass_intake)
    report = render.compass_report(result)
    assert "| 30 |" in report
    assert result.compass.positioning in report
    assert "What we never promise" in report
