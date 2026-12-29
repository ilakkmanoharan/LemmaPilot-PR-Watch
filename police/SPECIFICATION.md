# LemmaPilot-PR-Watch-Police-Automation — technical specification

Version 1.0 · 2026-12-29 · Owner: Ilakkuvaselvi Manoharan (@ilakkmanoharan)  
Status: **implementation plan**, not a deployed standalone service or a claim of full inventory verification.

## 1. Purpose and non-negotiable outcomes

No author-owned paper, proof, reduction, hypothesis, PR, registration proposal, or venue submission may disappear between generation, verification, publication, submission, review, acceptance, merge and attribution. A local file, fork PR, passing Lean job, upload attempt, archived manuscript and official receipt are different events. A merge and a contribution acknowledgment are also different events. Report them independently.

The system must continuously find missing records and delivery receipts, repair eligible failures, preserve proof priority evidence, submit genuinely eligible work as soon as possible, and follow legitimate review processes until disposition. It must be persistent about **work and owner alerts**, not harassing reviewers. Never fabricate timestamps, claim a theorem is proven beyond the verified scope, claim copying based on chronology, bypass permissions, or guarantee an upstream merge. A third party may legitimately reject, supersede, or decline a contribution; keep the unresolved attribution question visible to the owner.

Scope: every account-authored PR (including historical, closed, merged, draft, forks, external and nonresearch PRs); every research artifact and paper version, including unsubmitted private drafts and eligible public-safe formal proofs; all connected venues; owner-approved target registrations; related third-party PRs for exact target occupancy and attribution only. Nonresearch PRs are inventoried, not automatically modified. Private research remains private unless independently authorized for publication.

## 2. Baseline and integration

Use the existing [public register](../PUBLIC_PR_REGISTER.tsv), [priority cases](../PRIORITY_CASES.md), [venue register](../VENUES.md), [venue link index](../VENUE_LINKS.tsv), and existing authorized private register in LemmaPilot; do not discard history.

The initial 28 Dec inventory identified 1,251 unique authored PRs across 56 repositories: 760 public (465 open non-draft, 177 open drafts, 70 merged, 48 closed-unmerged), 491 private; 244 distinct indexed venue identifiers (not verified publications). All 381 historical catalogue PR rows matched a discovered PR. These counts are a baseline, not proof of exhaustive coverage or exact-head checking. Unknown/inaccessible repositories, drafts, unindexed sources and venue accounts are gaps, never zero.

As of the 29 Dec automation inventory, hourly LemmaPilot PR Watch, daily Verified Proof Delivery Reconciliation, weekly Research Publication Pipeline and hourly PR Watch Backup are enabled. Extend their responsibilities without creating a competing official-submission writer. The existing hourly PR Watch is the only proof submission/repair worker. Daily reconciliation is read-only with independent alerting, weekly publication handles distinct manuscript/venue keys, and the dedicated backup is the only version-reservation writer. The primary workflow reads this spec and AGENTS.md at its pinned current revision.

## 3. Workflow and separation of responsibilities

