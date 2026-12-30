import copy
import unittest
from engine import GATES, GENESIS, POINTS, registry, replay, seal

NOW = "2026-12-30T18:00:00Z"
A, B, C = "a"*64, "b"*64, "c"*64
ROUTING = {"venues":[{"id":"zenodo","kind":"archive"},{"id":"scilayer","kind":"preprint"},
                     {"id":"mathlib","kind":"formal","official_repository":"leanprover-community/mathlib4"},
                     {"id":"jar","kind":"journal"},{"id":"cmp","kind":"journal"},
                     {"id":"scholar","kind":"index"}]}
REG=registry(ROUTING)
def observation(**kw):
    return dict(readback=True,independent=True,observer="reviewer",
                evidence_url="https://example.org/record",checked_at=NOW,occurred_at=NOW,**kw)
def gates(**kw):
    d={k:True for k in GATES}
    d.update(policy_url="https://example.org/policy",policy_checked_at=NOW,
             reviewer="reviewer",exclusive=False,new_destination_history_confirmed=True)
    d.update(kw)
    return d
def base(kind,id,**kw):
    d={"type":kind,"event_id":id,"at":NOW,"agent":"agent-1"}
    d.update(kw)
    return d
def work(id="w1",claim="claim-1",artifact=A,historical=False,group="group-a",eid="w-event"):
    return base("register",eid,work_id=id,claim_key=claim,artifact_sha256=artifact,
                historical=historical,manuscript_group=group,focus="A focused theorem",
                contribution="A reviewed extension of an existing argument",
                sources=[{"url":"https://example.org/original","sha256":"d"*64}],
                review=observation(**{k:True for k in ("owner_authored","source_verified",
                    "scope_accurate","substantive_distinctness","history_reconciled","public_release_approved",
                    "no_unsupported_novelty_claim","derived_from_existing_work","not_cosmetic_split")}))
def delivery(target="zenodo",eid="d-event",wid="w1",artifact=A,historical=False,status="submitted",record="record-1",**kw):
    o=observation(owner_authored=True,artifact_sha256=artifact,status=status,record_id=record)
    if target in {"mathlib","leanprover-community/mathlib4"}:
        o.update(evidence_url="https://github.com/leanprover-community/mathlib4/pull/42",
                 record_id="42",draft=False,head_sha="a"*40)
    d=base("delivery",eid,work_id=wid,target=target,historical=historical,gates=gates(),receipt=o)
    d.update(kw)
    return d
def adapt(eid="a-event",before=A,after=B):
    return base("adapt",eid,work_id="w1",target="zenodo",before_sha256=before,
                artifact_sha256=after,change_summary="Meet required manuscript format",
                policy_url="https://example.org/policy",
                review=observation(scope_preserved=True,venue_requirement_matched=True,reverified_if_changed=True))
def chain(*events):
    rows=[]; prev=GENESIS
    for e in events:
        event=seal(e,prev); rows.append(event);prev=event["hash"]
    return rows
def score(*events):
    return replay(chain(*events),REG)
