"""Markdown renderers for everything a client actually reads.

The LLM writes field content in the intake's language; this module supplies
the section headers, price lists, and the trust lines (simulated-panel
label, student-run disclosure, no-promised-results footer) in the same
language. Those trust lines are rendered here, not left to the model, so
they can never be forgotten.
"""

from __future__ import annotations

from datetime import date
from typing import List, Sequence, Tuple

from .schemas import (
    AuditResult,
    BusinessIntake,
    CompassResult,
    Country,
    ProgressEntry,
    ReportCard,
)

STRINGS = {
    "en": {
        "report_card": "The Report Card",
        "teaser_title": "The Report Card (free teaser)",
        "score_1of1": "1of1 Score",
        "score_sameness": "Sameness Score",
        "score_note": "1of1 Score: overall game, higher is better. Sameness Score: how generic vs the street, lower is better.",
        "audience": "Who this is aimed at",
        "grades": "Grades",
        "area": "Area",
        "grade": "Grade",
        "note": "Note",
        "strengths": "What's working",
        "weaknesses": "What's costing you",
        "quick_wins": "Do this week",
        "teaser_hook": "One thing to do this week",
        "lens_panel": "The Lens Panel",
        "lens_disclaimer": (
            "> **Simulated perspectives.** Every voice below is an AI role-play "
            "built from public data — not a real customer, and never presented as one."
        ),
        "would_return": "Would return",
        "one_fix": "The one fix",
        "shared_complaint": "What the whole panel agreed on",
        "twin_study": "The Twin Study",
        "twin_note": (
            "Businesses winning with the same crowd elsewhere — fundamentals "
            "extracted from public info only. Learn from, never trash."
        ),
        "pattern": "The pattern",
        "signature": "Signature Moves",
        "signature_note": (
            "Built from the sameness map (what everyone nearby already does) "
            "plus this owner's own story. Copy the mechanics, never the soul."
        ),
        "sameness_map": "The sameness map — what everyone nearby already does",
        "desire": "Desire this serves",
        "only_them": "Why only this business",
        "first_step": "First step (this week)",
        "cost": "Cost",
        "compass": "The Compass",
        "direction": "Starting direction",
        "positioning": "Positioning",
        "area_read": "The area read",
        "culture": "Moving in culture right now",
        "watch_out": "Watch out",
        "first_30": "The first 30 moves",
        "move": "Move",
        "why": "Why",
        "progress_file": "Progress File",
        "score_over_time": "Score over time",
        "date": "Date",
        "headline": "Headline",
        "changed": "Changed since last time",
        "next_moves": "Next moves",
        "yes": "yes",
        "no": "no",
        "upgrade_cta": "Want the full picture?",
        "upgrade_body": (
            "The full report adds the Lens Panel (your shop through five sets of "
            "eyes), the Twin Study (what's winning with your crowd elsewhere), and "
            "2-3 signature moves only you could own."
        ),
        "pricing_title": "Prices (public, no contracts, cancel anytime)",
        "street_index": "The Street Index",
        "street_note": (
            "A seasonal scoreboard of one street's shops — free, public, and how "
            "you found us. Every shop here can claim its full report."
        ),
        "shop": "Shop",
        "footer_promise": (
            "**What we never promise:** results. We promise the research, the "
            "plan, the signature moves, and the tracking file. Outcomes belong "
            "to the owner."
        ),
        "footer_identity": (
            "*Made by 1of1 — student-run and AI-powered, said out loud because "
            "it explains the price honestly. Built from public data; simulated "
            "perspectives are always labeled.*"
        ),
    },
    "th": {
        "report_card": "สมุดพกร้าน",
        "teaser_title": "สมุดพกร้าน (ฉบับชิมฟรี)",
        "score_1of1": "คะแนน 1of1",
        "score_sameness": "คะแนนความโหล",
        "score_note": "คะแนน 1of1: ฝีมือรวมของร้าน ยิ่งสูงยิ่งดี | คะแนนความโหล: เหมือนร้านอื่นแค่ไหน ยิ่งต่ำยิ่งดี",
        "audience": "รายงานนี้เล็งไปที่ใคร",
        "grades": "ผลการเรียน",
        "area": "หมวด",
        "grade": "เกรด",
        "note": "หมายเหตุ",
        "strengths": "อะไรที่ไปได้ดี",
        "weaknesses": "อะไรที่ทำให้เสียของ",
        "quick_wins": "ทำได้เลยสัปดาห์นี้",
        "teaser_hook": "เรื่องเดียวที่ควรทำสัปดาห์นี้",
        "lens_panel": "มุมมองจำลอง",
        "lens_disclaimer": (
            "> **มุมมองจำลองโดย AI** ทุกเสียงด้านล่างคือการสวมบทบาทโดย AI "
            "จากข้อมูลสาธารณะ — ไม่ใช่ลูกค้าจริง และเราไม่มีวันแอบอ้างว่าใช่"
        ),
        "would_return": "จะกลับมาไหม",
        "one_fix": "แก้เรื่องเดียวที่เปลี่ยนใจเขาได้",
        "shared_complaint": "สิ่งที่ทั้งแผงเห็นตรงกัน",
        "twin_study": "ร้านแฝดที่ไปได้ดี",
        "twin_note": (
            "ร้านแนวเดียวกันที่ชนะใจลูกค้ากลุ่มเดียวกันในที่อื่น — "
            "ถอดเฉพาะหลักการจากข้อมูลสาธารณะเท่านั้น เรียนรู้ ไม่เหยียบใคร"
        ),
        "pattern": "แพตเทิร์นที่เห็น",
        "signature": "ท่าไม้ตายของร้าน",
        "signature_note": (
            "สร้างจากแผนที่ความโหล (สิ่งที่ร้านแถวนี้ทำเหมือนกันหมด) "
            "บวกเรื่องราวของเจ้าของเอง — ลอกกลไกได้ แต่ห้ามลอกจิตวิญญาณ"
        ),
        "sameness_map": "แผนที่ความโหล — สิ่งที่ร้านแถวนี้ทำเหมือนกันหมด",
        "desire": "ตอบโจทย์ความต้องการไหนของลูกค้า",
        "only_them": "ทำไมต้องร้านนี้เท่านั้น",
        "first_step": "ก้าวแรก (ภายในสัปดาห์นี้)",
        "cost": "ต้นทุน",
        "compass": "เข็มทิศ",
        "direction": "ทิศทางตั้งต้น",
        "positioning": "ตำแหน่งของร้าน",
        "area_read": "อ่านทำเล",
        "culture": "กระแสที่กำลังมา",
        "watch_out": "จุดตาย ระวังให้ดี",
        "first_30": "30 ก้าวแรก",
        "move": "ก้าว",
        "why": "ทำไม",
        "progress_file": "แฟ้มความคืบหน้า",
        "score_over_time": "คะแนนตามเวลา",
        "date": "วันที่",
        "headline": "สรุปหนึ่งบรรทัด",
        "changed": "เปลี่ยนอะไรไปบ้างตั้งแต่ครั้งก่อน",
        "next_moves": "ก้าวต่อไป",
        "yes": "กลับมา",
        "no": "ไม่กลับ",
        "upgrade_cta": "อยากเห็นภาพเต็มไหม?",
        "upgrade_body": (
            "รายงานฉบับเต็มเพิ่ม มุมมองจำลอง (ร้านคุณผ่านสายตา 5 แบบ) "
            "ร้านแฝดที่ไปได้ดี (อะไรที่ชนะใจลูกค้ากลุ่มคุณในที่อื่น) "
            "และท่าไม้ตาย 2-3 ท่าที่มีแต่ร้านคุณทำได้"
        ),
        "pricing_title": "ราคา (เปิดเผย ไม่มีสัญญาผูกมัด ยกเลิกได้ทุกเมื่อ)",
        "street_index": "สกอร์บอร์ดประจำย่าน",
        "street_note": (
            "สกอร์บอร์ดตามฤดูกาลของร้านในย่านเดียว — ฟรี เปิดเผย "
            "และนี่แหละคือวิธีที่คุณเจอเรา ทุกร้านในลิสต์ขอรายงานฉบับเต็มได้"
        ),
        "shop": "ร้าน",
        "footer_promise": (
            "**สิ่งที่เราไม่มีวันสัญญา:** ผลลัพธ์ เราสัญญาแค่งานวิจัย แผน "
            "ท่าไม้ตายเฉพาะร้าน และแฟ้มติดตามผล — ผลลัพธ์เป็นของเจ้าของร้าน"
        ),
        "footer_identity": (
            "*จัดทำโดย 1of1 — ทีมนักเรียน ขับเคลื่อนด้วย AI พูดตรงๆ "
            "เพราะมันอธิบายราคาของเราอย่างซื่อสัตย์ ทำจากข้อมูลสาธารณะ "
            "มุมมองจำลองติดป้ายกำกับเสมอ*"
        ),
    },
}