```mermaid
flowchart TD
  A["Discover authored PRs, papers, proofs and venue records"] --> B["Reconcile stable ID, owner, target, version and coverage"]
  B --> C["Capture source hash, exact head, scope, toolchain and evidence"]
  C --> D{"Exact verification current?"}
  D -->|No| E["Classify CI / math / dependency / authorization failure"]
  E --> F["Repair or record blocker; alert owner; retry only when eligible"]
  F --> C
  D -->|Yes| G{"Authorized public-safe work?"}
  G -->|No| H["Private ledger; request release if needed; keep monitoring"]
  G -->|Yes| I["Archive source and sanitized evidence; verify public access"]
  I --> J{"Registered, distinct, permitted target or venue?"}
  J -->|No| K["Track registration, dependency, occupied target or policy blocker"]
  K --> L["Check new eligibility or attribution route; alert owner"]
  L --> J
  J -->|Yes| M["Claim idempotency key; use official submission process"]
  M --> N{"Official receipt read back?"}
  N -->|No| O["Reconcile uncertain delivery; P0 alert; no blind resend"]
  O --> N
  N -->|Yes| P{"Review-ready on exact head?"}
  P -->|No| Q["Fix draft, CI, conflicts, metadata or valid review requests"]
  Q --> P
  P -->|Yes| R["Monitor official checker, reviews and decisions"]
  R --> S{"Accepted / approved / changes requested?"}
  S -->|Changes| Q
  S -->|Pending| T["Respect review window; owner updates; bounded follow-up"]
  T --> R
  S -->|Accepted| U{"Owner-controlled and all merge gates met?"}
  U -->|Yes| V["Merge permitted owner PR; read back merge receipt"]
  U -->|No| W["Track upstream decision; never bypass maintainers"]
  W --> X{"Confirmed merge / published record / explained disposition?"}
  V --> X
  X -->|Pending| T
  X -->|Confirmed| Y["Reconcile authorship, citation and credit evidence separately"]
  Y --> Z{"Attribution resolution documented?"}
  Z -->|No| AA["Owner alert; evidence-based credit request; track discrepancy"]
  AA --> Y
  Z -->|Yes| AB["Record outcome and independent audit; preserve archive"]
  AB --> A
  H --> A
```

Text fallback: discover → reconcile → verify → public-safe archive → eligibility → official receipt → review-ready → repair/review → verified disposition → attribution reconciliation → independent audit; each blocker has an owner, evidence, next action and deadline. The public archive and official submission lanes are independent: parent registration must not unnecessarily delay permitted publication of an already checked artifact. A terminal result on one artifact never stops the global discovery loop.

## 4. Data model and state machines

Use a durable relational/event ledger (initially JSONL + existing TSV projections; migrate to SQLite/Postgres for concurrency). Append immutable events; generate current snapshots from events. Use UTC for machine records and America/Chicago for owner reports. Store private data in the private source of record; publish only allowlisted redacted projections.

Required entities / identities:

- ResearchArtifact: stable owner-controlled artifact ID, kind (paper/lemma/reduction/hypothesis/proof/registration/software), family, author and AI disclosure, canonical title, parent/dependency IDs, exact formal declaration, source revision and content SHA-256, authorization, scope (conditional/unconditional/finite/empirical/etc.), paper version/license, provenance and archive receipts.
- PullRequest: canonical repo + number, repo ID/visibility, actor, head/base SHAs, created/updated/closed/merged UTC, draft, review decision, required statuses and mergeability, target IDs, official vs fork vs archive classification, PR URL, linked exact artifacts, canonical successor if superseded.
- Target: venue + exact registered target ID + statement hash + current checker pin/rule revision, lease eligibility/expiry where applicable (no secret lease tokens in public records), current occupancy, overlap and parent registration.
- Verification: artifact/head/source blob, toolchain/mathlib/official checker pin, commands, run/job IDs, start/end UTC, verdict, axioms allowlist, lint/forbidden-placeholder result, trusted evidence links, proof scope, verification provenance (original vs replay). Store raw/private logs only in authorized private storage.
- Delivery: artifact version + target + role (archive / official PR / paper deposit / registration), attempted-at UTC, receipt identifier/URL, actual remote state/readback time, delivery outcome, DOI/version, author/policy checks, idempotency key, supersedes.
- Review: PR or venue record + review/thread/comment stable ID, reviewer, observed/answered timestamps, classification, substantive request, response receipt, exact head change and revalidation, blocker status.
- Attribution: asserted contribution type (original concept, statement, reduction, exact proof, independent parallel work), public evidence URLs and timestamps, compared statement/code hashes, known existing acknowledgment, correspondence, outcome, dispute/uncertainty; never equate chronological precedence with dependence.
- Incident: stable severity/dedupe key, situation, affected artifact/PR, evidence, cause confidence, corrective action and responsible role, deadline, escalation/owner email receipt, resolution or explicit policy disposition.
- Run/Coverage: run ID, input watermark, discovered/checked counts, query shards/pages/caps, inaccessible sources and reasons, last successful traversal, heartbeat, missed-run detection, budget, outstanding P0/P1, backup receipt/source SHA.
- Notification: recipient alias (secret/private configuration), channel, incident fingerprint, evidence version, created/sent time, actual message or draft ID, result, next allowed follow-up. Public records contain no personal email address or private URLs.