class Tests(unittest.TestCase):
    def test_focused_paper(self):
        self.assertEqual(score(work()).summary()["points"],20)
    def test_historical_zero(self):
        self.assertEqual(score(work(historical=True),delivery(historical=True)).summary()["points"],0)
    def test_new_external(self):
        self.assertEqual(score(work(),delivery("mathlib")).summary()["points"],85)
    def test_new_venue_per_work(self):
        s=score(work(),delivery(),delivery("scilayer","other"))
        self.assertEqual(s.summary()["points"],110)
    def test_no_first_bonus_if_unconfirmed(self):
        self.assertEqual(score(work(),delivery(gates=gates(new_destination_history_confirmed=False))).summary()["points"],50)
    def test_adapt_bonus_only_on_delivery(self):
        self.assertEqual(score(work(),adapt()).summary()["points"],20)
        self.assertEqual(score(work(),adapt(),delivery(artifact=B)).summary()["points"],70)
    def test_same_destination_reformat_no_reward(self):
        with self.assertRaises(ValueError):
            score(work(),delivery(),adapt(),delivery(eid="again",artifact=B))
    def test_duplicate_claim(self):
        with self.assertRaises(ValueError):
            score(work(),work("w2","claim-1",B,eid="w2-event"))
    def test_duplicate_artifact(self):
        with self.assertRaises(ValueError):
            score(work(),work("w2","claim-2",A,eid="w2-event"))
    def test_duplicate_alias(self):
        with self.assertRaises(ValueError):
            score(work(),delivery("mathlib"),delivery("leanprover-community/mathlib4","again"))
    def test_fork_receipt(self):
        d=delivery("mathlib");d["receipt"]["evidence_url"]="https://github.com/ilakkmanoharan/mathlib4/pull/42"
        with self.assertRaises(ValueError): score(work(),d)
    def test_draft(self):
        d=delivery("mathlib");d["receipt"]["draft"]=True
        with self.assertRaises(ValueError): score(work(),d)
    def test_stale_artifact(self):
        with self.assertRaises(ValueError): score(work(),adapt(),delivery())
    def test_missing_readback(self):
        d=delivery();d["receipt"]["readback"]=False
        with self.assertRaises(ValueError): score(work(),d)
    def test_no_index_credit(self):
        with self.assertRaises(ValueError): score(work(),delivery("scholar"))
    def test_failed_gate(self):
        with self.assertRaises(ValueError): score(work(),delivery(gates=gates(cost_zero=False)))
    def test_exclusive(self):
        with self.assertRaises(ValueError):
            score(work(),delivery("jar",gates=gates(exclusive=True)),
                  work("w2","claim-2",B,eid="w2-event"),
                  delivery("cmp","d2","w2",B))
    def test_receipt_reuse(self):
        with self.assertRaises(ValueError):
            score(work(),delivery(),work("w2","claim-2",B,eid="w2-event"),
                  delivery(eid="d2",wid="w2",artifact=B))
    def test_first_bonus_only_once(self):
        self.assertEqual(score(work(),delivery(),work("w2","claim-2",B,eid="w2-event"),
                              delivery(eid="d2",wid="w2",artifact=B,record="r2")).summary()["points"],115)
    def test_historical_no_bonus(self):
        self.assertEqual(score(work(historical=True),delivery(historical=True),
              work("w2","claim-2",B,eid="w2-event"),delivery(eid="d2",wid="w2",artifact=B,record="r2")).summary()["points"],50)
    def test_new_disposition(self):
        d=delivery("mathlib")
        p=copy.deepcopy(d["receipt"]);p["status"]="merged"
        event=base("disposition","m1",work_id="w1",target="mathlib",receipt=p)
        self.assertEqual(score(work(),d,event).summary()["points"],165)
        with self.assertRaises(ValueError): score(work(),d,event,dict(event,event_id="m2"))
    def test_revocation(self):
        d=delivery("mathlib")
        p=dict(d["receipt"],status="merged")
        event=base("disposition","m1",work_id="w1",target="mathlib",receipt=p)
        rev=base("revoke","r1",invalid_event_id="d-event",reason="Receipt invalidated",
                 review=observation(invalid_or_policy_violation=True))
        self.assertEqual(score(work(),d,event,rev).summary()["points"],20)
    def test_initial_claim_revocation(self):
        rev=base("revoke","r1",invalid_event_id="w-event",reason="Claim duplicated",
                 review=observation(invalid_or_policy_violation=True))
        self.assertEqual(score(work(),delivery(),rev).summary()["points"],0)
    def test_tamper(self):
        rows=chain(work());rows[0]["focus"]="changed"
        with self.assertRaises(ValueError):replay(rows,REG)
    def test_old_receipt_not_new(self):
        d=delivery();d["receipt"]["occurred_at"]="2026-12-29T18:00:00Z"
        with self.assertRaises(ValueError):score(work(),d)
    def test_future_receipt(self):
        d=delivery();d["receipt"]["checked_at"]="2026-12-31T00:00:00Z"
        with self.assertRaises(ValueError):score(work(),d)
    def test_plan_p0_before_points(self):
        def c(dest,priority,**kw):
            row=dict(work_id="w1",target=dest,decision="eligible",gates=gates(),priority=priority,effort="small")
            row.update(kw);return row
        p=score(work()).plan([c("mathlib","routine"),c("zenodo","P0"),
                              c("scilayer","routine",gates=gates(cost_zero=False)),c("scholar","P0")])
        self.assertEqual([r["target"] for r in p["eligible"]],["zenodo","mathlib"])
        self.assertEqual(len(p["blocked"]),2)
    def test_focused_pr_and_repeat(self):
        o=observation(owner_authored=True,exact_head_verified=True,substantive=True,draft=False,head_sha="a"*40)
        o["evidence_url"]="https://github.com/ilakkmanoharan/topic/pull/2"
        p=base("focused_pr","p1",work_id="w1",artifact_sha256=A,historical=False,review=o)
        self.assertEqual(score(work(),p).summary()["points"],35)
        with self.assertRaises(ValueError):score(work(),p,dict(p,event_id="p2"))
    def test_reviewed_new_repo(self):
        extension={"id":"new-repo","kind":"external_repo","official_repository":"another/upstream",
                   "independent_destination":True,"policy_url":"https://example.org/policy",
                   "review":observation(approved=True)}
        reg=registry(ROUTING,[extension])
        self.assertIn("another/upstream",reg[1])
        with self.assertRaises(ValueError):registry(ROUTING,[dict(extension,independent_destination=False)])
    def test_no_cosmetic_reward(self):
        w=work();w["review"]["not_cosmetic_split"]=False
        with self.assertRaises(ValueError):score(w)
    def test_empty(self):
        self.assertEqual(score().summary()["points"],0)
if __name__=="__main__":
    unittest.main()
