# Repository and venue coverage regression suite (2026-12-30)

This read-only layer complements, rather than replaces, the v2 batch and Police gates. The single existing hourly official worker remains the writer. No credentials, API calls, network operations, GitHub Actions spending, or duplicate submission workers are introduced.

## Routing and priorities

[routing.json](routing.json) is the machine-readable candidate matrix for the 38 selected core repositories (17 public, 21 opaque private slots) and 50 venue candidates. Names and refs of private repositories must be resolved only from an authorized private source-of-record map; never copy that map into this repository. The proposed private map `research/pr-watch/private-routing-map-2026-12-30.json` has been validated locally (21 entries) but is not yet persisted; separate owner authorization is required. Until available, private slots fail closed as unconfirmed. Public fork origin mappings were checked directly from GitHub repository parent metadata on December 30. A fork is staging, not official submission.

- **Yang–Mills:** canonical ecosystem, two topic public repositories and passive private backup; LeftToSolve first among eligible official targets, Formal Conjectures, Formal Papers, Mathlib, Tau Ceti, and applicable CSLib; SciLayer/alphaXiv/Zenodo, arXiv math-ph/hep-th, JMP/CMP/AHP, INSPIRE HEP.
- **Collatz/fractals:** canonical ecosystem and topic slots, finite odd-window research, CCChallenge and OEIS when appropriate, formal targets; arXiv math.NT/math.DS; INTEGERS, JIS, Experimental Mathematics.
- **Spacetime/gravity:** canonical ecosystem, topic sources and backup; arXiv gr-qc/math-ph, CQG, PRD, mathematical physics journals and applicable formal targets.
- **Quantum/reality:** canonical ecosystem, respective private/public topic slots, backups; arXiv quant-ph, Quantum, Foundations of Physics and applicable formal targets.
- **Computational universe:** canonical ecosystem and manuscript/concept destinations; relevant foundations and mathematical physics archives/journals; no publication of confidential drafts.
- **SAT/complexity:** existing shared research archives and relevant formal forks (CSLib, Mathlib and others); arXiv cs.CC/cs.LO, complexity/TCS/LMCS/JAR.
- **Formalization:** shared archives, formal contribution forks, ITP/CPP/CAV/CADE/LICS and appropriate journals.
- **Benchmarks/LemmaPilot software:** shared archive and relevant development slots, never sealed evaluations; TechRxiv, arXiv cs.AI/cs.LO, ITP/CPP/CAV/CADE/LICS, NeurIPS/ICML/ICLR, TMLR/JOSS if genuinely eligible.

Each topic has ordered candidate repository and venue IDs. In each run evaluate specific scope, license, current acceptance rules, privacy, author/AI restrictions, exclusivity, cost and permissions; mark an explicit eligible/blocked/not-applicable decision with reason. Actual eligible official submissions take precedence now; archive order cannot delay eligible upstream delivery. Journals/conferences are selective, not a bulk submit list. Confirm current venue rules and deadlines before submission; the recorded ITP dates are not live verified.

## Required worker interception points

1. **Before making PRs:** use `objective` on a pinned reviewed v2 manifest with extra context. It checks numbered reductions/hypotheses/proofs, exact relationships, independent paper paths and IDs, explicit open obligations, reviewed decomposition and the existing file/hash/Lean-receipt gate.
2. **Discover:** enumerate every repository and formal upstream (separate fork and official query) and every venue. Read all states, exhaust pagination, resolve permissions, and inventory all owner research objectives, not just PRs. Do not treat no results or a capped query as proof of completeness.
3. **Before any delivery:** evaluate all appropriate candidates per exact unit and paper version. The existing authorized worker performs actual live read-back and official submission. Record exact commit, head, state, checks, authorship, paper version, venue record identifier, status, and receipt time. Preserve historical entries and previous blockers. For public receipts, compare hashes; private read-back is aggregated only. Closed-unmerged, draft, indexed link, stale checker result, and fork PR never imply successful official delivery.
4. **After delivery / independent daily audit:** run `audit` on an authorized, redacted observation packet. Fail with status 2 for any coverage gap; write gaps and next actions into the private ledger and alert through the existing deduplicated Police path; only publish sanitized aggregate counts. Parent integration PR must link the distinct child PRs, preserve exact component heads, and have independently observed ancestry. Each substantive component has its own paper and PR; an open hypothesis stays open rather than creating a fictional proof. Do not create a paper/PR for a meaningless duplicate or routine maintenance.
5. **Acceptance/merge/indexing:** track separate current-head CI, Lean result and permitted axioms, attribution, official receipt, reviewer feedback, publication, DOI, acceptance, merge, and index status. Existing Police checks and venue-specific eligibility remain mandatory; the coverage audit does not replace them.