PRICING = {
    Country.US: {
        "en": [
            "| Free | Teaser report card |",
            "| US $79 | Full report (Compass or full audit) |",
            "| US $39 / month | Content engine + Progress File + monthly re-audit. Cancel anytime |",
            "| US $199 | Field layer: real visit, real testers, filming day |",
        ],
        "pay": {
            "en": "Pay by card or Stripe. Real receipts, prices public on the site.",
            "th": "จ่ายด้วยบัตรหรือ Stripe ใบเสร็จจริง ราคาเปิดเผยบนเว็บ",
        },
    },
    Country.TH: {
        "th": [
            "| ฟรี | สมุดพกฉบับชิม |",
            "| 1,490 บาท | รายงานฉบับเต็ม (เข็มทิศ หรือออดิทเต็ม) |",
            "| 790 บาท/เดือน | เครื่องยนต์คอนเทนต์ + แฟ้มความคืบหน้า + รีออดิททุกเดือน ยกเลิกได้ทุกเมื่อ |",
            "| 3,900 บาท | ภาคสนาม: ลงพื้นที่จริง ผู้ทดสอบตัวจริง วันถ่ายทำ |",
        ],
        "en": [
            "| Free | Teaser report card |",
            "| TH 1,490 baht | Full report (Compass or full audit) |",
            "| TH 790 baht / month | Content engine + Progress File + monthly re-audit. Cancel anytime |",
            "| TH 3,900 baht | Field layer: real visit, real testers, filming day |",
        ],
        "pay": {
            "en": "Pay by PromptPay QR or bank transfer. Real receipts, prices public on the site.",
            "th": "จ่ายผ่านพร้อมเพย์ (QR) หรือโอนธนาคาร ใบเสร็จจริง ราคาเปิดเผยบนเว็บ",
        },
    },
}