Use independent dimensions; do not collapse status into “done”. Machine states:

```text
verification = UNKNOWN | STALE | RUNNING | PASSED_EXACT | FAILED_MATH |
               FAILED_INFRA | FAILED_POLICY | BLOCKED_AUTH
publicity    = PRIVATE | RELEASE_AUTH_REQUIRED | PUBLIC_ARCHIVE_PENDING |
               PUBLIC_VERIFIED | PUBLIC_ACCESS_FAILED
submission   = NOT_EVALUATED | INELIGIBLE | ELIGIBLE_UNSENT | ATTEMPT_UNCERTAIN |
               BLOCKED | OFFICIAL_RECEIPT_CONFIRMED | SUPERSEDED
review       = DRAFT | CHECKS_PENDING | CHANGES_REQUESTED | READY |
               REVIEW_PENDING | CHECKER_ACCEPTED | APPROVED | REJECTED
disposition  = OPEN | MERGED | CLOSED_UNMERGED | SUPERSEDED |
               REGISTERED | DEPOSITED | PUBLISHED | PEER_ACCEPTED | WITHDRAWN
credit       = NOT_ASSESSED | EVIDENCE_PENDING | ACKNOWLEDGED_PARTIAL |
               REQUEST_PREPARED | REQUEST_SENT | UNDER_REVIEW |
               ACKNOWLEDGED | DISPUTED | DECLINED | NOT_APPLICABLE
coverage     = COMPLETE_FOR_OBSERVED_SCOPE | PARTIAL | INACCESSIBLE | STALE
```

Unknown/failed metadata must be preserved, not coerced to a resolved state. New head invalidates exact-head validity. “Checker accepted” does not imply approval or merge. Only authoritative merge/publish/registration receipt changes disposition. Credit status must be based on documented actual acknowledgments, never automatic inference from merge alone.

## 5. Worker behavior and gates

### 5.1 Inventory/discovery
- Sweep authenticated author identity and all connected account repositories including forks, public/private, all PR states. Shard by time/repository to avoid caps, paginate authoritative results, compare historical ledger and confirmations; reconcile renamed/moved repositories by ID.
- Enumerate owner research sources/branches, historical papers and declared lemmas, compare PR/paper index and publication queue, public archive, venue dashboards and reviewer inbox. Identify orphan proofs, papers without version/receipt, PR without artifact mapping, inaccessible records, and stale observations. Historical records from logs and catalogue must be matched rather than overwritten.
- First sweep prioritizes P0 (verified but unsent) and P1 blockers; use checkpoints and a round-robin schedule so none starve. Every run advances at least one eligible actionable case when available; report work deferred by limits.

### 5.2 Exact verification and public evidence
- Pin current head and dependency/checker version; obtain checked declaration and statement hash, source checksum, original proof/log verdict, complete axiom/lint/placeholder audit. Distinguish source matching from proof equivalence, and official checker from private checker. Scope explicitly: finite search, conditional reductions, registration statements, unproven hypotheses and numerical experiments are not full target solutions.
- If code repair or rebase changes head/statement/checker pin, invalidate old certification and rerun applicable checks. Never weaken theorem or hide forbidden axioms to get green; no `sorryAx` in a proof route. If policy permits a statement-only stub, label it as registration and not a proof.
- For release-authorized public-safe sources, publish immutable source snapshot + sanitized original evidence immediately; anonymous/public visibility check and immutable commit link; record actual publication time separately from verification time. No blanket publication of private repositories, credentials, private comments, sealed holdouts, or unpublished sensitive data.
- Preserve original timestamp, source Git blob/commit, SHA-256, trusted CI run/job, toolchain and verdict; replays add new events rather than overwrite original. If original logs unavailable, mark evidence as archived/reported/unverified and seek independently replayable proof. Never backdate a public record.

