"""Deterministic fail-closed PR Watch policy kernel (stdlib only).

The scheduled authorized worker supplies live observations and executes approved
actions; this program never sends, merges, publishes, or calls external APIs.
"""
from __future__ import annotations
import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import re
import sqlite3
from collections import Counter
from pathlib import Path

OWNER = "ilakkmanoharan"
AXIOMS = frozenset(("propext", "Classical.choice", "Quot.sound"))
SHA = re.compile(r"^[a-f0-9]{40,64}$")
STATES = {"open", "draft", "open-draft", "open-nondraft", "merged", "closed-unmerged",
          "closed-unknown", "unknown"}
PR_FIELDS = {"repo", "pr_number", "visibility", "title", "author", "status", "url"}
VENUE_FIELDS = {"venue", "stable_key", "public_link", "status"}
PUBLIC_KEYS = {"key", "kind", "status", "severity", "action", "reason_code", "evidence_url", "observed_utc"}

def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

def digest(obj):
    return hashlib.sha256(canonical(obj).encode()).hexdigest()

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")

def load_tsv(path, required):
    with open(path, encoding="utf-8", newline="") as f:
        r = csv.DictReader(f, delimiter="\t")
        if not required <= set(r.fieldnames or []):
            raise ValueError(f"missing required fields: {required}")
        for row in r:
            if None in row or any(v is None for v in row.values()):
                raise ValueError("invalid TSV row")
            yield row

def pr_key(repo, number):
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo) or int(number) <= 0:
        raise ValueError("invalid PR identity")
    return f"github:{repo.lower()}#{int(number)}"

def normalize_pr(row):
    key = pr_key(row["repo"], row["pr_number"])
    if row["author"].lower() != OWNER:
        raise ValueError("non-owner record in author inventory")
    visibility = row["visibility"].lower()
    if visibility not in {"public", "private", "unknown", "internal"}:
        raise ValueError("invalid visibility")
    s = row["status"].lower().replace("_", "-")
    if s not in STATES:
        s = "unknown"
    if s == "merged" and not row.get("merged_utc"):
        s = "closed-unknown"
    return {"key": key, "kind": "pr", "visibility": visibility, "status": s,
            "head": row.get("head_sha") or None, "row": row}

def normalize_venue(row):
    if not row["stable_key"] or not row["venue"]:
        raise ValueError("missing venue identity")
    return {"key": "venue:" + row["stable_key"], "kind": "venue",
            "visibility": "public", "status": "indexed-unverified", "row": row}

def inventory(pr_path, venue_path):
    records = {}
    for record in (normalize_pr(r) for r in load_tsv(pr_path, PR_FIELDS)):
        if record["key"] in records:
            raise ValueError("duplicate " + record["key"])
        records[record["key"]] = record
    for record in (normalize_venue(r) for r in load_tsv(venue_path, VENUE_FIELDS)):
        if record["key"] in records:
            raise ValueError("duplicate " + record["key"])
        records[record["key"]] = record
    return records

def exact_verification(o):
    """Explicit attestation from an approved live adapter, never inferred from green CI."""
    v = o.get("verification") or {}
    source = v.get("source_sha256", "")
    stmt = v.get("statement_sha256", "")
    head = o.get("head", "")
    head_ok = bool(SHA.fullmatch(head or "")) and v.get("head") == head
    return (head_ok and bool(re.fullmatch(r"[0-9a-f]{64}", source))
            and bool(re.fullmatch(r"[0-9a-f]{64}", stmt))
            and v.get("result") == "PASSED_EXACT"
            and v.get("axiom_audit_complete") is True
            and isinstance(v.get("axioms"), list) and set(v["axioms"]) <= AXIOMS
            and v.get("placeholder_free") is True
            and bool(v.get("checker_pin")) and v.get("checker_pin") == o.get("current_checker_pin")
            and bool(v.get("check_receipt")))

def official_key(o):
    t = o.get("target") or {}
    v = o.get("verification") or {}
    if not all((t.get("venue"), t.get("id"), v.get("statement_sha256"), v.get("source_sha256"))):
        return None
    return digest([t["venue"], t["id"], v["statement_sha256"], v["source_sha256"], "official"])

def decision(severity, action, reason):
    return {"severity": severity, "action": action, "reason_code": reason}