def _s(intake: BusinessIntake, key: str) -> str:
    lang = intake.language.value
    return STRINGS.get(lang, STRINGS["en"])[key]


def _pricing_block(intake: BusinessIntake) -> str:
    lang = intake.language.value
    country = PRICING[intake.country]
    rows = country.get(lang) or country.get("en") or next(
        v for k, v in country.items() if k != "pay"
    )
    pay_line = country["pay"].get(lang, country["pay"]["en"])
    header = "| | |\n|---|---|"
    return f"**{_s(intake, 'pricing_title')}**\n\n{header}\n" + "\n".join(rows) + f"\n\n{pay_line}"


def _footer(intake: BusinessIntake) -> str:
    return f"---\n\n{_s(intake, 'footer_promise')}\n\n{_s(intake, 'footer_identity')}"


def _scores_block(intake: BusinessIntake, card: ReportCard) -> str:
    return (
        f"**{_s(intake, 'score_1of1')}: {card.one_of_one_score}/100**  \n"
        f"**{_s(intake, 'score_sameness')}: {card.sameness_score}/100**\n\n"
        f"*{_s(intake, 'score_note')}*"
    )


def _grades_table(intake: BusinessIntake, card: ReportCard) -> str:
    head = f"| {_s(intake, 'area')} | {_s(intake, 'grade')} | {_s(intake, 'note')} |\n|---|---|---|"
    rows = "\n".join(f"| {g.area} | **{g.grade}** | {g.note} |" for g in card.grades)
    return f"{head}\n{rows}"


def _bullets(items: Sequence[str]) -> str:
    return "\n".join(f"- {item}" for item in items)


# ---------------------------------------------------------------------------
# The teaser — free value first; this file IS the marketing
# ---------------------------------------------------------------------------