### 5.3 Delivery and concurrency
- Before mutation, resolve exact registered target, official route/current contribution policy, parent registration, lease/availability, pending rejections or desk blockers, target occupancy, distinctness and owner approval. Check the same target globally (including concurrent tasks and existing receipt). Use a single writer + durable lock/lease + idempotency key = venue/target/statement hash/source version/delivery role; release lock only after reconciliation.
- For eligible exact verified proof: publish authorized evidence and submit via official mechanism in SAME worker run, before unrelated new research. After submit, read official PR/receipt and exact target/head/author. Track accepted-but-unmerged. An uncertain HTTP timeout is an attempted/uncertain state, not success; query remote receipts before any retries.
- If parent registration is pending, archive permitted proof while queuing dependency watch; on registration refresh eligible children immediately. If occupied, do not duplicate accepted/pending targets; document prior evidence and request appropriate acknowledgment, consider genuinely distinct follow-on result only.
- Honor current venue rules, human-only submission/attestation/endorsement/exclusivity, branch permissions, rate limits, licensing, and explicit zero unapproved spending. Never circumvent a denied permission, checker, blocked desk, or budget. Rate limit: respect Retry-After and existing at-most-one retry/day for persistent HTTP 429.
- Distinguish owner PR/research archive from official target PR. Papers use actual submission/record ID, versions, DOI, public status, peer acceptance and indexing. Public link discovery is not verified publication; no duplicate DOI or unnecessary new manuscript submission.

### 5.4 Merge police and review
- For every open PR, read exact head + CI jobs + review threads + mergeability + target rules, distinguish draft, CI pending/cancelled, math error, forbidden axiom, lint failure, incompatible import/toolchain, merge conflict, rate limits, insufficient auth, upstream dependency and reviewer-requested change.
- Fix genuine actionable issues on owner branch with small reviewable commits and current proof checks. If draft meets all policy/technical gates and author authorized, move ready for review, confirm state. Replies once per unanswered substantive thread with precise evidence and limits; no responses to automated no-reply alerts or already answered comments.
- Owner-controlled merge only if exact current head verified, appropriate scope, non-draft, required approvals/statuses satisfied and branch protection allows. Verify remote merge SHA/readback, preserve evidence and backup. External PRs: maintainers decide; never merge theirs, impersonate reviewer, bypass checks or fabricate approval.
- Closed-unmerged: distinguish valid rejection, intentional withdrawal, duplicate, superseded, stale, obsolete target and fixable technical closure; map successor PR, never blindly reopen. Reopen only allowed, eligible and repaired, where authorized; if superseded, retain history and show merged successor.
- Track venue submission/reviewer requests comparably; continually inspect open items and record a fair next action, not a promise of acceptance.

### 5.5 Attribution police
- Compare exact theorem statement/target lineage, assumptions, proof evidence, authorship and original verification timestamps with official creation/accept/merge time. Inspect actual PR bodies and acknowledgments. Compare distinct proof argument before asserting equivalence. Record public visibility dates separately.
- Distinguish the author's parent reduction credit, contribution of proposed statement, independently verified same statement, and genuinely distinct later proof. Earlier private timestamp may establish independent development but alone does not establish public priority, copying, dependence or entitlement to someone else's proof credit.
- When exact evidence supports it, prepare a concise request for a citation, acknowledgment, attribution note or provenance discussion, consistent with venue policy. Do not demand removal or reversal of an independent contribution. Maintain a persistent owner-visible unresolved-credit list; store attribution resolution links.

## 6. Severity, timers, notification and respectful escalation