def proof_decision(o):
    t = o.get("target") or {}
    d = o.get("delivery") or {}
    if d.get("state") == "ATTEMPT_UNCERTAIN":
        return decision("P0", "reconcile_receipt_before_retry", "uncertain_delivery")
    if d.get("state") == "OFFICIAL_RECEIPT_CONFIRMED" and d.get("receipt_url") and d.get("readback") is True:
        if d.get("target_id") == t.get("id") and d.get("head") == o.get("head"):
            return decision("P1", "track_official_review", "receipt_confirmed")
        return decision("P0", "reconcile_receipt_before_retry", "receipt_mismatch")
    # Authoritative occupied target is a hard no-send even if source evidence is stale.
    if t.get("occupied") is True and t.get("occupancy_receipt"):
        return decision("P1", "track_attribution_no_duplicate", "occupied_target")
    if not exact_verification(o):
        return decision("P1", "verify_exact_source_and_current_checker", "missing_or_stale_exact_verdict")
    if not o.get("release_authorized") or not o.get("public_safe"):
        return decision("P1", "private_release_review", "release_not_authorized")
    if not (o.get("archive_url") and o.get("archive_readback") is True):
        return decision("P0", "archive_public_safe_evidence", "missing_public_archive_receipt")
    if t.get("occupied") is True:
        return decision("P1", "track_attribution_no_duplicate", "occupied_target")
    if t.get("registered") is not True:
        return decision("P1", "resolve_exact_registered_target", "registration_unconfirmed")
    gates = ("policy_permitted", "distinct", "lease_ok", "permissions_ok", "no_pending_rejection")
    if any(t.get(g) is not True for g in gates) or t.get("occupied") is not False:
        return decision("P0", "record_blocker_and_alert_owner", "eligibility_not_confirmed")
    if not official_key(o):
        return decision("P0", "record_blocker_and_alert_owner", "identity_incomplete")
    return decision("P0", "submit_same_run_and_readback", "eligible_verified_unsent")

def pr_decision(o):
    if o.get("state") == "merged" and o.get("merged_at") and o.get("merge_receipt"):
        return decision("P3", "reconcile_credit_and_preserve", "confirmed_merge")
    if o.get("state") == "closed":
        return decision("P1", "inspect_reason_and_successor", "closed_not_confirmed_merged")
    if o.get("registered_disposition"):
        return decision("P2", "preserve_registration_and_confirm_closure", "registered_not_proof")
    if o.get("official_blocker") is True:
        return decision("P0", "record_blocker_and_alert_owner", "official_delivery_blocker")
    if o.get("review_request_unanswered") is True:
        return decision("P1", "address_review_verify_same_head", "unanswered_review")
    if o.get("ci") in {"failed", "cancelled", "timed_out", "stale"}:
        return decision("P1", "classify_and_repair_current_head", "check_failure")
    if o.get("draft") is True:
        if o.get("ready_to_review_authorized") is True and o.get("checks_complete") is True and o.get("required_checks_pass") is True and o.get("review_scope_ok") is True and SHA.fullmatch(o.get("head") or "") and o.get("checks_head")==o.get("head"):
            return decision("P1", "mark_ready_and_readback", "verified_draft_ready")
        return decision("P1", "inspect_draft_readiness", "draft_gates_unknown")
    if o.get("official_checker_accepted") is True and not o.get("owner_controlled"):
        return decision("P1", "track_upstream_decision", "accepted_not_merged")
    gates = (o.get("owner_controlled") is True, o.get("merge_authorized") is True,
             o.get("checks_complete") is True, o.get("required_checks_pass") is True,
             o.get("approvals_satisfied") is True, o.get("branch_rules_allow") is True,
             o.get("mergeable") is True, bool(SHA.fullmatch(o.get("head") or "")), o.get("checks_head")==o.get("head"),
             o.get("review_scope_ok") is True, o.get("draft") is False)
    if all(gates):
        return decision("P1", "merge_owner_pr_and_readback", "all_merge_gates")
    return decision("P2", "inspect_exact_head_ci_review", "individual_checks_incomplete")

def venue_decision(o):
    if o.get("delivery_uncertain"):
        return decision("P0", "reconcile_receipt_before_retry", "uncertain_venue_delivery")
    if o.get("record_id") and o.get("version") and o.get("receipt_url") and o.get("readback") is True:
        return decision("P2", "reconcile_publication_peer_review_indexing", "venue_receipt_observed")
    return decision("P2", "check_venue_receipt_version", "indexed_link_not_receipt")

def classify(o):
    return {"proof": proof_decision, "pr": pr_decision, "venue": venue_decision}[o["kind"]](o)

