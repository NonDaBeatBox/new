"""The engine: stage functions and the two doors.

Audit door:   audience lock -> report card -> lens panel -> twin study
              -> signature engine
Compass door: audience lock -> twin study -> compass

The teaser is the first two audit stages only — free value first; the rest
is the paid upgrade.
"""

from __future__ import annotations

from typing import Callable, Optional

from . import founders, playbook, prompts, schemas
from .config import Settings
from .llm import EngineLLM

ProgressFn = Callable[[str], None]


def _noop(_msg: str) -> None:
    return None


class Engine:
    def __init__(self, settings: Optional[Settings] = None, on_progress: ProgressFn = _noop):
        self.settings = settings or Settings()
        self.llm = EngineLLM(self.settings)
        self.on_progress = on_progress

    # -- stages -------------------------------------------------------------

    def _run(self, stage: str, prompt: str, output_model, language: str, effort=None):
        self.on_progress(f"[{stage}] running...")
        return self.llm.structured(
            stage=stage,
            system=prompts.system_prompt(prompts.ROLES[stage], language),
            prompt=prompt,
            output_model=output_model,
            effort=effort,
        )

    def audience_lock(self, intake: schemas.BusinessIntake) -> schemas.AudienceLock:
        return self._run(
            "audience_lock",
            prompts.audience_lock(intake),
            schemas.AudienceLock,
            intake.language.value,
        )

    def report_card(
        self, intake: schemas.BusinessIntake, audience: schemas.AudienceLock
    ) -> schemas.ReportCard:
        return self._run(
            "report_card",
            prompts.report_card(intake, audience),
            schemas.ReportCard,
            intake.language.value,
        )

    def lens_panel(
        self, intake: schemas.BusinessIntake, audience: schemas.AudienceLock
    ) -> schemas.LensPanel:
        return self._run(
            "lens_panel",
            prompts.lens_panel(intake, audience),
            schemas.LensPanel,
            intake.language.value,
        )

    def twin_study(
        self, intake: schemas.BusinessIntake, audience: schemas.AudienceLock
    ) -> schemas.TwinStudy:
        return self._run(
            "twin_study",
            prompts.twin_study(intake, audience),
            schemas.TwinStudy,
            intake.language.value,
        )

    def signature_engine(
        self,
        intake: schemas.BusinessIntake,
        audience: schemas.AudienceLock,
        report: schemas.ReportCard,
        twins: schemas.TwinStudy,
    ) -> schemas.SignatureEngine:
        notes = playbook.notes_for(
            self.settings, category=intake.category, audience=audience.audience
        )
        lessons = founders.lessons_for(self.settings, category=intake.category)
        return self._run(
            "signature_engine",
            prompts.signature_engine(intake, audience, report, twins, notes, lessons),
            schemas.SignatureEngine,
            intake.language.value,
        )

    def compass_stage(
        self,
        intake: schemas.BusinessIntake,
        audience: schemas.AudienceLock,
        twins: schemas.TwinStudy,
    ) -> schemas.Compass:
        notes = playbook.notes_for(
            self.settings, category=intake.category, audience=audience.audience
        )
        lessons = founders.lessons_for(self.settings, category=intake.category)
        return self._run(
            "compass",
            prompts.compass(intake, audience, twins, notes, lessons),
            schemas.Compass,
            intake.language.value,
        )

    def founder_research(self, count: int = 3, focus: str = "") -> schemas.FounderResearch:
        """Study a fresh batch of successful entrepreneurs (public record
        only) at the engine's deepest effort setting. The library is shared
        team infrastructure, so it's kept in English regardless of client
        language; lessons get translated when they're woven into a report."""
        return self._run(
            "founder_research",
            prompts.founder_research(
                founders.studied_names(self.settings), count=count, focus=focus
            ),
            schemas.FounderResearch,
            "en",
            effort="xhigh",
        )

    # -- doors --------------------------------------------------------------

    def run_teaser(self, intake: schemas.BusinessIntake) -> schemas.AuditResult:
        """The free report card: audience lock + report card, nothing else."""
        audience = self.audience_lock(intake)
        report = self.report_card(intake, audience)
        return schemas.AuditResult(intake=intake, audience=audience, report_card=report)

    def run_audit(self, intake: schemas.BusinessIntake) -> schemas.AuditResult:
        """The full audit — every module, aimed at the locked audience."""
        audience = self.audience_lock(intake)
        report = self.report_card(intake, audience)
        lenses = self.lens_panel(intake, audience)
        twins = self.twin_study(intake, audience)
        signature = self.signature_engine(intake, audience, report, twins)
        result = schemas.AuditResult(
            intake=intake,
            audience=audience,
            report_card=report,
            lens_panel=lenses,
            twin_study=twins,
            signature=signature,
        )
        playbook.learn_from_audit(self.settings, result)
        return result

    def run_compass(self, intake: schemas.BusinessIntake) -> schemas.CompassResult:
        """The starting-from-zero door."""
        audience = self.audience_lock(intake)
        twins = self.twin_study(intake, audience)
        compass = self.compass_stage(intake, audience, twins)
        result = schemas.CompassResult(
            intake=intake, audience=audience, twin_study=twins, compass=compass
        )
        playbook.learn_from_compass(self.settings, result)
        return result