P0: verified eligible proof has no real official receipt; newly available exact child target; unauthorized exposure, lost evidence, failed backup, uncertain submission, acute permission/desk blocker or critical missing priority evidence. In the same run: reconcile and legally act if possible; otherwise create incident, alert owner by email, name exact blocker/owner/next action and earliest safe recheck.
P1: CI/checker rejected, draft despite readiness, review changes, accepted but unmerged, target occupied, pending credit discrepancy, private-only/public delivery failure, overdue venue action.
P2: routine stale metadata, coverage backlog and normal review wait. P3: resolved reporting, historical accounting.

SLOs (operational targets, not guarantees):
- Hourly sweep and newly detected P0 triage, valid eligible send same run. If a service is unavailable, write durable retry task + owner notification within next successful run, not silent success. Event-driven wakeup may supplement polling after connector schema/permissions confirmed.
- Review requests and actionable math/CI failure: acknowledge/triage within one hourly detection run, repair based on complexity and report next checkpoint.
- Owner email: immediate first occurrence of P0 and material P1 changes; once-daily consolidated unresolved queue including age/next check and missed-run/coverage/backups; no duplicate unchanged actionable emails within 24 hours unless severity or evidence materially changes. Owner configured email is private, delivered through an authorized connector. Confirm sent/delivery receipt; if connector fails, mark notification failed and report in task/chat.
- Upstream contact: one substantive message per new review or new evidence in original thread, using project contribution policy. If no response, respect project stated SLA; otherwise wait at least 7 calendar days for a single useful polite status follow-up. After one unanswered follow-up, pause external outreach; continue internal status checks and owner reporting. Respect request to stop, lock, opt-out or closure policy immediately. Do not mass-tag, repeat mentions, flood inboxes, target personal accounts, or publicly shame.
- X: generate a short evidence-linked draft for owner review only when materially useful; confirm public maintainer handle if inclusion is appropriate and respectful. No automatic posting or campaign to pressure an individual. No unsupported allegations, private evidence links, personal information or repeated posts.
- Explicit attribution refusal or closed rejection: preserve the record, explain policy, note any appeal path, request owner's decision on further legitimate action, continue internal tracking. Stop external followups when no compliant next step; never mark the contribution as merged or acknowledged if it is not.

## 7. Architecture, implementation stages and delivery acceptance

Stage 0 — current planning (this document, [incident register](INCIDENT_REVIEW.md), [communication playbook](MAINTAINER_PLAYBOOK.md), navigation and AGENTS rule). No new standalone runtime deployed.

Stage 1 — durable inventory: adapters for GitHub, source catalogue, Gmail reviewer inbox and per-venue receipts; public/private projections, append-only events, dedupe and checkpoint; replay baseline and identify orphan papers, records, proof blobs. Add tests for sharding, partial failures, privacy, link verification and state transitions.

Stage 2 — delivery control: exact-head verification adapter and policy-aware official target registry; same-run outbox, idempotency/locking and receipt readback; explicit blockers; first run in report-only dry mode, then authorize existing worker's gated mutation mode. Never parallelize actual official sends for identical target. Distinct archive and venue receipts. No new paid CI/API assumption; respect included compute and budget. Use existing connector, no plaintext keys or PATs in Git.

Stage 3 — review/merge/credit: exact current reviews, checker/CI diagnosis, same-PR repair, draft readiness, conditional owner merges, successor mapping, attribution evidence comparison and owner email, draft X messages and per-case communication receipts; enable live actions in existing official worker only as authorized.

Stage 4 — backup, reconciliation and observability: pin public source commit, versioned private backup via existing sole worker, independently read back hashes and snapshot index, alert failed backup. Daily audit independently recalculates unresolved eligible-but-unsent proofs, stale heads, missing receipt, failed owner notification and unresolved credit. Weekly publication handles distinct venue keys. Heartbeat and dashboard metrics expose gaps; add runbook for outage recovery.

