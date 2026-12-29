import unittest, tempfile, pathlib, json, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from engine import *

def proof():
    return {"kind":"proof","key":"proof:test","visibility":"public","public_safe":True,"head":"a"*40,
      "current_checker_pin":"pin","verification":{"result":"PASSED_EXACT","head":"a"*40,
      "source_sha256":"b"*64,"statement_sha256":"c"*64,"axiom_audit_complete":True,
      "axioms":["propext"],"placeholder_free":True,"checker_pin":"pin","check_receipt":"job"},
      "release_authorized":True,"archive_url":"https://example.test/archive","archive_readback":True,
      "target":{"id":"target","venue":"venue","registered":True,"distinct":True,"occupied":False,
      "lease_ok":True,"policy_permitted":True,"permissions_ok":True,"no_pending_rejection":True}}

class TestEngine(unittest.TestCase):
    def test_eligible_same_run(self):
        self.assertEqual(classify(proof())["action"],"submit_same_run_and_readback")
    def test_stale_head(self):
        o=proof();o["head"]="d"*40
        self.assertEqual(classify(o)["reason_code"],"missing_or_stale_exact_verdict")
    def test_stale_pin(self):
        o=proof();o["current_checker_pin"]="new";self.assertFalse(exact_verification(o))
    def test_forbidden_axiom(self):
        o=proof();o["verification"]["axioms"].append("sorryAx");self.assertFalse(exact_verification(o))
    def test_unknown_axiom_audit(self):
        o=proof();o["verification"].pop("axiom_audit_complete");self.assertFalse(exact_verification(o))
    def test_archive_missing(self):
        o=proof();o["archive_readback"]=False
        self.assertEqual(classify(o)["action"],"archive_public_safe_evidence")
    def test_parent_pending(self):
        o=proof();o["target"]["registered"]=False
        self.assertEqual(classify(o)["reason_code"],"registration_unconfirmed")
    def test_occupied(self):
        o=proof();o["target"]["occupied"]=True
        self.assertEqual(classify(o)["action"],"track_attribution_no_duplicate")
    def test_permissions(self):
        o=proof();o["target"]["permissions_ok"]=False
        self.assertEqual(classify(o)["severity"],"P0")
    def test_private_projection(self):
        o=proof();o["visibility"]="private";o["release_authorized"]=False
        self.assertEqual(classify(o)["action"],"private_release_review")
        self.assertIsNone(public_projection(o,classify(o)))
    def test_public_projection_excludes_sensitive_fields(self):
        o=proof();o["private_url"]="secret";o["email"]="private"
        self.assertNotIn("private_url",public_projection(o,classify(o)))
        self.assertNotIn("email",public_projection(o,classify(o)))
    def test_uncertain_send(self):
        o=proof();o["delivery"]={"state":"ATTEMPT_UNCERTAIN"}
        self.assertEqual(classify(o)["action"],"reconcile_receipt_before_retry")
    def test_receipt_verified(self):
        o=proof();o["delivery"]={"state":"OFFICIAL_RECEIPT_CONFIRMED","readback":True,"receipt_url":"url","target_id":"target","head":o["head"]}
        self.assertEqual(classify(o)["action"],"track_official_review")
        o["delivery"]["head"]="e"*40
        self.assertEqual(classify(o)["reason_code"],"receipt_mismatch")
    def test_external_merge_not_authorized(self):
        o={"kind":"pr","official_checker_accepted":True,"owner_controlled":False}
        self.assertEqual(classify(o)["action"],"track_upstream_decision")
    def test_owner_merge_gates(self):
        o={"kind":"pr","owner_controlled":True,"merge_authorized":True,"checks_complete":True,
          "required_checks_pass":True,"approvals_satisfied":True,"branch_rules_allow":True,"mergeable":True,
          "review_scope_ok":True,"head":"a"*40,"checks_head":"a"*40,"draft":False}
        self.assertEqual(classify(o)["action"],"merge_owner_pr_and_readback")
        o["checks_head"]="def";self.assertNotEqual(classify(o)["action"],"merge_owner_pr_and_readback")
    def test_draft_gates(self):
        o={"kind":"pr","draft":True}
        self.assertEqual(classify(o)["action"],"inspect_draft_readiness")
    def test_closed_not_merged(self):
        self.assertEqual(classify({"kind":"pr","state":"closed"})["reason_code"],"closed_not_confirmed_merged")
    def test_official_blocker(self):
        self.assertEqual(classify({"kind":"pr","official_blocker":True})["severity"],"P0")
    def test_cancelled_ci(self):
        self.assertEqual(classify({"kind":"pr","ci":"cancelled"})["action"],"classify_and_repair_current_head")
    def test_registration_is_not_proof(self):
        self.assertEqual(classify({"kind":"pr","registered_disposition":True})["reason_code"],"registered_not_proof")
    def test_venue_index_not_receipt(self):
        self.assertEqual(classify({"kind":"venue","url":"https://example.test"})["reason_code"],"indexed_link_not_receipt")
    def test_duplicate_outbox_and_receipt(self):
        with tempfile.TemporaryDirectory() as d:
            l=Ledger(pathlib.Path(d)/"db");key=official_key(proof())
            self.assertTrue(l.reserve(key));self.assertFalse(l.reserve(key))
            with self.assertRaises(ValueError):l.settle(key,"OFFICIAL_RECEIPT_CONFIRMED")
            l.settle(key,"ATTEMPT_UNCERTAIN");l.settle(key,"OFFICIAL_RECEIPT_CONFIRMED","receipt",True)
            self.assertFalse(l.reserve(key))
            with self.assertRaises(ValueError):l.settle(key,"BLOCKED")
    def test_event_history(self):
        with tempfile.TemporaryDirectory() as d:
            l=Ledger(pathlib.Path(d)/"db");x=l.append("one",{"x":1});self.assertEqual(x,l.append("one",{"x":1}))
            l.append("one",{"x":2});self.assertTrue(l.verify())
            l.db.execute("update events set payload='fake' where seq=1")
            self.assertFalse(l.verify())
    def test_notification_dedupe(self):
        with tempfile.TemporaryDirectory() as d:
            l=Ledger(pathlib.Path(d)/"db");self.assertTrue(l.notification_due("p0","2026-12-29T00:00:00+00:00"))
            l.record_notification("p0","2026-12-29T00:00:00+00:00","gmail-id")
            self.assertFalse(l.notification_due("p0","2026-12-29T01:00:00+00:00"))
            self.assertTrue(l.notification_due("p0","2026-12-30T00:00:00+00:00"))
    def test_inventory_and_gap(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d);(p/"prs.tsv").write_text("repo\tpr_number\tvisibility\ttitle\tauthor\tstatus\turl\nfoo/bar\t1\tpublic\tTest\tilakkmanoharan\topen\turl\n")
            (p/"venues.tsv").write_text("venue\tstable_key\tpublic_link\tstatus\nfoo\tfoo:1\turl\tindexed\n")
            r=audit(p/"prs.tsv",p/"venues.tsv",[]);self.assertEqual(r["inventory_count"],2);self.assertEqual(r["coverage"],"PARTIAL")
            with (p/"prs.tsv").open("a") as f:f.write("FOO/BAR\t1\tpublic\tTest\tilakkmanoharan\topen\turl\n")
            with self.assertRaises(ValueError):inventory(p/"prs.tsv",p/"venues.tsv")

if __name__=="__main__": unittest.main()
