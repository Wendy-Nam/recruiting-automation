# NOTICE / Attribution

This package is a portable, generalized recruiting automation skill. It combines and adapts materials from the following sources:

## 1) LinkedIn sourcing flow (adapted)
- Source: provided `linkedin-candidate-sourcing` shared template (internal/shared package)
- License: MIT
- Author: shared template
- Adapted files: `scripts/common.py`, `scripts/search_linkedin.py` (from `search_screen.py`), `scripts/render_report.py` (from `render_email.py`), `scripts/make_history_xlsx.py`, `templates/config.example.json`, `templates/evaluation.example.json`, `templates/env.example`, `references/power-automate-flow.md`, and report-format/rubric/guardrail guidance in `SKILL.md` and `references/`.
- Changes: generalized for industry/company-type agnostic use; renamed scripts for clarity; added channel selection, config validation, examples, install/docs, and safety notes.

## 2) JobKorea public talent search scripts (vendored)
- Source: NomaDamas/k-skill — `jobkorea-talent-search`
- URL: https://github.com/NomaDamas/k-skill
- License: MIT (see upstream LICENSE)
- Vendored files: `scripts/jobkorea_talent_search.py`, `scripts/jobkorea_talent_models.py`, `scripts/jobkorea_talent_parse.py`, `scripts/jobkorea_talent_search_condition.py`
- Changes: attribution header comments added; logic preserved for standalone use.

## 3) Saramin / JobKorea browser workflow guidance (summarized)
- Source: NomaDamas/k-skill — `saramin-talent-search/instruction.md`, `jobkorea-talent-search/instruction.md`
- URL: https://github.com/NomaDamas/k-skill
- License: MIT
- Use: workflow/guardrail summary in `references/channels.md` (no scraper script invented for Saramin).

## 4) Optional market-benchmark reference (summarized)
- Source: NomaDamas/k-skill — `job-posting-match/instruction.md` (jobseeker-side)
- Use: one optional market-benchmark note in `references/channels.md` only; not part of main hiring pipeline.

## k-skill legal/safety disclaimer (summary)
k-skill materials are provided for personal, lawful, non-bulk use. They are not official/affiliated with JobKorea, Saramin, Daangn, LinkedIn, or other services. Do not bypass login/2FA/paywalls/captchas, do not collect/store personal data at scale, and do not automate actions that require explicit user confirmation (paid unlock, contact reveal, proposal/send, apply/submit, payment). Users are responsible for complying with applicable laws, site terms, and privacy requirements.
