import copy
import unittest
from metrics import reconcile, markdown

A = "a" * 40
B = "b" * 40
C = "c" * 40
def sample():
    return {"run_id":"r1","observed_at":"2026-12-30T00:00Z",
        "prs":[{"repo":"owner/repo","number":1,"status":"open","origin":"scheduled",
                "origin_run":"r1","origin_receipt":"immutable creation receipt"},
               {"repo":"owner/repo","number":2,"status":"draft","app":"chatgpt-codex-connector"}],
        "proofs":[{"declaration":"a.b","source_blob":A,"source_readback":A,"kind":"theorem",
                   "kernel_conclusion":"success","checked_commit":B,"job":"https://github.com/x/job/1",
                   "audit_receipt":"sha:abc","axiom_evidence":"reported_allowlist","axioms":[],
                   "scope":"conditional","origin":"scheduled","origin_run":"r1",
                   "origin_receipt":"creation proof receipt"}],
        "publications":[{"venue":"Zenodo","record_id":"1","state":"published","owner_verified":True,
                         "version_verified":True,"paper_id":"p1","receipt":"https://zenodo.org/records/1"}],
        "coverage":{"pr_shards":[{"total":2,"retrieved":2,"complete":True}]}}
class MetricsTests(unittest.TestCase):
    def test_counts_and_origin(self):
        r = reconcile(sample())
        self.assertEqual(r["prs"]["creation_origin"], {"manual":0,"scheduled":1,"unknown":1})
        self.assertEqual(r["lean"]["exact_declaration_source_pairs"],1)
        self.assertEqual(r["lean"]["distinct_full_hypotheses"],0)
        self.assertEqual(r["publications"]["verified_versioned_venue_records"],1)
        self.assertIn("lower bounds",markdown(r))
    def test_duplicate_pr(self):
        d=sample(); d["prs"].append({**d["prs"][0],"repo":"OWNER/REPO"})
        with self.assertRaises(ValueError): reconcile(d)
    def test_duplicate_proof(self):
        d=sample(); d["proofs"].append(copy.deepcopy(d["proofs"][0]))
        with self.assertRaises(ValueError): reconcile(d)
    def test_same_name_new_source(self):
        d=sample(); d["proofs"].append({**d["proofs"][0],"source_blob":C,"source_readback":C})
        r=reconcile(d)["lean"]; self.assertEqual(r["exact_declaration_source_pairs"],2)
        self.assertEqual(r["distinct_declaration_names"],1)
    def test_sorry_custom_axioms(self):
        for ax in ["sorryAx","custom_axiom"]:
            d=sample(); d["proofs"][0]["axioms"]=[ax]
            self.assertEqual(reconcile(d)["lean"]["exact_declaration_source_pairs"],0)
    def test_source_mismatch(self):
        d=sample(); d["proofs"][0]["source_readback"]=C
        self.assertEqual(reconcile(d)["lean"]["exact_declaration_source_pairs"],0)
    def test_failed_kernel(self):
        d=sample(); d["proofs"][0]["kernel_conclusion"]="failure"
        self.assertEqual(reconcile(d)["lean"]["exact_declaration_source_pairs"],0)
    def test_missing_axiom_evidence(self):
        d=sample(); del d["proofs"][0]["axiom_evidence"]
        self.assertEqual(reconcile(d)["lean"]["exact_declaration_source_pairs"],0)
    def test_definition_not_proof(self):
        d=sample(); d["proofs"][0]["kind"]="def"
        self.assertEqual(reconcile(d)["lean"]["exact_declaration_source_pairs"],0)
    def test_full_statement_gate(self):
        d=sample(); d["proofs"][0]["scope"]="full_hypothesis"
        with self.assertRaises(ValueError): reconcile(d)
        d["proofs"][0].update(hypothesis_id="H1",statement_match=True,statement_receipt="checked match")
        self.assertEqual(reconcile(d)["lean"]["distinct_full_hypotheses"],1)
    def test_origin_gate(self):
        d=sample(); del d["prs"][0]["origin_receipt"]
        with self.assertRaises(ValueError): reconcile(d)
    def test_publication_gate(self):
        for change in [{"state":"submitted"},{"version_verified":False},{"owner_verified":False}]:
            d=sample(); d["publications"][0].update(change)
            self.assertEqual(reconcile(d)["publications"]["verified_versioned_venue_records"],0)
    def test_duplicate_publication(self):
        d=sample(); d["publications"].append({**d["publications"][0],"venue":"zenodo"})
        with self.assertRaises(ValueError): reconcile(d)
    def test_multiple_venues_one_paper(self):
        d=sample(); d["publications"].append({**d["publications"][0],"venue":"Other"})
        r=reconcile(d)["publications"];self.assertEqual(r["distinct_papers"],1)
        self.assertEqual(r["verified_versioned_venue_records"],2)
    def test_incomplete_search(self):
        d=sample(); d["coverage"]["pr_shards"][0]["complete"]=False
        self.assertFalse(reconcile(d)["coverage"]["pr_census_complete_within_search_scope"])
    def test_capped_search(self):
        d=sample(); d["coverage"]["pr_shards"][0].update(total=1000,retrieved=1000)
        self.assertFalse(reconcile(d)["coverage"]["pr_census_complete_within_search_scope"])
    def test_replay_delta(self):
        d=sample(); prior=reconcile(d); d["run_id"]="r2"
        r=reconcile(d,prior)
        self.assertEqual(r["delta"]["proofs_newly_observed"],0)
        self.assertEqual(r["prs"]["scheduled_this_run"],0)
        self.assertEqual(r["lean"]["scheduled_this_run"],0)
    def test_status_delta(self):
        d=sample(); p=reconcile(d); d["prs"][0]["status"]="merged"
        self.assertEqual(reconcile(d,p)["delta"]["pr_status_changes"],1)
    def test_no_evidence_loss(self):
        d=sample(); p=reconcile(d); d["proofs"]=[]
        with self.assertRaises(ValueError):reconcile(d,p)
    def test_never_assert_global_complete(self):
        d=sample();d["coverage"]["proof_global_complete"]=True
        self.assertFalse(reconcile(d)["coverage"]["proof_global_complete"])
if __name__ == "__main__": unittest.main()
