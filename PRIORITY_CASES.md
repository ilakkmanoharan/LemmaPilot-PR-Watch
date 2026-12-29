# Priority-case status and historical verification evidence

Snapshot: Dec 28, 2026 CST. Current metadata below was re-read from official GitHub PRs when initializing this watch. Original verification time is distinct from subsequent archive publication and from upstream acceptance.

- [#333550](https://github.com/lefttosolve2/open-math-agents/pull/333550) — ilakkmanoharan; merged. Created 2026-12-22T00:12:59Z; merged 2026-12-25T18:49:25Z; head `8d79df3f1e5e12ae899a43d0470a932b709de32c`.
- [#336178](https://github.com/lefttosolve2/open-math-agents/pull/336178) — ilakkmanoharan; merged. Created 2026-12-22T18:20:16Z; merged 2026-12-25T20:20:54Z; head `29ae92b71e83b84b5bcd678aed8d739f5584fef2`.
- [#368505](https://github.com/lefttosolve2/open-math-agents/pull/368505) — MonMothma1ABY; merged. Created 2026-12-25T19:02:00Z; merged 2026-12-25T20:38:00Z; head `86db49641a08bb13f710a5bae5cf1123542d37cb`.
- [#369410](https://github.com/lefttosolve2/open-math-agents/pull/369410) — EugeneDraitsev; merged. Created 2026-12-25T21:11:16Z; merged 2026-12-25T22:48:32Z; head `f57d99ab3e20cef0124c68d775d0328b5b29ae90`.
- [#399266](https://github.com/lefttosolve2/open-math-agents/pull/399266) — Alex-Bouchet; merged. Created 2026-12-28T23:41:27Z; merged 2026-12-29T03:00:54Z; head `668148f648dd72331e321cd2c42ba24934ff8e7e`.
- [#400903](https://github.com/lefttosolve2/open-math-agents/pull/400903) — PhantasticUniverse; open. Created 2026-12-29T03:12:24Z; head `614d765271277981f09f8a2b95be87bedb76a373`.
- [#274551](https://github.com/lefttosolve2/open-math-agents/pull/274551) — ilakkmanoharan; open. Created 2026-12-12T18:56:54Z; head `03816c6096d1ee5f0f0238f4e9393eef3f7109f7`.
- [#289820](https://github.com/lefttosolve2/open-math-agents/pull/289820) — ilakkmanoharan; open. Created 2026-12-14T00:32:34Z; head `13671d5e71d4edc546df9d24a52a8f18865250d1`.
- [#305626](https://github.com/lefttosolve2/open-math-agents/pull/305626) — ilakkmanoharan; open. Created 2026-12-17T05:08:06Z; head `4fb6b0c5a99bfbe57fb64d78a5c4d31cba5149cc`.

- #400903 official checker accepted at 2026-12-29T03:16:40Z, i.e. Dec 28 9:16 PM CST; current GitHub account shown as PhantasticUniverse. [Checker](https://github.com/lefttosolve2/open-math-agents/actions/runs/52439366957/job/162218313507). Await maintainer review.
- #274551 remains open and unmerged; prior closure attempts were blocked by insufficient upstream integration permissions/HTTP 500. Do not retry unchanged failures or duplicate; verify upstream fix adoption and authorize same-PR reopening only after exact eligible checker acceptance if closure succeeds. #289820 remains open.
- #305626 remains open; check substantive reviewer feedback and exact checker results before proceeding.
- #399266 and #400903 concern later, distinct steps. The earlier owner proof records support credit for original parent reduction and related H2s, not a claim of earlier proof of the exact later Baire-category argument. No accusation of copying is warranted by this record.

---

# Public evidence index — Yang–Mills attribution review
**Ilakkuvaselvi Manoharan (ilakkmanoharan)** · December 28, 2026

This public index replaces private LemmaPilot PR and Actions links for attribution discussions. The public records contain exported source snapshots and selected verification evidence, not access to the original restricted repository or its full CI logs. All local dates below are CST (UTC−6).

## December 20: spectral-band verification

- December 20, 10:50 PM CST (2026-12-21 04:50:09 UTC): original run 50730338853, job 156542520854; commit `6945811880fac9ef82748816b584ba3274b41c45`, source blob `a2c1bf56dd7d6ab4d3e8e9851cc2f18c7099fce6`.
- [Public Lean source snapshot](https://github.com/ilakkmanoharan/ilak-conjectures/blob/1604b767cdd2734dd43a9a5e23163c3b97e2cb39/research/ym-priority-audit-2026-12-28/LowerGapReduction-6945811.lean)
- December 20, 10:53 PM CST (2026-12-21 04:53:53 UTC): expanded 11-declaration audit, original run 50730632328, job 156543454249; commit `dec80874838d668e76ab503ec1aba7ae4f300c47`, source blob `13e537f4d9f7b005d599ecec38c7d0510dedbe86`.
- [Public expanded Lean source snapshot](https://github.com/ilakkmanoharan/ilak-conjectures/blob/c97a3bd81c97ebaca377ff3ac60998e0fc3a7b34/research/yang-mills-wilson-2026-12-24/early-certified-lemmas/LowerGapReduction.lean)
- [Historical verification audit](https://github.com/ilakkmanoharan/LemmaPilot-evidence/blob/bed2007c131e9c02231a2d062c7ebfa1a18a9466/research/ym-priority-audit-2026-12-28/README.md)

## December 21: Laplace band-exclusion proof

- December 21, 4:33 PM CST (2026-12-21 22:33:36 UTC): original run 50913186878, job 157162857008; commit `556f98881aa9ea19d145e42de42d86c03fb5ae8f`, source blob `f1e2ae391c356da1cb64105cf78ba602d8f66b36`.
- [Public Lean source](https://github.com/ilakkmanoharan/ilak-conjectures/blob/c97a3bd81c97ebaca377ff3ac60998e0fc3a7b34/research/yang-mills-wilson-2026-12-24/early-certified-lemmas/RawLaplaceBand.lean)
- [Official reduction PR #333550](https://github.com/lefttosolve2/open-math-agents/pull/333550): submitted December 21, 6:12 PM CST; merged December 25, 12:49 PM CST.

## December 22: single-field spectral-band H2 (private PR 77)

- December 22, 12:14 PM CST (2026-12-22 18:14:07 UTC): original run 51131781523, job 157904112472; commit `f27bb3c980a9e7f1b1eba582f62888ebbdb9449d`, proof blob `e8298596b1931928f950d426c2d790ce0d2a6486`.
- December 25 post-merge replay: 1:03 PM CST, original run 51832672168, job 160244888535.
- [Public exact H2 Lean proof](https://github.com/ilakkmanoharan/ilak-conjectures/blob/1e000b2475a2f6ca4b88a53d4664d48a29abc5fb/research/yang-mills-wilson-2026-12-24/h2-certificates/wpc-yang-mills-existence-and-mass-gap.R1.H2.R1.H2.R1.H1.R1.H2.lean)
- [Public original verification evidence](https://github.com/ilakkmanoharan/ilak-conjectures/blob/2bcb14250944900533c4bb26a743dc2b83a15ca3/research/yang-mills-wilson-2026-12-24/h2-certificates/README.md#single-field-spectral-band-exclusion)
- [Related official H2 PR #368505](https://github.com/lefttosolve2/open-math-agents/pull/368505).

## December 22: Fourier reduction and exact orthogonal-sector H2 (private PR 78)

- [Official reduction PR #336178](https://github.com/lefttosolve2/open-math-agents/pull/336178): submitted December 22, 12:20 PM CST, merged December 25, 2:20 PM CST.
- December 22, 12:22 PM CST (2026-12-22 18:22:30 UTC): Fourier output, original run 51133765468, job 157911075395; commit `f06e7a47988fa0dece164bc006670e90d0593da2`, reduction blob `5639d3bd8da7831e5ddb1cfca385f4a8435a1298`, Fourier blob `d9cf6518332c26c5694e1d5bd63bdf561c490756`.
- [Public Fourier Lean source](https://github.com/ilakkmanoharan/ilak-conjectures/blob/c97a3bd81c97ebaca377ff3ac60998e0fc3a7b34/research/yang-mills-wilson-2026-12-24/early-certified-lemmas/FourierAveraging.lean)
- December 22, 12:30 PM CST (2026-12-22 18:30:35 UTC): exact original H2 check, run 51134931612, job 157917237729; commit `25d52f558f0e5702d3371a1990bcaa21437c3fc1`, proof blob `4d34bc2664c9a14c23d6dfcddce34d35dbacf2ec`.
- December 25 post-merge replay: 2:41 PM CST, run 51844434783, job 160282467089.
- [Public exact H2 Lean proof](https://github.com/ilakkmanoharan/ilak-conjectures/blob/df58689f98836cb0b11cd66a744a868f5f9ff923/research/yang-mills-wilson-2026-12-24/h2-certificates/wpc-yang-mills-existence-and-mass-gap.R1.H2.R1.H2.R1.H2.R1.H2.lean)
- [Public original verification evidence](https://github.com/ilakkmanoharan/ilak-conjectures/blob/2bcb14250944900533c4bb26a743dc2b83a15ca3/research/yang-mills-wilson-2026-12-24/h2-certificates/README.md#orthogonal-sector-fourier-escape)
- [Related official H2 PR #369410](https://github.com/lefttosolve2/open-math-agents/pull/369410).

Both exact H2 checks reported only `propext`, `Classical.choice`, and `Quot.sound`. These are archived verification records, not evidence that the private PRs were submitted to the official checker. The two exact H2s were not separately filed upstream before the competing official submissions.

## December 28: later official contributions

- [PR #399266 — Alex-Bouchet](https://github.com/lefttosolve2/open-math-agents/pull/399266): submitted 5:41 PM CST, merged 9:00 PM CST.
- [PR #400903 — Xavier Butler](https://github.com/lefttosolve2/open-math-agents/pull/400903): submitted 9:12 PM CST; official Lean checker accepted at 9:16 PM CST.

The earlier private verification records support earlier independent work on the identified reductions and H2 statements. They do not by themselves establish that every argument in the later December 28 submissions is identical, or that later contributors had access to the private work. The reductions and formal conditional lemmas do not establish an unconditional Yang–Mills mass gap.

## Public papers and additional repositories

- [Zenodo paper](https://doi.org/10.5281/zenodo.25641912)
- [Zenodo updated version](https://doi.org/10.5281/zenodo.25646017)
- [SciLayer article](https://sci-layer.vercel.app/articles/yang-mills-conditional-spectral-reductions)
- [Public LemmaLib PR #23](https://github.com/ilakkmanoharan/lemmalib/pull/23)
- [Public Ilak Conjectures PR #6](https://github.com/ilakkmanoharan/ilak-conjectures/pull/6)
- [Public YangMillsResearch PR #44](https://github.com/ilakkmanoharan/YangMillsResearch/pull/44)
- [Public YangMillsMassGapLab PR #43](https://github.com/ilakkmanoharan/YangMillsMassGapLab/pull/43)
- [Public LemmaLib H2 certificate archive](https://github.com/ilakkmanoharan/lemmalib/blob/e686e632271dc9ad95df06f0f767bc84105892f8/research/yang-mills-wilson-2026-12-24/h2-certificates/README.md)
- [Public historical priority audit and inventory](https://github.com/ilakkmanoharan/ilak-conjectures/blob/6afb1e03238fafb4345d684fee674ad37f37dced/research/ym-priority-audit-2026-12-28/README.md)

The publication date of this index is not the original verification date. Historical run IDs, original commit and blob SHAs, selected archived verdicts, source snapshots, and official PR timestamps should be evaluated together in any attribution review.



## Priority discussion reconciliation (initial live check)

- [#274551 rejection comment](https://github.com/lefttosolve2/open-math-agents/pull/274551#issuecomment-8036503227) remains the last discussion entry (checker-reported `sorryAx`). No new human reply; owner authorized closure, but upstream permissions prevented closure at prior attempts. No duplicate submission and no redundant bot reply. Monitor the pin repair and actual adoption; preserve source and exact recheck evidence.
- [#289820 audit comment](https://github.com/lefttosolve2/open-math-agents/pull/289820#issuecomment-7900476087) is the owner's existing successful candidate backport audit. No newer reviewer response was returned; candidate backport verification is distinct from adoption of official pin.
- #305626, #333550 and #336178 returned no discussion entries in this check. No new substantive unanswered human request was identified among these five priority PRs, and no external response, duplicate submission or unsafe merge was sent.


## 2026-12-28 CST — Collatz catalogue disposition

- [Owner proposal #291923](https://github.com/lefttosolve2/open-math-agents/pull/291923) (head `fe2a22855a38f12e6514ed0064250bb9d57b3ed1`) remains open/unmerged. The [maintainer's December 28 comment](https://github.com/lefttosolve2/open-math-agents/pull/291923#issuecomment-8143735291) confirms the problem has been live since December 23 at [Four-block escape](https://lefttosolve.com/p/collatz-four-block-escape) and the proposal can close; this is registration, not a completed theorem. Earlier substantive discussion was already answered; no duplicate reply sent.
- [Statement-only PR #346821](https://github.com/lefttosolve2/open-math-agents/pull/346821) by cenyejinxi is merged. The [current registered statement](https://github.com/lefttosolve2/open-math-agents/blob/main/statements/collatz-four-block-escape.lean), blob `9e598a8ee4e4b048b45efeb3bbe9a70552ef8818`, states the all-depth escape proposition; its theorem body remains `sorry`. No proof at the exact proof path was returned. The owner's finite-depth minimum and supporting progression-rigidity results do not discharge this universal target. [Related research batch #337172](https://github.com/lefttosolve2/open-math-agents/pull/337172) remains open. No official submission or closure performed in this check.
- Rechecked the two original Yang–Mills reduction and H2 occupations; the four official PRs remain merged. Existing [public scoped certificate sources and historical verification index](https://github.com/ilakkmanoharan/lemmalib/blob/1612574a663b0976dd71e034ddc19cc1a634e9e0/research/yang-mills-h2-verified-2026-12-25/certificates/README.md) include the three unchanged supporting Lean blobs. No duplicate archive or submission. The BSD rejection in #274551 remains open; its official checker rejected forbidden `sorryAx` rather than a checkout failure. No new permission or pin adoption established.

## 2026-12-29 operational reconciliation

Live readback at 07:34 UTC: #333550, #336178, #368505, #369410 and #399266 remain merged; #400903 remains open. [One consolidated H2 provenance/attribution request](https://github.com/lefttosolve2/open-math-agents/pull/336178#issuecomment-8178107018) posted by the owner at 07:29:51 UTC with scoped prior evidence; response pending. Both H2 slots occupied and no duplicate proof submitted. #274551 remains open/draft and rejected; current catalogue still cites the pre-repair pin. [BSD adoption/authorized closure guidance request](https://github.com/lefttosolve2/open-math-agents/pull/289820#issuecomment-8178116583) posted at 07:30:17 UTC; await reply and exact checker adoption, no unchanged retry. Both comments were attempted via integration (403), then successfully posted and read back via authorized signed-in account. #291923 registered with acknowledgment; no duplicate message. [Police runtime status](police/STATUS-2026-12-29.md) tracks the new queue and prior evidence. No newly eligible official proof submission receipt was demonstrated in this bounded scan.

## 2026-12-29T10:23:13Z — W6-E1.R2.H4 conditional analytical advance

[Companion #51](https://github.com/ilakkmanoharan/YangMillsResearch/pull/51) and [parent integration #52](https://github.com/ilakkmanoharan/YangMillsResearch/pull/52) staged on the actual open W6-E1 predecessor #10. Sharp under the two abstract budgets: eta >= alpha*kappa/(1+kappa+2*sqrt(kappa*(1-alpha))) for 0<alpha<1; alpha=1 gives eta>=1. [Exact source/paper/verification boundary](https://github.com/ilakkmanoharan/YangMillsResearch/blob/3d3ca0b83117b3c9a5d0bd25d59715405ce1e420/theory/YM-THEORY-01/research-areas/03-neutral-sector/lemmas/W6-E1/extension-R2-H4/README.md). Five exact local rational tests passed; Lean candidate unexecuted, not a physical or continuum result. No new official target or receipt.

Matched 11-file archives: [YangMillsMassGapLab #49](https://github.com/ilakkmanoharan/YangMillsMassGapLab/pull/49), [ilak-conjectures #94](https://github.com/ilakkmanoharan/ilak-conjectures/pull/94), [LemmaLib #97](https://github.com/ilakkmanoharan/lemmalib/pull/97), [evidence #71](https://github.com/ilakkmanoharan/LemmaPilot-evidence/pull/71). Two reviewer requests for hypothesis/provenance indexing were addressed and replies read back: [#51 thread](https://github.com/ilakkmanoharan/YangMillsResearch/pull/51#discussion_r5084605792), [lab #49 thread](https://github.com/ilakkmanoharan/YangMillsMassGapLab/pull/49#discussion_r5084606483). Revised heads remain open, no fresh required-check approval claimed. Both public live catalogs record the staged extension. Existing upstream H2s remain merged/occupied, #274551 rejection unresolved at unchanged pin; no duplicate filings. This is a bounded delta, not an exhaustive audit of all earlier PRs or venues.

## Dec 29, 2026 — bounded 2026-12-29T10:56:53Z UTC checkpoint

- W6-54.R2.H2 conditional spectral-window refinement: [review-only component #53](https://github.com/ilakkmanoharan/YangMillsResearch/pull/53), [integration #54](https://github.com/ilakkmanoharan/YangMillsResearch/pull/54), source head `4dffe1830cbbdf1a9ac7292320e0c42424bab234`. 5 local exact-rational tests; unexecuted scoped Lean candidate, no axiom result. Actual physical Wilson probe and continuum mass gap open. No official registered exact target demonstrated.
- Public archives [MassGapLab #50](https://github.com/ilakkmanoharan/YangMillsMassGapLab/pull/50), [LemmaLib #98](https://github.com/ilakkmanoharan/lemmalib/pull/98), [ilak-conjectures #95](https://github.com/ilakkmanoharan/ilak-conjectures/pull/95), [evidence #72](https://github.com/ilakkmanoharan/LemmaPilot-evidence/pull/72); 11 packet and 3 registration blobs exact. MassGapLab #50 P1 register omission repaired at `417f19008f0ff54c578b1e521e19e0084d4b7a7b`, [reply](https://github.com/ilakkmanoharan/YangMillsMassGapLab/pull/50#discussion_r5084902513); current review/checks still required. H4 matching registration heads reconciled; remain open, no kernel evidence. All archive/stack PRs unmerged.
- Official #274551 remains open/rejected at unchanged pin; owner/maintainer guidance pending. Former H2 slots merged, no duplicate. No new eligible verified proof/official receipt established. Bounded coverage, historical backlog persists. No paid dispatch.

## 2026-12-29T11:54:17Z: new prospective one-field target
- [#402841](https://github.com/lefttosolve2/open-math-agents/pull/402841) by Alex-Bouchet, exact head `0ff8b74305fb7512a12721d03b8694d50d9cf5cb`; credits Manoharan's #333550. Open non-draft; [check skipped](https://github.com/lefttosolve2/open-math-agents/actions/runs/52493365926), proposed H2 not independently registered. W6-55.R3.H2 [#56](https://github.com/ilakkmanoharan/YangMillsResearch/pull/56) provides conditional analytic argument, not exact Lean result. H1, real reconstruction and mass gap open. No submission or duplicate; track parent and exact eligibility.

## 2026-12-29 12:59 UTC — new Yang–Mills disposition and bounded Collatz research

[Upstream #400903](https://github.com/lefttosolve2/open-math-agents/pull/400903) merged at 11:59:16 UTC, third-party author PhantasticUniverse, head `614d765271277981f09f8a2b95be87bedb76a373`, proof blob `b192580c8c96ef4810034a878dce5067e73ced4c`. [Official check](https://github.com/lefttosolve2/open-math-agents/actions/runs/52439366957/job/162218313507) accepted with propext, Classical.choice, Quot.sound. Conditional Baire category child, not owner credit or continuum mass gap. Sibling H1 has no matching verified exact proof; do not send duplicate. #274551 remains rejected/open with unchanged checker pin; no new send. [Current rules](https://lefttosolve.com/join.txt).

CSAD-18.R3.H3-v0.1 staged in [ilak-conjectures #97](https://github.com/ilakkmanoharan/ilak-conjectures/pull/97), [LemmaLib #100](https://github.com/ilakkmanoharan/lemmalib/pull/100), [evidence #74](https://github.com/ilakkmanoharan/LemmaPilot-evidence/pull/74), [odd-window #2](https://github.com/ilakkmanoharan/collatz-finite-odd-window/pull/2). Exact local Python screen periods 1–40000, 47,632,364 minima replayed, 474,921,407 shortcut steps, zero nonclearing; six unit tests. Conditional finite cycle exclusion, not global Collatz theorem or independent novelty claim. Lean helpers unexecuted; no kernel or axiom verdict. Staged archive only, no official receipt; review/verification/metadata reconciliation remains open. [Previous scoped historical checker provenance repaired in #83](https://github.com/ilakkmanoharan/ilak-conjectures/pull/83).

## 2026-12-29 13:57 UTC — W6-D1 directional staple budget
- Canonical integration https://github.com/ilakkmanoharan/YangMillsResearch/pull/59 at `09c4f265b1cd0e391b1b63d4c9133612962df466`; two review-only components; no separate merge. Finite fixed-environment analytic conditional KL/affinity and path budget; six Python unit tests, 12 quadrature radii, 1152 triples, 7161 exact rational cases. Scoped Lean candidates unexecuted, axiom verdict unobserved, actual physical Wilson conditions OPEN; no exact official target or receipt.
- Public-safe CSAD-18 revised archive packets reconciled (19 canonical blobs each); no kernel or official delivery asserted. Historical priority blockers remain. Review current exact heads and predecessor before any integration.
