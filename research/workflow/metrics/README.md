# Mandatory hourly evidence accounting

This offline accountant is invoked by the **existing sole hourly PR Watch worker**. It neither creates PRs nor publishes, verifies Lean, pays for compute, or starts a second worker. Keep private inputs and outputs in the authorized private ledger. This public directory contains code and synthetic tests only.

## Required run contract

1. Enumerate every author-scoped PR search shard, splitting date ranges until fewer than 1,000 results per shard. Retrieve all pages, reject incomplete searches and record totals and coverage. Preserve historical keys on partial reads. Record current head/check/review evidence separately: metadata is not proof of review.
2. Use one identity per repository/PR number, case-insensitive; distinguish merged, closed-unmerged, open non-draft and draft. Scheduled creation requires an immutable per-run creation receipt; connector/app identity, a scheduled observation, or an edited PR is not creation proof. Keep manual and unknown separate. Never turn unknown into zero or infer schedule from timestamps.
3. Use one exact theorem/lemma declaration plus git source blob pair. Verify source readback at the actual checked commit, successful kernel job, named declaration, and reported or workflow-enforced permitted axiom set. A replay, copied source, numerical test, incomplete Lean proof, sorryAx, custom axiom, definition or CI badge is not additional proof. Deduplicate mirror copies and record the number of distinct names separately. For full hypotheses require exact statement alignment and hypothesis ID, not a scalar/conditional support theorem. Generation origin requires its own receipt, distinct from a later scheduled replay.
4. Use venue and immutable record/version identities, successful live owner/version readback, canonical paper ID and receipt; drafts, DOI mentions and submitted-not-published records are not publications. Report distinct papers separately. Keep historical backlog and receipt uncertainty visible.
5. Reconcile against the last durable private metrics snapshot; preserve historical evidence. Re-run tests, emit JSON and Markdown, retain inputs/receipts/checkpoint and report per-run scheduled creation/generation, cumulative qualified totals, unknowns, newly observed evidence, state changes, and coverage. Use actual scheduler run ID in the input. On any missing evidence or unavailable tool report BLOCKED/partial with previous known totals, explicit unknown this-run quantities and next safe cursor. Never report unobserved counts as zero; zero this-run means actual verified no creation after a complete receipt readback. Do not call an incomplete historical corpus complete.
6. Include the metrics section in **every hourly report** including blocked/failed/quiet runs to the extent the worker can run. Persist private evidence and email owner verified results under existing dedup and failure rules. If dispatch never starts, the independent monitor reports missing heartbeat and last verified checkpoint. Retain backup history; no paid API or hosted private runner.

## Input / invocation

JSON input has run_id, observed_at, coverage, prs, proofs, publications. Each row is evidence normalized by the authorized worker; arrays may be inline, one JSON file path, or ordered JSON array shard file paths (relative to input). PR rows have repo, number, status, visibility, origin and origin receipt/run if known. Proof rows have declaration, kind=theorem, source_blob, source_readback, checked_commit, kernel_conclusion, job, audit_receipt, axiom_evidence (reported_allowlist or enforced_allowlist), axioms (observed values or permitted upper bound), scope, origin; full hypothesis rows also require hypothesis_id, statement_match, statement_receipt. Publication rows have venue, record_id (version-specific), state, owner_verified, version_verified, paper_id, receipt, origin. Use the actual checker and statement receipt; the engine validates admission shape, not cryptographic authenticity of a claimed receipt. The worker must independently retrieve/validate live provenance. When an enforced allowlist is used, it is an upper bound, not a claim every listed axiom was used. Coverage includes pr_shards (total/retrieved/complete), search scope and pending proof/publication/attribution cursors.

```sh
python3 -m unittest discover -s research/workflow/metrics -p 'test_*.py'
python3 research/workflow/metrics/metrics.py /private/run/INPUT.json \
  --previous /private/prior/METRICS.json \
  --json /private/run/METRICS.json --markdown /private/run/REPORT.md
```

First run omits --previous. The identities and statuses in JSON enable deterministic comparison. A newly discovered historical receipt is not a newly created PR or proof. Global proofs/publications remain lower bounds until a separately established exhaustive corpus exists. Never expose private data through public artifacts.
