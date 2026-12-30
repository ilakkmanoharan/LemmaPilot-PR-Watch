# LemmaPilot PR Watch

Public accountability register for Ilakkuvaselvi Manoharan (@ilakkmanoharan)'s mathematical, scientific and formal-verification research contributions.

## Navigation

- [Priority cases and historical evidence](PRIORITY_CASES.md)
- [Public PR inventory](PUBLIC_PR_REGISTER.tsv)
- [Publication and venue register](VENUES.md)
- [Monitoring and immediate-delivery rules](AGENTS.md)
- [Public proof evidence](https://github.com/ilakkmanoharan/LemmaPilot-evidence)
- [Research catalogue](https://github.com/ilakkmanoharan/ilak-conjectures)

## Purpose

Track every research PR and venue submission from discovery through exact-source verification, public archive delivery, official submission, review, repair, and confirmed disposition. The private source-of-record and private backup remain private; only public-safe evidence, public URLs, and nonconfidential status summaries belong here. Private PRs must be tracked in the separate authorized private reconciliation ledger.

A successful Lean check is not a submission receipt. A public archive or fork PR is not an official accepted proof. Acceptance is not a merge. A preprint deposit is not peer review. A conditional theorem is not a proof of its underlying open physical hypotheses.

## Priority cases (initial baseline, December 28, 2026 CST)

- Owner reduction [#333550](https://github.com/lefttosolve2/open-math-agents/pull/333550) — merged December 25.
- Owner reduction [#336178](https://github.com/lefttosolve2/open-math-agents/pull/336178) — submitted December 22, 12:20 PM CST; merged December 25, 2:20 PM CST.
- Related exact H2 official submissions [#368505](https://github.com/lefttosolve2/open-math-agents/pull/368505) and [#369410](https://github.com/lefttosolve2/open-math-agents/pull/369410) — merged; no duplicate proof should be sent. Earlier independent exact H2 checker evidence is public [here](https://github.com/ilakkmanoharan/ilak-conjectures/blob/2bcb14250944900533c4bb26a743dc2b83a15ca3/research/yang-mills-wilson-2026-12-24/h2-certificates/README.md).
- Related [#399266](https://github.com/lefttosolve2/open-math-agents/pull/399266) — merged December 28, 9:00 PM CST; [#400903](https://github.com/lefttosolve2/open-math-agents/pull/400903) — official checker accepted at 9:16 PM CST; merge status requires live reconciliation. Earlier evidence supports attribution for the original reductions and related verified statements, not prior proof of every new later theorem.
- [#274551](https://github.com/lefttosolve2/open-math-agents/pull/274551) — rejected, closure/reopening workflow blocked by permissions at last confirmed check. Monitor actual status and [checker pin repair #289820](https://github.com/lefttosolve2/open-math-agents/pull/289820).

## Public tracking standards

Every item must have a stable repository/PR number or venue identifier, authorship, observed time, current status, exact public evidence where available, next actionable step and explicit blocker if any. Never report a private verification as publicly submitted without real receipt. Never misrepresent a closed competitor target, an open reviewer objection, a conditional result or a submitted manuscript as accepted.

Maintainers control upstream merge decisions. The watch follows up constructively, verifies checks, corrects eligible errors and reports unresolved blockers; it must not bypass review, duplicate submissions, or promise third-party approval.

This is an initial register, not a claim that every historical source or submission has already been examined. Coverage gaps must remain visible until reconciled.

## Initial inventory — December 28, 2026 CST

- **1,251** unique account-authored GitHub PR records discovered across **56** repositories (all states and historical dates; date shards under the GitHub search cap). All 381 PR-bearing rows parsed from the historical public catalogue matched a discovered PR; this is a metadata reconciliation, not fresh exact-head proof checking.
- **760** public PR records across 39 repositories: 465 open non-drafts, 177 open drafts, 70 merged, 48 closed without a merge.
- **491** private PR records across 17 repositories: tracked in a separate private ledger, not linked or mirrored here. Combined state counts: 782 open non-drafts, 282 open drafts, 135 merged, 52 closed without a merge.
- **244** distinct venue identifiers compiled from existing public records: 109 SciLayer, 98 Zenodo, 37 alphaXiv. These are indexed links, not 244 independently confirmed publications or submissions. See [venue link register](VENUE_LINKS.tsv).
- Current status of nine priority upstream PRs refreshed individually. Exact historical verification scope remains as documented in the public evidence.
- Search results depend on account access and indexing; inaccessible or unindexed records and venues are still coverage gaps. The inventory includes older account-authored software PRs for completeness; research actions must remain topic- and permission-specific.
- Next: check each open PR's exact head, CI/Lean scope, review thread, eligibility and merge policy, and reconcile all publication receipts. Reviewers and upstream maintainers control external merges.

## PR Watch Police Automation — implementation plan

- [Technical specification and workflow flowchart](police/SPECIFICATION.md)
- [Historical incident review and corrective actions](police/INCIDENT_REVIEW.md)
- [Maintainer / owner communication playbook](police/MAINTAINER_PLAYBOOK.md)

The implementation extends the existing single official-submission worker, independent daily reconciliation, publication pipeline and append-only backup. These are planning documents, not a new deployed standalone service.

## Operational Police runtime (29 Dec 2026)

- [Runtime and worker integration](police/RUNTIME.md)
- [Current audit status](police/STATUS-2026-12-29.md)
- [Prioritized public queue](police/runtime/queue-2026-12-29.tsv) and [coverage summary](police/runtime/summary-2026-12-29.json)
- [Fail-closed policy engine](police/engine.py) and [25 tests](police/tests/test_engine.py)
- [Append-only observation history](police/runtime/events-2026-12-29.jsonl)

The latest discovered inventory is 1,271 authored PRs (768 public, 503 private) plus 244 indexed venue links. Historical baseline above remains intact. The audited records are not a certification of full eligibility or all historical proof deliveries. Current live worker uses authenticated tools; this local policy engine does not perform network submissions or merges.


## Objective and ecosystem coverage regressions (Dec 30, 2026)
- [Coverage implementation and worker contract](research/workflow/coverage/README.md)
- [Machine-readable topic priorities and candidate destinations](research/workflow/coverage/routing.json)
- [Historical index baseline](research/workflow/coverage/baseline-2026-12-30.json)
- [Executable offline regression audit](research/workflow/coverage/audit.py)
- [Regression tests](research/workflow/coverage/test_audit.py)

This is a read-only gate for the existing hourly worker and independent reconciliation, not a second submission service. The 38 selected core repositories have confirmed metadata; venue candidates and indexed links are not confirmed live research deliverables. Private slots and confidential holdouts remain protected.


## LemmaPilot Outreach Quest
- [Game rules and points](game/README.md)
- [Runtime and event contract](game/RUNTIME.md)
- [Deterministic scoring and eligible frontier planner](game/engine.py)
- [Regression tests](game/test_engine.py)

Reward meaningful papers and PRs, compliant venue adaptation, new verified external receipts and publication/acceptance/merge. Existing historical receipts are zero-point baselines; the initial game has zero earned points. The engine is offline, with actual submissions handled by the existing authorized worker. No new sender, fees, or fake paper/PR volume.


## Mandatory hourly evidence metrics
- [Metric definitions, evidence gates and execution contract](research/workflow/metrics/README.md)
- [Deterministic accountant](research/workflow/metrics/metrics.py) and [offline tests](research/workflow/metrics/test_metrics.py)

The existing hourly dispatcher reports cumulative and per-run PR creation, exact Lean declaration/source pairs and scoped hypotheses, published-version receipts, unknown attribution and coverage. Private historical evidence remains private; no standalone worker is introduced.