## CLI

Run from repo root using Python 3.10+:
```sh
python3 -m unittest discover -s research/workflow/coverage -v
python3 -m unittest discover -s research/workflow -p 'test_*gate.py' -v
python3 -m unittest discover -s research/workflow/tests -v
python3 -m unittest discover -s police/tests -v
python3 research/workflow/coverage/audit.py baseline
python3 research/workflow/coverage/audit.py objective /authorized/reviewed/manifest.json
python3 research/workflow/coverage/audit.py audit /authorized/redacted/observation.json
python3 research/workflow/coverage/audit.py private-map /authorized/private-routing-map.json
```

The baseline reads the actual public registers, checks stable-key uniqueness, and returns counts as historical metadata only. The private-map check validates the complete 21-slot mapping without printing names.

## Extended objective contract

Keep the existing `lemmapilot.lemma-batch.v2` schema. Add `lemma_statement` and `decomposition_review` with `smallest_meaningful: true`, reviewer and checked_at. This is a review attestation, not a machine proof that the set of all possible reductions is exhaustive. Every paper has a `context` object: title, conjecture, research_area, lemma, claim_scope, lemma_id, component_id. On component papers also include status, reduction_id, applicable hypothesis_id, applicable proof_id. Use numbered suffixes R01/H01/P01 etc.; each unresolved hypothesis needs open_reason and next_action. Existing exact source/PDF and independent checker requirements remain unchanged. The parent and component manuscripts are distinct hashed files; reviewers must read them and attest substantive content.

## Observation packet contract

Schema `lemmapilot.coverage-observation.v1`, classification `public-safe`, observed_at ISO 8601. Supply independently observed objective discovery completeness, objectives (id, unit_ids, decomposition_readback), units (id, parent_id for non-parent, kind, topic, classification, artifact_sha256, proof_status, verification for verified items); scans (target, complete, pagination_exhausted, checked_at, states for repositories including open/closed/merged/draft). For formal venue scans query the real upstream, not the fork. Include pr_inventory and venue_inventory with stable keys and unit mapping, readback for venue, or explicit nonresearch/superseded/unavailable reason for PR. Historical links remain in the input registers; unlinked entries are gaps.

Deliveries are per unit/target: decision, reason/checked_at/next_action when blocked or inapplicable, receipt on eligible public targets (readback, exact artifact_sha256, checked_at, URL, commit_sha for repositories; PR number, head_sha, draft, pr_state for active repositories; component_heads and ancestry_readback for parent integration; record_id and kind-specific status for venues; official_repository for official GitHub contributions; canonical_doi where relevant; exclusive if peer-review rules require it). For private target receipts expose only private_readback_confirmed, no private URLs or hashes. Restricted slots never receive material. Do not put raw private material in packet. A trusted observer must separately check exact current-head CI, actual Lean declaration/axioms, reviewer, authorship, acceptance and indexing; a structurally valid packet is not independent proof or evidence of deployment.

## Initial baseline and organization findings

See [baseline-2026-12-30.json](baseline-2026-12-30.json). All requested repository metadata was observed through GitHub. No complete live proof/receipt or all-PR reconciliation has yet been performed. Two dedicated topical backup candidates (Collatz/fractal and spacetime source) were not accessible at the requested names; confirm coverage by the existing central backup before creating repositories. SAT/complexity can stay in shared archives/formal forks unless volume justifies a dedicated private source/backup pair. Consolidate rather than replicate overlapping topic work (e.g., Yang–Mills research versus lab); preserve history and use a canonical owner per lemma. Do not create or rename repositories without a separate approved decision. All benchmark and holdout data remain private. 
