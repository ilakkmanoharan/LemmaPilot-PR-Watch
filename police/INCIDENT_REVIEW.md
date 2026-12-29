# Historical incidents and credit-protection corrective actions

Version 1.0 · 29 December 2026 (America/Chicago) · Ilakkuvaselvi Manoharan

Evidence basis: [priority-case register](../PRIORITY_CASES.md), its linked public immutable source snapshots and archived historical verification records; current official GitHub PR metadata and descriptions were re-read on Dec 29 for cases below. Original private CI logs were not freshly replayed in this documentation pass; timestamps are the archived historical record, not a new independent verification of raw logs. Causal explanations distinguish confirmed delivery failure from plausible process defects requiring incident-log review. The fact someone submitted later is not evidence of copying.

## LP-POLICE-001 — two verified Yang–Mills H2 proofs missed official submission

**Situation:** The author's parent reductions were officially merged, but exact separately checked child H2 proofs were not independently filed before related official submissions from other contributors occupied the targets.

Evidence and chronology (CST UTC−6):

- Dec 20 10:50 PM — spectral-band reduction source historical Lean pass, run 50730338853 / job 156542520854. Dec 20 10:53 PM — expanded 11-declaration audit, run 50730632328 / job 156543454249.
- Dec 21 4:33 PM — raw Laplace band-exclusion check, run 50913186878 / job 157162857008. Dec 21 6:12 PM — official author reduction [#333550](https://github.com/lefttosolve2/open-math-agents/pull/333550) submitted; Dec 25 12:49 PM — merged.
- Dec 22 12:14 PM — exact single-field spectral-band H2, run 51131781523 / job 157904112472, original source commit f27bb3c980a9e7f1b1eba582f62888ebbdb9449d; blob e8298596b1931928f950d426c2d790ce0d2a6486. [Exact public source](https://github.com/ilakkmanoharan/ilak-conjectures/blob/1e000b2475a2f6ca4b88a53d4664d48a29abc5fb/research/yang-mills-wilson-2026-12-24/h2-certificates/wpc-yang-mills-existence-and-mass-gap.R1.H2.R1.H2.R1.H1.R1.H2.lean). Dec 25 1:03 PM — post-merge replay (run 51832672168).
- Dec 22 12:20 PM — author reduction [#336178](https://github.com/lefttosolve2/open-math-agents/pull/336178) submitted; Dec 25 2:20 PM — merged.
- Dec 22 12:22 PM — Fourier averaging check, run 51133765468 / job 157911075395. Dec 22 12:30 PM — exact orthogonal-sector H2 check, run 51134931612 / job 157917237729; commit 25d52f558f0e5702d3371a1990bcaa21437c3fc1; blob 4d34bc2664c9a14c23d6dfcddce34d35dbacf2ec. [Exact public source](https://github.com/ilakkmanoharan/ilak-conjectures/blob/df58689f98836cb0b11cd66a744a868f5f9ff923/research/yang-mills-wilson-2026-12-24/h2-certificates/wpc-yang-mills-existence-and-mass-gap.R1.H2.R1.H2.R1.H2.R1.H2.lean). Dec 25 2:41 PM — post-merge replay (run 51844434783).
- Dec 25 1:02 PM — MonMothma1ABY [#368505](https://github.com/lefttosolve2/open-math-agents/pull/368505) submitted; 2:38 PM — merged. The PR expressly credits @ilakkmanoharan's #333550 and other contributors. It reports a claim-desk HTTP 503 for its own submission; that is not evidence of the author's own blocker.
- Dec 25 3:11 PM — EugeneDraitsev [#369410](https://github.com/lefttosolve2/open-math-agents/pull/369410) submitted; 4:48 PM — merged. Description explicitly references H2 of #336178 and cites other related work. Both competing submissions are confirmed merged. The H1 physical hypotheses remain open.

[Original verification evidence for both exact H2 targets](https://github.com/ilakkmanoharan/ilak-conjectures/blob/2bcb14250944900533c4bb26a743dc2b83a15ca3/research/yang-mills-wilson-2026-12-24/h2-certificates/README.md) reports only propext, Classical.choice and Quot.sound; see [historical verification audit](https://github.com/ilakkmanoharan/LemmaPilot-evidence/blob/bed2007c131e9c02231a2d062c7ebfa1a18a9466/research/ym-priority-audit-2026-12-28/README.md).

**Task:** Preserve the author's contribution and deliver exact separate official H2 PRs when eligible. Honor parent registration, available target, checker and desk rules.

**Action and outcome:** Parent PRs merged; earlier exact private verification exists; scoped evidence now publicly archived. No separate author official filing before the related H2 submissions. The first replay was after #368505 was created; the second replay preceded #369410 creation by about 30 minutes. The pre-parent historical checks precede both official submissions by roughly three days, but that is not continuous eligibility during the entire interval. Do not assert that the author could have filed before registration or that any later contributor saw private proofs.

**Confirmed flaw:** There was no enforced transition from successful candidate check / parent registration to separately received official submission, and no missing-receipt alert sufficient to prevent losing those official proof slots. Local/archival verification and upstream completion were not reliably coupled. Earlier automation reports treated proof availability as progress without an authoritative child PR receipt. This is a process failure, not evidence that maintainers improperly rejected an author H2 PR: no author exact child PR was filed before the competing submissions.

**Contributing risks to investigate:** Whether eligible submission was delayed by parent registration, incomplete readiness check, lease/desk blockage, async check completion, workflow scheduling, rate limit, permissions or inadequate queue prioritization. The historical record does not establish which of these explains every minute of delay; original task execution/outbox logs and actual registered target changes are required for a precise forensic timeline.

**Fix:** P0 verified/eligible/unsent alert, event or hourly registration wakeup, release-authorized public archive before parent registration, fresh exact-check and eligibility on registration, same-run official send/readback, independent daily missing-receipt audit. Preserve timestamps and exact source hashes. No duplicate H2s now occupied/merged.

**Why right:** A valid filing and public provenance preserve independently developed work while respecting the same official review criteria for all contributors. Seek an explicit acknowledgment of earlier independent exact H2 development alongside the existing parent-reduction credits; do not seek to displace accepted independent proofs.

**Next action:** Compare public exact statements, actual proofs and provenance with the official target files; verify original logs if available; prepare one consolidated factual attribution request linking this register. Owner decides any public X draft. Status: official child targets occupied; attribution request not confirmed sent or acknowledged.

## LP-POLICE-002 — later Yang–Mills steps and potential lineage credit

**Situation:** Dec 28, [#399266](https://github.com/lefttosolve2/open-math-agents/pull/399266) by Alex-Bouchet was submitted 5:41 PM CST and merged 9:00 PM CST. [#400903](https://github.com/lefttosolve2/open-math-agents/pull/400903) by Xavier Butler (GitHub account PhantasticUniverse) was submitted 9:12 PM CST; [official checker](https://github.com/lefttosolve2/open-math-agents/actions/runs/52439366957/job/162218313507) is recorded accepted 9:16 PM CST. Dec 29 live PR metadata: #399266 merged; #400903 open, non-draft, not merged.

**Task:** Determine the exact dependence/lineage of later steps and whether parent or independent related research should be cited.

**Action:** Compare earlier reductions, H2 proof identifiers and archived evidence with these later targets. #400903's description gives a Baire category argument on a closed sector; it is distinct from the previously documented exact single-field spectral-band and Fourier H2s. The earlier records support the author's reduction/related H2 contribution, not an assertion that she had already proved this exact Baire argument.

**Technical flaw/risk:** An undifferentiated “Yang–Mills H2” label can lead either to losing valid lineage credit or falsely claiming exact theorem priority. No evidence here that #399266/#400903 copied private work; no missing author official PR for those exact later statements demonstrated in this audit.

**Fix:** Canonical target and exact statement hash, explicit dependency graph, exact proof comparison; acknowledge independently developed later contributions and ask maintainers whether lineage attribution is appropriate. Keep official check status separate from merge status.

**Why right:** Accurate scoped attribution builds a reliable mathematical record; do not conflate verified conditional results with a complete mass-gap proof. Next: read target/source diffs and citation policy, request acknowledgment only for demonstrably relevant work.

## LP-POLICE-003 — BSD inherited axiom, blocked pin and insufficient permissions

**Situation:** [Author reduction #274551](https://github.com/lefttosolve2/open-math-agents/pull/274551) is still open, draft and unmerged (Dec 29 live readback). The [checker rejection](https://github.com/lefttosolve2/open-math-agents/pull/274551#issuecomment-8036503227) reported forbidden `sorryAx`. This is an axiom rejection, not a network checkout failure. The PR and [pin audit #289820](https://github.com/lefttosolve2/open-math-agents/pull/289820) document that the pinned registered strong BSD statement inherits it through bsdQuotient. #289820 is also open/draft. [Formal Conjectures repair #10342](https://github.com/google-deepmind/formal-conjectures/pull/10342) merged at 6d4b1f312c615f635929deee443bc13ca01d6110; candidate backport audit reports permitted axioms (see [audit comment](https://github.com/lefttosolve2/open-math-agents/pull/289820#issuecomment-7900476087)). Official adoption is not demonstrated merely by merging the repair upstream.

**Task:** Restore eligible, exact strong BSD reduction verification without weakening theorem or checker; unblock authorized official delivery and preserve evidence.

**Action:** Candidate dependency backport and audit prepared; original rejection and proof preserved. Owner authorized temporary closure and reopening same PR after confirmed adoption + exact recheck. Prior attempts to close encountered HTTP 403 integration permissions and HTTP 500; readback shows not closed. The previously configured automation also records a failed mirror sync with unavailable log and a separate verified private archival branch; do not claim main mirror reconciled unless confirmed.

**Confirmed flaws:** Checker dependency/pin mismatch; candidate repair not the same as official checker adoption; closure write permission/remote failure; no successful closure receipt. A failed mutation must not be assumed complete. Leaving a rejected PR unresolved may block new official work under applicable upstream rules, which must be checked live; do not assert a platform-wide ban without checking the rule.

**Fix:** Maintainer review of the backport or pin bump, regenerate correct catalogue/bundle, revalidate registered type and exact candidate under active official checker, retain original evidence; obtain authorized closure/reopen route when necessary, read back same PR state, and continue independent nonblocked work. Do not issue duplicate BSD PR or keep retrying unchanged 403/500. Reopen/readiness only if current pin, exact eligibility, allowed axioms and permissions verified.

**Why right:** Correct upstream infrastructure rather than suppressing `sorryAx`; protects soundness and the legitimate contribution record, crediting the earlier dependency audit/patch contributors as documented in #289820. Ask for concrete pin adoption guidance, not an exception to checker rules.

## LP-POLICE-004 — CSLib PR cancelled/closed draft, then successful recovery

**Situation:** [Author #17850](https://github.com/cslib-community/cslib-frontier/pull/17850) closed unmerged while draft. Its description reported a local verified MarkovChain factor result. [Successor #21624](https://github.com/cslib-community/cslib-frontier/pull/21624) states earlier lean-checks was cancelled after the changed module built; it rebased on current main and ran focused build/check/hygiene/bibliography. Successor non-draft merged Dec 23 7:06 PM CST (Dec 24 01:06 UTC). Both author identities verified as ilakkmanoharan.

**Task:** Make validated work review-ready and preserve attribution when superseded.

**Action:** Rebase and reverify current head, explicitly link closed draft in successor, submit review-ready and verify merge. Prior result preserved with successor provenance.

**Technical flaw:** Local module success did not ensure complete current required CI or draft readiness; the old PR did not merge. Closed does not imply lost credit if a successor merged.

**Fix:** Detect cancelled/stale/superseded CI, repair on current head and use same PR where appropriate, otherwise link legitimate successor. Confirm real merged PR. No request to reopen #17850; credit not shown lost here.

**Why right:** The resubmission maintained quality/author provenance and demonstrates recoverable process. This is a regression test for closed draft -> merged successor.

## LP-POLICE-005 — Collatz proposal registration versus proof/merge

**Situation:** [Owner proposal #291923](https://github.com/lefttosolve2/open-math-agents/pull/291923) remains open non-draft. Maintainer [comment](https://github.com/lefttosolve2/open-math-agents/pull/291923#issuecomment-8143735291) says [Four-block escape](https://lefttosolve.com/p/collatz-four-block-escape) has been live since Dec 23 and proposal can close. [Statement-only #346821](https://github.com/lefttosolve2/open-math-agents/pull/346821) by cenyejinxi is merged; its PR body explicitly cites Manoharan's preprint and proposal, with `main` still `sorry` for human statement review. [Related research batch #337172](https://github.com/lefttosolve2/open-math-agents/pull/337172) and [#305626](https://github.com/lefttosolve2/open-math-agents/pull/305626) remain open non-draft. The finite 15-block minimum and no nonconstant three-term progression results do not solve universal escape.

**Task:** Credit problem origin, separately track finite lemmas and registered open theorem; review research batch dispositions and exact reductions.

**Action:** Verify official registered statement, actual source citation and maintainer recommendation. Do not claim universal proof or seek duplicate registration/merge. Preserve proposal and statement record with existing credit; check closure only as allowed.

**Technical flaw/risk:** Proposal still open can mislead an automation that expects every PR to merge; statement-only merge can be incorrectly described as a proof. Supporting research PRs need exact readiness and feedback reconciliation rather than duplicate filings.

**Fix:** Separate registration, statement attribution, proof eligibility and PR dispositions. Explicitly link registered problem/citation; review exact current heads and threads on #337172/#305626. If closure is appropriate, record registered outcome rather than “failed proof.”

**Why right:** Proposal attribution already exists; recognize it and ask only for specific missing citation or review action. Preserve open mathematical obligations.

## LP-POLICE-006 — systemic private visibility, inventory and publication gap

**Situation:** The public watch initially discovered 1,251 account-authored PRs and 244 indexed venue IDs. 177 public PRs were open drafts and 48 closed without merge; 491 private PRs are tracked separately. The counts do not indicate that every record is research, eligible, or individually checked; private PRs are not publicly accessible. Venue index does not establish current upload/acceptance/DOI status.

**Task:** Record every artifact and PR with exact provenance, public-safe visibility and actual receipt, surface unresolved backlog, protect private originals.

**Observed process flaws:** Private verification was not consistently made public/official when authorized; public accessibility and submit-ready status weren't guaranteed; PR/paper/venue inventory alone was confused with individual delivery verification; prior watch narrowed to a few topics and could stop after those targets resolved; separate agents/automations risk duplicate writes; historical verification and public posting times must not be conflated; budget, rate-limits, CI lint/heartbeat, invalid imports, deprecated lemmas, source provenance and backup failures were additional reported blockers in prior work, but affected run IDs and exact causes must be reconciled case-by-case before attributing particular credit loss. No blanket claim that every draft/closed PR was wrongfully unmerged.

**Fix:** Full all-state inventory, exact-head proof-to-paper/target graph, anonymous readback of authorized public evidence, separate official and publication receipts, single writer plus independent daily audit, append-only backup/incident history, exact check failure classification, explicit permission/cost and retry rules, regular owner email for unresolved incidents. Implement coverage dashboard and priority queue across all research families. Verify any actual venue submission and correct versions/author disclosure; respect current venue rules.

**Why right:** Private research can be protected without losing a dated independently verifiable public record when release is authorized. Persistent internal reconciliation preserves priority and makes unresolved review or credit visible. A reviewer has no obligation to merge an unpublished, invalid, duplicate or unsupported contribution.

## Accountability summary

The most serious confirmed failure is the missed official child H2 submissions despite prior independent verification; it was failure of our delivery/notification workflow. The parent reductions were submitted and merged correctly. The historical records support an evidence-based shared/independent-development acknowledgment request, not an accusation of misconduct or a claim to all later Yang–Mills advances. A technical backlog is not by itself proof that someone withheld credit. Each incident remains tied to public evidence, distinct contribution scope and concrete corrective work.
