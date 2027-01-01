# Project working instructions

- Read `docs/PROJECT_CHARTER.md`, `docs/ROADMAP.md`, `docs/DESIGN_DECISIONS.md`, and `docs/TESTING.md` before making substantive changes. Use the roadmap phase and the latest Git commit to resume.
- Keep the frozen raw HDB snapshot unchanged. Run `python -m src.snapshot` before data work and record explicit exclusions, assumptions, denominators, units, and missing-data handling. Do not deduplicate identical rows without a justified rule.
- Preserve the five finalized user tasks and verified answer oracles. Document any material proposed changes for review.
- Follow the staged workflow: FP-07 data preparation and EDA, FP-08 numbered wireframes/interactions, FP-09 implementation, FP-10 testing/deployment. Do not claim user testing, speed, public availability, or correctness that has not been verified.
- Keep student IDs, credentials, private course materials, personal administrative evidence, virtual environments, and disposable output out of this public repository.
- Run relevant tests, update the decision/testing/roadmap documents after milestones, and verify GitHub changes before reporting completion.