class Ledger:
    """Single-host transactional event/outbox. Repository workers use CAS on durable Git refs;
    local SQLite is an optional replay/test adapter, not a cross-host lock."""
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute("PRAGMA busy_timeout=5000")
        self.db.executescript("""
        create table if not exists events (seq integer primary key, event_id text unique not null,
          entity text not null, at text not null, payload text not null, prev_hash text not null, hash text unique not null);
        create table if not exists outbox (ikey text primary key, state text not null, receipt text, updated text not null);
        create table if not exists notifications (fingerprint text primary key, sent_at text not null, receipt text not null);
        """)
    def append(self, entity, payload, at=None):
        data = canonical(payload); event_id = digest([entity,payload]); at=at or now()
        self.db.execute("BEGIN IMMEDIATE")
        try:
            existing=self.db.execute("select hash from events where event_id=?", (event_id,)).fetchone()
            if existing:
                self.db.commit(); return existing[0]
            last=self.db.execute("select hash from events order by seq desc limit 1").fetchone()
            prev=last[0] if last else "GENESIS"
            h=digest([event_id,entity,at,data,prev])
            self.db.execute("insert into events(event_id,entity,at,payload,prev_hash,hash) values (?,?,?,?,?,?)",
                            (event_id,entity,at,data,prev,h))
            self.db.commit(); return h
        except Exception:
            self.db.rollback(); raise
    def verify(self):
        prev="GENESIS"
        for event_id,entity,at,payload,prior,h in self.db.execute("select event_id,entity,at,payload,prev_hash,hash from events order by seq"):
            if prior!=prev or h!=digest([event_id,entity,at,payload,prior]): return False
            prev=h
        return True
    def reserve(self, key):
        if not key: raise ValueError("key required")
        with self.db:
            cur=self.db.execute("insert or ignore into outbox values (?, 'RESERVED', null, ?)",(key,now()))
            return cur.rowcount==1
    def settle(self, key, state, receipt=None, readback=False):
        if state not in {"ATTEMPT_UNCERTAIN","OFFICIAL_RECEIPT_CONFIRMED","BLOCKED"}:
            raise ValueError("bad outbox state")
        if state=="OFFICIAL_RECEIPT_CONFIRMED" and not (receipt and readback):
            raise ValueError("no confirmed readback")
        with self.db:
            cur=self.db.execute("update outbox set state=?,receipt=?,updated=? where ikey=? and state!='OFFICIAL_RECEIPT_CONFIRMED'",
                                (state,receipt,now(),key))
            if not cur.rowcount: raise ValueError("missing reservation or immutable confirmed receipt")
    def notification_due(self, fingerprint, utc, delay_hours=24):
        row=self.db.execute("select sent_at from notifications where fingerprint=?",(fingerprint,)).fetchone()
        return not row or (dt.datetime.fromisoformat(utc)-dt.datetime.fromisoformat(row[0])).total_seconds() >= delay_hours*3600
    def record_notification(self, fingerprint, utc, receipt):
        if not receipt: raise ValueError("no notification receipt")
        with self.db:
            self.db.execute("insert into notifications values (?,?,?) on conflict(fingerprint) do update set sent_at=excluded.sent_at,receipt=excluded.receipt",(fingerprint,utc,receipt))

def public_projection(o, d):
    if o.get("visibility")!="public" or o.get("public_safe") is not True:
        return None
    result={"key":o["key"],"kind":o["kind"],"status":o.get("state","unknown"),**d}
    # No raw payload, title/body, private URL or owner contact copied automatically.
    return result

def audit(prs, venues, observations):
    records=inventory(prs,venues)
    obs={}; duplicate=[]
    for o in observations:
        if o["key"] in obs: duplicate.append(o["key"])
        obs[o["key"]]=o
    if duplicate: raise ValueError("duplicate observations")
    queue=[]; counts=Counter(); visibility=Counter()
    for key,r in records.items():
        counts[r["kind"]+":"+r["status"]]+=1; visibility[r["visibility"]]+=1
        o=obs.get(key)
        if not o:
            if r["kind"]=="venue":
                d=venue_decision(r)
            elif r["status"]=="merged":
                d=decision("P2","verify_historical_merge_and_credit","historical_metadata_only")
            elif r["status"]=="closed-unmerged":
                d=decision("P1","inspect_reason_and_successor","historical_closed_unmerged")
            elif r["status"] in {"draft","open-draft"}:
                d=decision("P1","inspect_draft_readiness","historical_draft")
            else:
                d=decision("P2","inspect_exact_head_ci_review","historical_metadata_only")
        else:
            d=classify(o)
        queue.append({"key":key,"kind":r["kind"],"visibility":r["visibility"],**d})
    for key,o in obs.items():
        if key not in records:
            queue.append({"key":key,"kind":o["kind"],"visibility":o.get("visibility","unknown"),**classify(o)})
    queue.sort(key=lambda q:(q["severity"],q["key"]))
    return {"inventory_count":len(records),"inventory_by_state":dict(counts),
            "visibility_counts":dict(visibility),"observations_count":len(obs),
            "unobserved_inventory":sum(k not in obs for k in records),
            "coverage":"PARTIAL" if any(k not in obs for k in records) else "OBSERVED_SCOPE_ONLY",
            "queue_counts":dict(Counter(q["severity"] for q in queue)),"queue":queue}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--prs",required=True);p.add_argument("--venues",required=True)
    p.add_argument("--observations",required=True);p.add_argument("--output",required=True)
    p.add_argument("--public-only",action="store_true")
    args=p.parse_args()
    with open(args.observations,encoding="utf8") as f:
        result=audit(args.prs,args.venues,json.load(f))
    if args.public_only:
        result["queue"]=[q for q in result["queue"] if q["visibility"]=="public"]
        # Recompute summaries from exclusively public inputs; reject accidental private feed.
        if any(k!="public" for k in result["visibility_counts"]):
            raise SystemExit("Refusing mixed-visibility input for public report")
    out=Path(args.output);out.parent.mkdir(parents=True,exist_ok=True)
    tmp=out.with_suffix(out.suffix+".tmp")
    tmp.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
    os.replace(tmp,out)

if __name__=="__main__": main()