def teaser(result: AuditResult) -> str:
    intake, card = result.intake, result.report_card
    parts = [
        f"# {intake.name} — {_s(intake, 'teaser_title')}",
        f"*{intake.city} · {date.today().isoformat()}*",
        f"## “{card.headline}”",
        _scores_block(intake, card),
        f"### {_s(intake, 'grades')}\n\n{_grades_table(intake, card)}",
        f"### {_s(intake, 'strengths')}\n\n{_bullets(card.strengths[:2])}",
        f"### {_s(intake, 'weaknesses')}\n\n{_bullets(card.weaknesses[:2])}",
        f"### {_s(intake, 'teaser_hook')}\n\n{_bullets(card.quick_wins[:1])}",
        f"## {_s(intake, 'upgrade_cta')}\n\n{_s(intake, 'upgrade_body')}",
        _pricing_block(intake),
        _footer(intake),
    ]
    return "\n\n".join(parts) + "\n"


# ---------------------------------------------------------------------------
# The full report
# ---------------------------------------------------------------------------

def full_report(result: AuditResult) -> str:
    intake, card = result.intake, result.report_card
    parts = [
        f"# {intake.name} — 1of1",
        f"*{intake.city} · {date.today().isoformat()}*",
        f"## “{card.headline}”",
        _scores_block(intake, card),
        f"### {_s(intake, 'audience')}\n\n**{result.audience.audience}**\n\n"
        f"{result.audience.profile}\n\n{_bullets(result.audience.platforms)}",
        f"## {_s(intake, 'report_card')}\n\n{_grades_table(intake, card)}",
        f"### {_s(intake, 'strengths')}\n\n{_bullets(card.strengths)}",
        f"### {_s(intake, 'weaknesses')}\n\n{_bullets(card.weaknesses)}",
        f"### {_s(intake, 'quick_wins')}\n\n{_bullets(card.quick_wins)}",
    ]

    if result.lens_panel:
        panel = result.lens_panel
        lens_parts = [f"## {_s(intake, 'lens_panel')}", _s(intake, "lens_disclaimer")]
        for review in panel.reviews:
            returns = _s(intake, "yes") if review.would_return else _s(intake, "no")
            lens_parts.append(
                f"### {review.persona}\n\n"
                f"*{review.persona_detail}*\n\n"
                f"{review.first_impression}\n\n"
                f"“{review.verdict}”\n\n"
                f"- {_s(intake, 'would_return')}: **{returns}**\n"
                f"- {_s(intake, 'one_fix')}: {review.one_fix}"
            )
        lens_parts.append(f"**{_s(intake, 'shared_complaint')}:** {panel.shared_complaint}")
        parts.append("\n\n".join(lens_parts))

    if result.twin_study:
        twins = result.twin_study
        twin_parts = [f"## {_s(intake, 'twin_study')}", f"*{_s(intake, 'twin_note')}*"]
        for twin in twins.twins:
            technique_lines = "\n".join(
                f"- **{t.technique}** ({t.kind}) — {t.why_it_works}\n  - → {t.adaptation}"
                for t in twin.techniques
            )
            twin_parts.append(
                f"### {twin.name} — {twin.where}\n\n{twin.what_they_win_with}\n\n{technique_lines}"
            )
        twin_parts.append(f"**{_s(intake, 'pattern')}:** {twins.pattern}")
        parts.append("\n\n".join(twin_parts))

    if result.signature:
        sig = result.signature
        sig_parts = [
            f"## {_s(intake, 'signature')}",
            f"*{_s(intake, 'signature_note')}*",
            f"### {_s(intake, 'sameness_map')}\n\n{_bullets(sig.sameness_map)}",
        ]
        for move in sig.moves:
            sig_parts.append(
                f"### {move.name}\n\n"
                f"{move.move}\n\n"
                f"- {_s(intake, 'desire')}: **{move.desire_served}**\n"
                f"- {_s(intake, 'only_them')}: {move.only_them_because}\n"
                f"- {_s(intake, 'first_step')}: {move.first_step}\n"
                f"- {_s(intake, 'cost')}: {move.cost}"
            )
        parts.append("\n\n".join(sig_parts))

    parts.append(_footer(intake))
    return "\n\n".join(parts) + "\n"