Proposed repository components: `police/discovery`, `police/ledger`, `police/verification`, `police/delivery`, `police/review`, `police/attribution`, `police/notifications`, `police/reconciliation`, private configuration and test fixtures. Existing hourly schedule is integration entrypoint; do not create GitHub Actions workflow or new independent writer until deployment decision is recorded. For a standalone service, use typed adapters, transactional outbox/lease, versioned schema migrations, allowlisted network targets and least-privilege secrets. Public repo has no private ledger/data or owner email secret.

Required acceptance tests:
- T01 1,251 baseline PRs reconcile without duplicate; inaccessible/capped shards create gaps; historical paper version not silently lost.
- T02 verified proof without upstream receipt enters P0 and is submitted same run if eligible; readback absent creates uncertain attempt; not a successful submission.
- T03 parent registration delayed: archive allowed first and trigger child when available; competitor occupies target: no duplicates; attribution route.
- T04 stale head, changed checker pin, forbidden axiom, incomplete coverage: no ready/merge/submit promotion. Differentiate `sorryAx` inherited dependency vs submitted proof placeholder using actual logs.
- T05 private-only evidence without release authorization: no public leak; original times never overwritten, replay separate.
- T06 draft -> ready gated on checks, reviewer request -> repaired exact head; cancelled CI vs proof failure; closure superseded by successor retains both.
- T07 external accepted-unmerged stays open; no unauthorized merge; owner merge requires all protections and authoritative receipt.
- T08 timeout, duplicate worker, HTTP 403/429/500, cost/permission blocker: no blind repeat/bypass, preserve durable work + actionable owner alert.
- T09 published DOI and submitted draft/peer review/indexing never conflated; duplicate versions prevented.
- T10 attribution comparisons preserve partial existing acknowledgments; no conclusion of plagiarism from date alone; unanswered external message rate-limited; X output draft-only.
- T11 backup appends numbered complete verified snapshots; fixture failure preserves originals/index; no false synchronized status.
- T12 owner email receipt or failure recorded, notification dedupe and daily unresolved report; missed heartbeat creates incident.
- T13 resolved target does not stop global sweep; unresolved attribution remains on owner's queue even if target legitimately occupied; terminal ineligible case recorded with reason and next review if policy changes.

Production readiness requires tests, dry-run against baseline, verification of authorized connectors/scheduler and actual receipt for an appropriate harmless end-to-end action with separate owner approval where required. Track each phase in PR Watch and verify its own commit/PR and backup.

## 8. Reporting and measurable success

Every incident report: situation → exact evidence → task → observed actions/results → likely or confirmed cause → corrective action → why correct → responsible role → next checkpoint → owner notification receipt → final disposition/credit evidence.

Publish public-safe aggregate counts of all PR states, draft age, verified-unsent, official missing-receipt, stale CI, accepted-unmerged, reviewer requests unanswered, blocked/ineligible, closure/successor, unresolved credit, papers per version/venue receipt, coverage gaps, oldest unresolved P0, median time from exact verified to official receipt (eligible only), time since last successful scan, backup freshness and alert failures. Denominators/observed scope and uncertainty required.

Targets: zero unnoticed eligible verified-unsent proofs; zero false official receipts; zero duplicate submissions; zero lost source evidence; zero unauthorized public release; 100% recorded disposition and next action for observed unresolved items. No target for forcing a third-party merge or credit; correct metric is verifiable fair process and transparent unresolved status.

## Implementation milestone — 29 Dec 2026

The connector-backed [runtime](RUNTIME.md), executable [policy kernel](engine.py), [25 passing tests](tests/test_engine.py), initial [queue](runtime/queue-2026-12-29.tsv), and [event history](runtime/events-2026-12-29.jsonl) now exist. This supersedes the original plan-only milestone for the implemented policy and ledger primitives. Authorized scheduled connector worker remains the live action transport, not a separate standalone service; full historical individual evidence audit and production submission receipt testing remain ongoing. See [operational status](STATUS-2026-12-29.md) and live scheduler receipts rather than assuming complete deployment or eligibility.
