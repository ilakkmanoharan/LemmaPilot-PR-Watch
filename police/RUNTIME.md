# Police runtime — connector-backed deployment

2026-12-29 · Scope: all owner-authored papers, PRs, proofs, registered targets, and research venues.

## Current deployment components

- `engine.py`: tested fail-closed priority, verification/receipt, release authorization, review and owner-merge policy engine; append-only hash-chained SQLite event store, idempotent outbox reservations and notification deduplication. It contains no credentials and performs **no network mutations**. All live actions are given to the existing authenticated scheduled worker.
- `tests/test_engine.py`: 25 passing deterministic unit tests; they are software policy tests, not Lean proofs or live submission tests.
- `runtime/observations-2026-12-29.json`: 24 current public observations including priority lineage cases and scoped UPSAM CI. Third-party observations are labeled and not counted as authored PRs.
- `runtime/events-2026-12-29.jsonl`: 15 public discovery/status transitions with old/new row preserved.
- `runtime/queue-2026-12-29.tsv`: reproducible prioritized pending-actions projection; `runtime/summary-2026-12-29.json`: aggregate dashboard and coverage. Public baseline: 768 authored PRs + 244 indexed venue records; private register total: 1,271 PRs including the 503 private records. 997 public inventory records lack new individual observation in this run. 24 observations include 15 of those public inventory records plus 9 relevant proof or non-owner records. Counts and statuses cover observed input, not every historical source or venue.
- The hourly authenticated LemmaPilot PR Watch is the live transport/orchestrator, with the independent daily reconciler, weekly publication adapter and hourly private backup reconciliation. No extra official sender, no paid Actions dispatcher. The existing worker retains prior repository and venue instructions; activate with the deployment addendum in the scheduled prompt. Actual activation and runtime receipts must be checked in the task service. This package is not a standalone production server.

## Reproduce the public queue

```sh
python3 -m unittest discover -s police/tests -v
python3 police/engine.py --prs PUBLIC_PR_REGISTER.tsv --venues VENUE_LINKS.tsv \
  --observations police/runtime/observations-2026-12-29.json \
  --output /tmp/lemmapilot-public-queue.json --public-only
```

Private inputs must stay on the private authorized worker/ledger. Never run public export with mixed records. Never interpret a venue link as a receipt. Do not copy private payloads into public cases. The SQLite adapter's reservation is local transactional state only; for cross-run connector operations use canonical private Git-backed append-only intent/receipt events and a compare-and-swap head (single authorized writer), not a transient local database or guessed success. Do not send if a previous intent has uncertain delivery; reconcile official readback first.

## Hourly live execution protocol (required, bounded)

1. Pin public/private register heads and load all prior unresolved cases, target intent/receipt and notification receipts. Check last successful heartbeat and backup. Use authorized connectors, read current policies, note inaccessible sources, query caps, and failed reads.
2. Discover changes in author PRs and all accessible repos (time shards under caps; include all states); inspect newly added paper/lemma IDs, private source candidate queue, venue receipts and reviewer inbox. Reconcile with canonical research IDs and matching paper versions. No assumption that no data means empty.
3. Prioritize newly eligible verified unsent items; for each exact proof use official verifier at current pin, statement/source hashes, allowed axioms, novelty/eligibility, target registration, lease and occupancy. Publish authorized public-safe evidence if missing. Persist an intent event keyed by venue + target + statement hash + source hash and role with SHA-checked private write **before** submitting; if unable to persist or to check current receipt, fail closed, alert owner. Use authorized upstream tool and verify actual PR/record receipt in same run; append outcome event. Missing receipt or ambiguous timeout remains uncertain, not sent. Never submit routine known lemmas as novel proofs. The already-occupied H2s are no-send.
4. Reconcile every inspected open PR head/required checks/approvals/comment and exact scope; fix legitimate errors, rerun the changed head, use ready-for-review only with sufficient evidence and permissions. External merge decisions are maintainer-controlled. Record credit independently of disposition; read back all actual actions.
5. Persist each incident/event plus checkpoint; use distinct run IDs/paths and preserve older entries; update public allowlisted register and append private history with SHA preconditions. When working with a local checkout, run policy kernel and tests from pinned code; if unavailable, enforce the same explicit gates using authorized connector operations and log this limitation. No parallel official sender. Routine high-priority owner alerts go through authorized Gmail, with receipt and dedupe; daily unresolved summary with email receipt even when external follow-up pauses. Credit follow-ups bounded to a single meaningful thread and evidence-driven.
6. Update current coverage, oldest P0 and missed-run indicators; preserve historical source commits; reconcile through the existing append-only backup worker, verifying manifest and blob hashes. No false completion when backup lags; alert owner and retry only authorized operations.
7. Do not delay independent eligible work for BSD or one topic; never bypass the venue's actual rules/permissions. If an upstream platform explicitly prevents new work until rejection disposition, report it and work on other eligible venues.

## Deployment and test limitations

The deterministic engine and all 25 tests have been executed locally against fixtures; real baseline dry-run completed on the 768 authored public records + 244 venue links. New discovery checked the 20 newly missing PRs individually for exact head/state and re-read two actual CI logs; the 997 older public inventory items and private historical records remain scheduled coverage backlog, not certified. Official proof submission has no qualifying new target demonstrated in this bounded audit; two H2 targets already occupied; BSD official pin still unchanged; two UPSAM checks are scoped supporting results not confirmed external targets. No automatic new submission was forced for these cases. No current end-to-end eligible proof submission can be claimed until a real receipt is observed.

## Current actionable cases

- LP-POLICE-001/002: [consolidated attribution request, posted and verified](https://github.com/lefttosolve2/open-math-agents/pull/336178#issuecomment-8178107018). Follow reply; no repeated cross-post or duplicate H2.
- LP-POLICE-003: [pin-repair follow-up, posted and verified](https://github.com/lefttosolve2/open-math-agents/pull/289820#issuecomment-8178116583). Current catalogue pin still 9097e2f90e66d2f6244209cb1c07f7120d17ec53, #274551 open/draft/rejected. P0 alert; await authorized route/pin adoption, recheck before reopening/official submission.
- Collatz #291923: registration outcome and explicit existing credit; no extra redundant request. Exact all-depth proof open. #305626 / #337172 pending exact reviewer/check reconciliation.
- UPSAM C7 and C4.1 [#2](https://github.com/ilakkmanoharan/UniversalProbabilisticStateAssignmentModel/pull/2), [#3](https://github.com/ilakkmanoharan/UniversalProbabilisticStateAssignmentModel/pull/3): actual Lean/axiom jobs succeeded for six scoped declarations each; establish exact unique eligible official route and novelty before sending, preserve prior public evidence. No full speculative physics claim.

No X post is represented as sent. A public reputation-sensitive post is a separate reviewed draft, not a substitute for an official receipt or maintainer disposition.