# ---------------------------------------------------------------------------
# The Compass report
# ---------------------------------------------------------------------------

def compass_report(result: CompassResult) -> str:
    intake, compass = result.intake, result.compass
    parts = [
        f"# {intake.name} — {_s(intake, 'compass')}",
        f"*{intake.city} · {date.today().isoformat()}*",
        f"## {_s(intake, 'direction')}\n\n{compass.direction}\n\n**{compass.positioning}**",
        f"### {_s(intake, 'audience')}\n\n**{result.audience.audience}**\n\n"
        f"{result.audience.profile}\n\n{_bullets(result.audience.platforms)}",
        f"### {_s(intake, 'area_read')}\n\n{compass.area_read}",
        f"### {_s(intake, 'culture')}\n\n{_bullets(compass.culture_signals)}",
        f"### {_s(intake, 'watch_out')}\n\n{compass.watch_out}",
    ]

    twins = result.twin_study
    twin_parts = [f"## {_s(intake, 'twin_study')}", f"*{_s(intake, 'twin_note')}*"]
    for twin in twins.twins:
        technique_lines = "\n".join(
            f"- **{t.technique}** ({t.kind}) — {t.why_it_works}\n  - → {t.adaptation}"
            for t in twin.techniques
        )
        twin_parts.append(
            f"### {twin.name} — {twin.where}\n\n{twin.what_they_win_with}\n\n{technique_lines}"
        )
    parts.append("\n\n".join(twin_parts))

    moves_head = f"| # | {_s(intake, 'move')} | {_s(intake, 'why')} |\n|---|---|---|"
    moves_rows = "\n".join(
        f"| {m.order} | {m.move} | {m.why} |" for m in compass.first_30_moves
    )
    parts.append(f"## {_s(intake, 'first_30')}\n\n{moves_head}\n{moves_rows}")

    parts.append(_pricing_block(intake))
    parts.append(_footer(intake))
    return "\n\n".join(parts) + "\n"


# ---------------------------------------------------------------------------
# The Progress File
# ---------------------------------------------------------------------------

def progress_file(intake: BusinessIntake, history: List[ProgressEntry]) -> str:
    parts = [
        f"# {intake.name} — {_s(intake, 'progress_file')}",
        f"*{intake.city}*",
    ]
    if history:
        head = (
            f"| {_s(intake, 'date')} | {_s(intake, 'score_1of1')} | "
            f"{_s(intake, 'score_sameness')} | {_s(intake, 'headline')} |\n|---|---|---|---|"
        )
        rows = "\n".join(
            f"| {e.day.isoformat()} | {e.one_of_one_score} | {e.sameness_score} | {e.headline} |"
            for e in history
        )
        parts.append(f"## {_s(intake, 'score_over_time')}\n\n{head}\n{rows}")

        latest = history[-1]
        if latest.changed:
            parts.append(f"## {_s(intake, 'changed')}\n\n{_bullets(latest.changed)}")
        if latest.next_moves:
            parts.append(f"## {_s(intake, 'next_moves')}\n\n{_bullets(latest.next_moves)}")
    parts.append(_footer(intake))
    return "\n\n".join(parts) + "\n"


# ---------------------------------------------------------------------------
# The Street Index
# ---------------------------------------------------------------------------

def street_index(
    street_name: str,
    rows: List[Tuple[BusinessIntake, ReportCard]],
    language: str = "en",
) -> str:
    strings = STRINGS.get(language, STRINGS["en"])
    ranked = sorted(rows, key=lambda r: r[1].one_of_one_score, reverse=True)
    head = (
        f"| # | {strings['shop']} | {strings['score_1of1']} | "
        f"{strings['score_sameness']} | {strings['headline']} |\n|---|---|---|---|---|"
    )
    body = "\n".join(
        f"| {i} | {intake.name} | {card.one_of_one_score} | {card.sameness_score} | {card.headline} |"
        for i, (intake, card) in enumerate(ranked, start=1)
    )
    return (
        f"# {strings['street_index']} — {street_name}\n\n"
        f"*{date.today().isoformat()}*\n\n"
        f"{strings['street_note']}\n\n"
        f"{head}\n{body}\n"
    )
