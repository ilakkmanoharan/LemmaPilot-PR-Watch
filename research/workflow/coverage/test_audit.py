import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from audit import audit, check_objective, check_private_map, load_routing, read_registers

NOW="2026-12-30T00:00:00Z"
class CoverageTests(unittest.TestCase):
    def setUp(self):
        self.cfg,self.repos,self.venues=load_routing()
        self.lid="T-demo.A01.Q01.L01"
        self.rid=self.lid+".R01";self.hid=self.rid+".H01";self.pid=self.hid+".P01"
    def test_all_routes(self):
        self.assertEqual(len(self.repos),38)
        self.assertEqual(len(self.venues),50)
        for topic in ("yang_mills","collatz","spacetime","quantum","universe","sat_complexity","formalization","benchmarks","lemmapilot"):
            self.assertIn(topic,self.cfg["topics"])
        self.assertNotIn("ccchallenge",self.cfg["topics"]["yang_mills"]["venues"])
        self.assertIn("ccchallenge",self.cfg["topics"]["collatz"]["venues"])
    def test_public_private_separation(self):
        self.assertEqual(sum(r["visibility"]=="private" for r in self.repos.values()),21)
        self.assertTrue(all("repository" not in r for r in self.repos.values() if r["visibility"]=="private"))
    def test_incomplete_scan_never_empty_success(self):
        out=audit(self.packet(),self.cfg,self.repos,self.venues)
        self.assertIn("discovery_incomplete",{g["code"] for g in out["gaps"]})
        self.assertIn("objective_inventory_empty",{g["code"] for g in out["gaps"]})
    def packet(self):
        return {"schema":"lemmapilot.coverage-observation.v1","classification":"public-safe","observed_at":NOW,
                "scans":[],"units":[],"objectives":[],"deliveries":[]}
    def unit(self,pid=None,kind="lemma",parent=None):
        return {"id":pid or self.lid,"kind":kind,"parent_id":parent,"topic":"yang_mills","classification":"public-safe",
                "artifact_sha256":"a"*64,"proof_status":"open"}
    def case(self, target, receipt=None, decision="eligible"):
        p=self.packet();p["units"]=[self.unit()]
        p["deliveries"]=[{"unit_id":self.lid,"target":target,"decision":decision,"receipt":receipt or {}}]
        return p
    def receipt(self,**extra):
        return {"readback":True,"artifact_sha256":"a"*64,"checked_at":NOW,"url":"https://example.invalid/receipt",**extra}
    def codes(self,p):return {g["code"] for g in audit(p,self.cfg,self.repos,self.venues)["gaps"]}
    def test_missing_delivery(self): self.assertIn("missing_or_stale_receipt",self.codes(self.case("scilayer")))
    def test_stale_artifact(self): self.assertIn("missing_or_stale_receipt",self.codes(self.case("scilayer",self.receipt(artifact_sha256="b"*64,status="published",record_id="x"))))
    def test_peer_review_not_preprint(self): self.assertIn("invalid_venue_receipt",self.codes(self.case("scilayer",self.receipt(status="accepted",record_id="x"))))
    def test_index_not_publication(self): self.assertIn("invalid_venue_receipt",self.codes(self.case("orcid",self.receipt(status="published",record_id="x"))))
    def test_fork_not_official(self):
        self.assertIn("fork_not_official",self.codes(self.case("lefttosolve",self.receipt(status="submitted",record_id="x",url="https://github.com/ilakkmanoharan/open-math-agents/pull/1"))))
    def test_draft_not_delivered(self):
        self.assertIn("non_draft_pr_unconfirmed",self.codes(self.case("yang_mills-1",self.receipt(draft=True,pr_number=1,commit_sha="b"*40,head_sha="c"*40,pr_state="open"))))
    def test_closed_unmerged(self):
        self.assertIn("closed_without_merge",self.codes(self.case("yang_mills-1",self.receipt(draft=False,pr_number=1,commit_sha="b"*40,head_sha="c"*40,pr_state="closed_unmerged"))))
    def test_private_receipt_is_not_public_url(self): self.assertIn("private_delivery_unconfirmed",self.codes(self.case("ecosystem-1",self.receipt())))
    def test_blocked_is_not_pass(self): self.assertIn("blocked_delivery",self.codes(self.case("zenodo",decision="blocked")))
    def test_verified_needs_checker(self):
        p=self.case("zenodo");p["units"][0]["proof_status"]="verified"
        self.assertIn("verification_unconfirmed",self.codes(p))
    def test_duplicate_delivery(self):
        p=self.case("zenodo");p["deliveries"]*=2
        with self.assertRaises(ValueError): self.codes(p)
    def test_history_missing(self):
        out=audit(self.packet(),self.cfg,self.repos,self.venues,{"pr_keys":["example/repo#1"],"venue_keys":["venue:1"]})
        self.assertTrue({"pr_unreconciled","venue_record_unreconciled"}<={g["code"] for g in out["gaps"]})
    def test_reduction_must_have_hypothesis(self):
        p=self.packet();p["units"]=[self.unit(),self.unit(self.rid,"reduction",self.lid)]
        p["objectives"]=[{"id":self.lid,"unit_ids":[self.lid,self.rid],"decomposition_readback":True}]
        self.assertIn("reduction_without_hypothesis",self.codes(p))
    def test_verified_hypothesis_without_proof(self):
        p=self.packet();p["units"]=[self.unit(),self.unit(self.rid,"reduction",self.lid),self.unit(self.hid,"hypothesis",self.rid)]
        p["units"][-1]["proof_status"]="verified";p["objectives"]=[{"id":self.lid,"unit_ids":[self.lid,self.rid,self.hid],"decomposition_readback":True}]
        self.assertIn("verified_hypothesis_without_proof",self.codes(p))
    def test_batch_missing_component_heads(self):
        p=self.packet();p["units"]=[self.unit(),self.unit(self.rid,"reduction",self.lid)]
        p["objectives"]=[{"id":self.lid,"unit_ids":[self.lid,self.rid],"decomposition_readback":True}]
        p["deliveries"]=[{"unit_id":i,"target":"yang_mills-1","decision":"eligible","receipt":self.receipt(draft=False,pr_number=1,commit_sha="b"*40,head_sha="c"*40,pr_state="open")} for i in [self.lid,self.rid]]
        self.assertIn("batch_integration_unconfirmed",self.codes(p))
    def test_positive_packet_with_explicit_dispositions(self):
        p=self.packet();p["units"]=[self.unit(),self.unit(self.rid,"reduction",self.lid),self.unit(self.hid,"hypothesis",self.rid)];p["objective_discovery_complete"]=True
        p["objectives"]=[{"id":self.lid,"unit_ids":[self.lid,self.rid,self.hid],"decomposition_readback":True}]
        for target in list(self.repos)+list(self.venues):
            p["scans"].append({"target":target,"complete":True,"pagination_exhausted":True,"checked_at":NOW,
                               "states":["open","closed","merged","draft"] if target in self.repos else []})
        for uid in [self.lid,self.rid,self.hid]:
          for target in self.cfg["topics"]["yang_mills"]["repositories"]+self.cfg["topics"]["yang_mills"]["venues"]:
            d={"unit_id":uid,"target":target,"decision":"not_applicable","reason":"synthetic independent eligibility fixture","checked_at":NOW}
            if target in {"ecosystem-1","ecosystem-2","ecosystem-5"}:
                d.update(decision="eligible",private_readback_confirmed=True)
            elif target=="ecosystem-4":
                d.update(decision="eligible",receipt=self.receipt(commit_sha="b"*40,url="https://github.com/ilakkmanoharan/LemmaPilot-PR-Watch/commit/"+"b"*40))
            p["deliveries"].append(d)
        out=audit(p,self.cfg,self.repos,self.venues)
        self.assertEqual(out["status"],"observed_coverage_complete")
    def test_competing_submissions_if_either_venue_exclusive(self):
        for a,b in ((True,False),(False,True),(True,True)):
            with self.subTest(jmp=a,cmp=b):
                p=self.case("jmp",self.receipt(status="under_review",record_id="j",exclusive=a))
                p["deliveries"].append({"unit_id":self.lid,"target":"cmp","decision":"eligible",
                    "receipt":self.receipt(status="submitted",record_id="c",exclusive=b)})
                self.assertIn("competing_exclusive_submissions",self.codes(p))
    def test_nonexclusive_or_inactive_submissions_not_conflicts(self):
        for a,b,status in ((False,False,"submitted"),(True,False,"withdrawn")):
            with self.subTest(a=a,b=b,status=status):
                p=self.case("jmp",self.receipt(status="under_review",record_id="j",exclusive=a))
                p["deliveries"].append({"unit_id":self.lid,"target":"cmp","decision":"eligible",
                    "receipt":self.receipt(status=status,record_id="c",exclusive=b)})
                self.assertNotIn("competing_exclusive_submissions",self.codes(p))
    def test_unknown_exclusivity_cannot_clear_parallel_active_reviews(self):
        p=self.case("jmp",self.receipt(status="under_review",record_id="j",exclusive=False))
        p["deliveries"].append({"unit_id":self.lid,"target":"cmp","decision":"eligible",
            "receipt":self.receipt(status="submitted",record_id="c")})
        self.assertIn("exclusivity_policy_unconfirmed",self.codes(p))
    def test_public_pr_receipt_destination_and_number(self):
        good="https://github.com/ilakkmanoharan/YangMillsResearch/pull/123"
        cases=[
            ("https://github.com/ilakkmanoharan/collatz-finite-odd-window/pull/123",123),
            ("https://github.com/ilakkmanoharan/YangMillsResearch/pull/124",123),
            ("https://github.com.evil.invalid/ilakkmanoharan/YangMillsResearch/pull/123",123),
            ("https://github.com/ilakkmanoharan/YangMillsResearch/issues/123",123),
            ("https://github.com/ilakkmanoharan/YangMillsResearch/pull/123/files",123),
            ("https://github.com/ilakkmanoharan/YangMillsResearch/pull/123?x=1",123),
            ("https://github.com/ilakkmanoharan/YangMillsResearch/pull/123#discussion",123),
            ("https://github.com:443/ilakkmanoharan/YangMillsResearch/pull/123",123),
            ("https://github.com/ilakkmanoharan/YangMillsResearch/pull/1",True),
        ]
        for url,num in cases:
            with self.subTest(url=url,num=num):
                p=self.case("yang_mills-1",self.receipt(url=url,draft=False,pr_number=num,
                    commit_sha="b"*40,head_sha="c"*40,pr_state="open"))
                self.assertIn("repository_destination_mismatch",self.codes(p))
        p=self.case("yang_mills-1",self.receipt(url=good,draft=False,pr_number=123,
            commit_sha="b"*40,head_sha="c"*40,pr_state="open"))
        self.assertNotIn("repository_destination_mismatch",self.codes(p))
    def test_public_commit_only_receipt_binding(self):
        good="https://github.com/ilakkmanoharan/LemmaPilot-PR-Watch/commit/"+"b"*40
        for url in (good.replace("LemmaPilot-PR-Watch","YangMillsResearch"),
                    good[:-40]+"c"*40,good.replace("/commit/","/tree/")):
            with self.subTest(url=url):
                p=self.case("ecosystem-4",self.receipt(url=url,commit_sha="b"*40))
                self.assertIn("repository_destination_mismatch",self.codes(p))
        self.assertNotIn("repository_destination_mismatch",self.codes(
            self.case("ecosystem-4",self.receipt(url=good,commit_sha="b"*40))))
    def test_conflicting_doi(self):
        p=self.case("zenodo",self.receipt(status="registered",record_id="z",canonical_doi="10.1/a"))
        p["deliveries"].append({"unit_id":self.lid,"target":"figshare","decision":"eligible","receipt":self.receipt(status="registered",record_id="f",canonical_doi="10.1/b")})
        self.assertIn("conflicting_canonical_doi",self.codes(p))
    def test_restricted_benchmark_block(self):
        p=self.case("benchmarks-2");p["units"][0]["topic"]="benchmarks"
        self.assertIn("restricted_target_delivery_prohibited",self.codes(p))
    def test_ten_reductions_thirty_hypotheses_and_proofs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            def artifact(name,body):
                (root/name).write_bytes(body)
                return {"path":name,"sha256":hashlib.sha256(body).hexdigest()}
            def paper(cid,status=None,**context):
                return {"id":cid,"source":artifact(cid+".md",b"synthetic fixture"),"pdf":artifact(cid+".pdf",b"%PDF-1.4\nfixture"),"reviewed":True,
                        "context":{"title":"Fixture","conjecture":"Fixture","research_area":"Test","lemma":"Test","claim_scope":"Synthetic", "lemma_id":self.lid,"component_id":cid,"status":status,**context}}
            m={"schema":"lemmapilot.lemma-batch.v2","theory_id":"T-demo","area_id":"A01","question_id":"Q01","lemma_id":self.lid,
               "lemma_statement":"Synthetic","classification":"public-safe","decomposition_review":{"smallest_meaningful":True,"reviewer":"fixture","checked_at":NOW},"parent_paper":paper(self.lid),"components":[]}
            for i in range(1,11):
                r=self.lid+f".R{i:02d}"
                m["components"].append({"id":r,"kind":"reduction","parent_id":self.lid,"statement":"reduce","status":"open","paper":paper(r,"open",reduction_id=r)})
                for j in range(1,4):
                    h=r+f".H{j:02d}";p=h+".P01"
                    m["components"].append({"id":h,"kind":"hypothesis","parent_id":r,"statement":"example","status":"verified","paper":paper(h,"verified",reduction_id=r,hypothesis_id=h)})
                    src=artifact(p+".lean",b"synthetic fixture, not Lean proof")
                    receipt={"source_sha256":src["sha256"],"statement_sha256":hashlib.sha256(b"example").hexdigest(),"verdict":"pass","statement_match":True,"axiom_policy_pass":True,"declaration":"example","toolchain":"leanprover/lean4:v4.19.0","checked_at":NOW,"checker_url":"https://example.invalid/check","head_sha":"a"*40}
                    m["components"].append({"id":p,"kind":"proof","parent_id":h,"statement":"example","status":"verified","paper":paper(p,"verified",reduction_id=r,hypothesis_id=h,proof_id=p),"lean_source":src,"verification":receipt})
            out=check_objective(m,root)
            self.assertEqual(len(out["components"]),70)
            self.assertEqual(len({c["paper_id"] for c in out["components"]}|{out["batch"]["paper_id"]}),71)
            self.assertFalse(out["batch"]["draft"])
            self.assertEqual(out["open_obligations"],[])
            self.assertTrue(all(not c["draft"] for c in out["components"]))
    def test_actual_registers(self):
        root=Path(__file__).resolve().parents[3]
        if not (root/"PUBLIC_PR_REGISTER.tsv").exists():self.skipTest("registers absent")
        b=read_registers(root);self.assertEqual(b["duplicate_pr_rows"],0);self.assertEqual(b["duplicate_venue_rows"],0)
        self.assertGreaterEqual(b["pr_rows"],846);self.assertGreaterEqual(b["venue_rows"],249)
    def test_objective_and_open_reason(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            def artifact(name,body):
                (root/name).write_bytes(body)
                return {"path":name,"sha256":hashlib.sha256(body).hexdigest()}
            def paper(cid,status=None,**context):
                return {"id":cid,"source":artifact(cid+".md",b"synthetic fixture"),"pdf":artifact(cid+".pdf",b"%PDF-1.4\nfixture"),"reviewed":True,
                        "context":{"title":"Fixture","conjecture":"Fixture","research_area":"Test","lemma":"Test","claim_scope":"Synthetic", "lemma_id":self.lid,"component_id":cid,"status":status,**context}}
            m={"schema":"lemmapilot.lemma-batch.v2","theory_id":"T-demo","area_id":"A01","question_id":"Q01","lemma_id":self.lid,
               "lemma_statement":"Example","classification":"public-safe","decomposition_review":{"smallest_meaningful":True,"reviewer":"fixture","checked_at":NOW},
               "parent_paper":paper(self.lid),"components":[
                   {"id":self.rid,"kind":"reduction","parent_id":self.lid,"statement":"reduce","status":"open","paper":paper(self.rid,"open",reduction_id=self.rid)},
                   {"id":self.hid,"kind":"hypothesis","parent_id":self.rid,"statement":"example","status":"open","open_reason":"unproved","next_action":"derive","paper":paper(self.hid,"open",reduction_id=self.rid,hypothesis_id=self.hid)}]}
            self.assertEqual(check_objective(m,root)["open_obligations"],[self.hid])
            invalid=copy.deepcopy(m);invalid["components"][1].pop("next_action")
            with self.assertRaisesRegex(ValueError,"unexplained open"):check_objective(invalid,root)
            invalid=copy.deepcopy(m);invalid["components"][0]["paper"]["context"].pop("conjecture")
            with self.assertRaisesRegex(ValueError,"missing manuscript context"):check_objective(invalid,root)
            invalid=copy.deepcopy(m);invalid["decomposition_review"]={}
            with self.assertRaisesRegex(ValueError,"atomicity"):check_objective(invalid,root)
if __name__=="__main__":unittest.main()
