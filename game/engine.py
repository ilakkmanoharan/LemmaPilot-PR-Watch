"""LemmaPilot Outreach Quest: deterministic private-ledger scoring and planning.
No web, GitHub, paid API or submission actions. Trusted observations are required.
Python 3.10+, stdlib only.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
GENESIS = "0" * 64
HEX = re.compile(r"[0-9a-f]{64}")
ID = re.compile(r"[a-z0-9][a-z0-9._:/-]{0,180}")
EPOCH = datetime(2026, 12, 30, 0, 0, tzinfo=timezone.utc)
POINTS = {"focused_paper": 20, "focused_pr": 15, "adaptation": 5,
          "preprint": 30, "archive": 30, "formal": 50, "external_repo": 50,
          "journal": 40, "conference": 40, "new_destination": 15,
          "published": 25, "accepted": 60, "merged": 80}
DELIVERY_KINDS = {"preprint", "archive", "formal", "external_repo", "journal", "conference"}
PEER = {"journal", "conference"}
GATES = ("scope_fit", "public_release", "rights_and_authorship", "ai_disclosure",
         "novelty_and_history", "venue_rules", "verification_gate", "cost_zero",
         "rate_and_contact_limits", "single_writer_reservation", "no_duplicate_or_conflict")
PASS_STATES = {"submitted", "under_review", "published", "accepted", "merged"}
END_STATES = {"rejected", "withdrawn", "closed_unmerged"}
STATUS_BY_KIND = {
    "preprint": {"submitted", "published", "rejected", "withdrawn"},
    "archive": {"submitted", "published", "rejected", "withdrawn"},
    "journal": {"submitted", "under_review", "accepted", "published", "rejected", "withdrawn"},
    "conference": {"submitted", "under_review", "accepted", "published", "rejected", "withdrawn"},
    "formal": {"submitted", "under_review", "accepted", "merged", "rejected", "withdrawn", "closed_unmerged"},
    "external_repo": {"submitted", "under_review", "merged", "closed_unmerged", "withdrawn", "rejected"},
}
def require(ok, why):
    if not ok:
        raise ValueError(why)

def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False, allow_nan=False).encode()).hexdigest()

def has_text(x):
    return isinstance(x, str) and bool(x.strip())

def key(x):
    require(isinstance(x, str) and ID.fullmatch(x), "invalid canonical ID")
    return x

def sha(x):
    require(isinstance(x, str) and HEX.fullmatch(x), "invalid SHA256")
    return x

def url(x):
    require(isinstance(x,str), "missing evidence URL")
    p = urlsplit(x)
    require(p.scheme == "https" and p.hostname and not p.username and not p.password,
            "evidence must be HTTPS without credentials")
    return x

def moment(value):
    require(isinstance(value, str), "missing UTC timestamp")
    d = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(d.tzinfo is not None and d.utcoffset().total_seconds() == 0, "timestamp must be UTC")
    return d

def checked(o):
    require(o.get("readback") is True and o.get("independent") is True,
            "independent readback required")
    url(o.get("evidence_url"))
    moment(o.get("checked_at"))
    require(has_text(o.get("observer")), "missing observer")
    return o

def check_gates(o, planning=False):
    required = [g for g in GATES if not (planning and g == "single_writer_reservation")]
    require(all(o.get(g) is True for g in required), "one or more eligibility gates failed")
    url(o.get("policy_url"))
    moment(o.get("policy_checked_at"))
    require(has_text(o.get("reviewer")), "missing eligibility reviewer")
    require(o.get("exclusive") in (True, False) and type(o["exclusive"]) is bool,
            "exclusivity must be resolved")
    return o

def registry(routing, extensions=None):
    result, aliases = {}, {}
    def add(row):
        target = key(row["id"])
        kind = row["kind"]
        repo = row.get("official_repository")
        require(target not in aliases and target not in result, "duplicate destination")
        require(kind in DELIVERY_KINDS | {"index"}, "unsupported destination kind")
        if repo:
            repo = repo.lower()
            require(re.fullmatch(r"[a-z0-9_.-]+/[a-z0-9_.-]+", repo) and
                    not repo.startswith("ilakkmanoharan/"), "not an independent upstream")
            require(repo not in aliases and repo not in result, "duplicate upstream alias")
            aliases[repo] = target
        result[target] = dict(row, official_repository=repo)
        aliases[target] = target
    for row in routing["venues"]:
        add(row)
    for row in (extensions or []):
        checked(row["review"])
        require(row["review"].get("approved") is True, "extension not approved")
        url(row["policy_url"])
        require(row.get("independent_destination") is True, "not independent")
        require(row["kind"] != "external_repo" or row.get("official_repository"),
                "new external repository requires canonical upstream")
        add(row)
    return result, aliases

def resolve(name, reg):
    require(isinstance(name, str), "missing destination")
    canonical = reg[1].get(name.lower())
    require(canonical is not None, "unreviewed destination")
    return canonical, reg[0][canonical]

def live_time(e, observation):
    at = moment(e["at"])
    occurred = moment(observation.get("occurred_at"))
    observed = moment(observation["checked_at"])
    require(EPOCH <= occurred <= observed <= at and (at-observed).total_seconds() <= 86400,
            "historical, future or stale live evidence")

def pr_number(value):
    p = urlsplit(url(value))
    m = re.fullmatch(r"/([^/]+/[^/]+)/pull/([1-9][0-9]*)/?", p.path)
    require(p.hostname == "github.com" and m, "not an official PR URL")
    return m.group(1).lower(), m.group(2)

def receipt(row, target):
    checked(row)
    require(row.get("owner_authored") is True, "third-party receipt")
    require(row.get("status") in STATUS_BY_KIND[target["kind"]], "wrong status for destination")
    require(has_text(row.get("record_id")), "missing stable venue record ID")
    sha(row.get("artifact_sha256"))
    if target.get("official_repository"):
        repo, n = pr_number(row["evidence_url"])
        require(repo == target["official_repository"] and str(row["record_id"]) == n,
                "fork or wrong upstream receipt")
        require(row.get("draft") is False and re.fullmatch(r"[0-9a-f]{40}", row.get("head_sha", "")),
                "draft or unchecked PR head")
    return row

class Score:
    def __init__(self, reg):
        self.reg = reg
        self.works, self.claims, self.artifacts, self.prs = {}, {}, {}, {}
        self.deliveries, self.receipts, self.adaptations = {}, {}, {}
        self.known_destinations, self.awards, self.agents = set(), {}, Counter()
        self.revoked, self.event_ids = set(), set()
        self.event_meta = {}
        self.tip, self.last_at = GENESIS, None

    def award(self, e, category, points):
        award_key = (e["event_id"], category)
        require(award_key not in self.awards, "duplicate award")
        self.awards[award_key] = (e["agent"], points, category)

    def work(self, e):
        w = self.works.get(e.get("work_id"))
        require(w is not None and w["event_id"] not in self.revoked, "unknown or invalidated canonical work")
        return w

    def peer_conflict(self, w, dest, gates):
        if self.reg[0][dest]["kind"] not in PEER:
            return False
        for (wid, other), rec in self.deliveries.items():
            if other == dest or self.reg[0][other]["kind"] not in PEER:
                continue
            if self.works[wid]["manuscript_group"] != w["manuscript_group"]:
                continue
            if rec["status"] not in END_STATES and (rec["exclusive"] or gates["exclusive"]):
                return True
        return False

    def apply(self, e):
        eid = key(e["event_id"])
        require(eid not in self.event_ids, "duplicate event ID")
        require(e["prev_hash"] == self.tip and e["hash"] == digest({k:v for k,v in e.items() if k != "hash"}),
                "ledger hash mismatch")
        t = moment(e["at"])
        require(self.last_at is None or t >= self.last_at, "events out of order")
        key(e["agent"])
        kind = e["type"]
        if kind == "register":
            wid, claim = key(e["work_id"]), key(e["claim_key"])
            group = key(e["manuscript_group"])
            artifact = sha(e["artifact_sha256"])
            require(wid not in self.works and claim not in self.claims and artifact not in self.artifacts,
                    "duplicate work, equivalent claim or identical artifact")
            r = checked(e["review"])
            require(all(r.get(g) is True for g in ("owner_authored", "source_verified",
                    "scope_accurate", "substantive_distinctness", "history_reconciled",
                    "public_release_approved", "no_unsupported_novelty_claim")),
                    "work review incomplete")
            require(has_text(e.get("focus")) and has_text(e.get("contribution")), "missing focused contribution")
            require(isinstance(e["sources"],list) and bool(e["sources"]), "missing source lineage")
            for source in e["sources"]:
                url(source["url"]); sha(source["sha256"])
            historical = e.get("historical")
            require(type(historical) is bool, "history classification required")
            if not historical:
                live_time(e, r)
            if not historical:
                require(r.get("derived_from_existing_work") is True and r.get("not_cosmetic_split") is True,
                        "focused paper must contribute substantive synthesis")
            self.works[wid] = dict(e, manuscript_group=group)
            self.claims[claim], self.artifacts[artifact] = wid, wid
            if not historical:
                self.award(e, "focused_paper", POINTS["focused_paper"])
        elif kind == "focused_pr":
            w = self.work(e)
            o = checked(e["review"])
            require(o.get("owner_authored") is True and o.get("exact_head_verified") is True
                    and o.get("substantive") is True and o.get("draft") is False,
                    "PR is not qualified")
            require(sha(e["artifact_sha256"]) == w["artifact_sha256"], "artifact mismatch")
            require(re.fullmatch(r"[0-9a-f]{40}", o.get("head_sha", "")), "missing exact PR head")
            p = pr_number(o["evidence_url"])
            require(p[0].startswith("ilakkmanoharan/"), "focused PR must be an owner-controlled contribution")
            require(p not in self.prs and not any(v == e["work_id"] for v in self.prs.values()),
                    "PR or work already credited")
            require(type(e.get("historical")) is bool, "history classification required")
            self.prs[p] = e["work_id"]
            if not e["historical"]:
                live_time(e, o)
                self.award(e, "focused_pr", POINTS["focused_pr"])
        elif kind == "adapt":
            w = self.work(e)
            dest, d = resolve(e["target"], self.reg)
            require(d["kind"] in DELIVERY_KINDS, "index is not a delivery")
            k = (e["work_id"], dest)
            o = checked(e["review"])
            require(o.get("scope_preserved") is True and o.get("venue_requirement_matched") is True
                    and o.get("reverified_if_changed") is True, "adaptation not qualified")
            url(e["policy_url"])
            require(has_text(e.get("change_summary")), "missing adaptation summary")
            before, after = sha(e["before_sha256"]), sha(e["artifact_sha256"])
            previous = self.adaptations.get(k, {}).get("artifact_sha256", w["artifact_sha256"])
            require(before == previous and before != after, "no change or broken version lineage")
            require(after not in self.artifacts or self.artifacts[after] == e["work_id"],
                    "artifact belongs to a different claim")
            self.artifacts[after] = e["work_id"]
            self.adaptations[k] = dict(e, qualified=True)
            # Earn adaptation bonus only on first actual successful new delivery.
        elif kind == "delivery":
            w = self.work(e)
            dest, d = resolve(e["target"], self.reg)
            require(d["kind"] in DELIVERY_KINDS, "indexing is not submission")
            k = (e["work_id"], dest)
            require(k not in self.deliveries, "already delivered here (including history)")
            if e.get("historical") is not True:
                check_gates(e["gates"])
                policy_at = moment(e["gates"]["policy_checked_at"])
                require(0 <= (t-policy_at).total_seconds() <= 86400, "stale or future policy")
                require(not self.peer_conflict(w, dest, e["gates"]), "competing exclusive submission")
            else:
                require(type(e["gates"].get("exclusive")) is bool, "historical exclusivity must be reconciled")
            o = receipt(e["receipt"], d)
            require(o["status"] in PASS_STATES or e.get("historical") is True,
                    "no successful receipt")
            expected = self.adaptations.get(k, w)["artifact_sha256"]
            require(o["artifact_sha256"] == expected, "receipt does not match reviewed variant")
            rk = (dest, str(o["record_id"]).strip().lower())
            require(rk not in self.receipts, "receipt already credited to another work")
            require(type(e.get("historical")) is bool, "history classification required")
            self.receipts[rk] = k
            first = dest not in self.known_destinations
            self.known_destinations.add(dest)
            self.deliveries[k] = dict(o, exclusive=e["gates"]["exclusive"],
                                     historical=e["historical"], awarded=set(), agent=e["agent"], event_id=eid)
            if not e["historical"]:
                live_time(e, o)
                self.award(e, d["kind"], POINTS[d["kind"]])
                if first and e["gates"].get("new_destination_history_confirmed") is True:
                    self.award(e, "new_destination", POINTS["new_destination"])
                if k in self.adaptations:
                    self.award(e, "adaptation", POINTS["adaptation"])
                self.outcome(e, k, o["status"])
        elif kind == "disposition":
            self.work(e)
            dest, d = resolve(e["target"], self.reg)
            k = (e["work_id"], dest)
            old = self.deliveries.get(k)
            require(old is not None and old["event_id"] not in self.revoked, "no valid prior verified receipt")
            o = receipt(e["receipt"], d)
            require(str(o["record_id"]).strip().lower() == str(old["record_id"]).strip().lower()
                    and o["artifact_sha256"] == old["artifact_sha256"],
                    "different receipt or artifact")
            require(moment(o["checked_at"]) >= moment(old["checked_at"]), "stale disposition")
            require(old["status"] not in END_STATES, "terminal receipt requires reconciler")
            transitions = {"submitted": {"under_review","accepted","published","merged"} | END_STATES,
                           "under_review": {"accepted","published","merged"} | END_STATES,
                           "accepted": {"published","merged"} | END_STATES,
                           "published": {"withdrawn"}, "merged": set()}
            require(o["status"] in transitions.get(old["status"], set()), "invalid/repeated status transition")
            old.update(o)
            if o["status"] in END_STATES:
                # Keep valid historical submissions; no automatic penalty for honest rejection.
                pass
            else:
                live_time(e, o)
                self.outcome(e, k, o["status"])
        elif kind == "revoke":
            r = checked(e["review"])
            bad = key(e["invalid_event_id"])
            require(r.get("invalid_or_policy_violation") is True and has_text(e.get("reason"))
                    and any(i == bad for i, _ in self.awards) and bad not in self.revoked,
                    "unsupported or repeated reversal")
            self.revoked.add(bad)
            meta = self.event_meta[bad]
            if meta["type"] in {"register","delivery"}:
                for other, m in self.event_meta.items():
                    if m.get("work_id") == meta.get("work_id") and (meta["type"] == "register"
                           or (m["type"] == "disposition" and m.get("target") == meta.get("target"))):
                        self.revoked.add(other)
        else:
            raise ValueError("unknown event type")
        self.event_ids.add(eid)
        self.event_meta[eid] = {"type":kind, "work_id":e.get("work_id"), "at":e["at"],
                                "target":resolve(e["target"],self.reg)[0] if "target" in e else None}
        self.tip, self.last_at = e["hash"], t

    def outcome(self, e, k, status):
        d = self.deliveries[k]
        if status in {"published","accepted","merged"} and status not in d["awarded"]:
            # For a historical receipt, only new post-epoch dispositions count,
            # and its already-observed initial state is not scored again.
            require(moment(e["at"]) >= EPOCH and moment(d["checked_at"]) >= EPOCH,
                    "historical outcome")
            self.award(e, status, POINTS[status])
            d["awarded"].add(status)

    def summary(self):
        counts, totals, daily, weekly = Counter(), Counter(), Counter(), Counter()
        for (eid, _), (agent, points, category) in self.awards.items():
            if eid in self.revoked:
                continue
            counts[category] += 1
            totals[agent] += points
            date = moment(self.event_meta[eid]["at"]).date()
            daily[date.isoformat()] += points
            iso = date.isocalendar()
            weekly[f"{iso.year}-W{iso.week:02d}"] += points
        badges = {}
        for agent, pts in totals.items():
            badges[agent] = ("Explorer" if pts < 100 else "Contributor" if pts < 300
                             else "Venue Pathfinder" if pts < 750 else "Research Ambassador")
        return {"schema":"lemmapilot.outreach-score.v1", "points":sum(totals.values()),
                "leaderboard":[{"agent":a,"points":p,"level":badges[a]}
                               for a,p in sorted(totals.items(),key=lambda x:(-x[1],x[0]))],
                "awards":dict(sorted(counts.items())), "daily_points_utc":dict(sorted(daily.items())),
                "weekly_points_utc":dict(sorted(weekly.items())), "registered_works":len(self.works),
                "observed_destinations":len(self.known_destinations), "receipt_pairs":len(self.deliveries),
                "revoked_events":len(self.revoked),"ledger_tip":self.tip,
                "note":"Computed from supplied trusted observations, not independent live network verification."}

    def plan(self, candidates):
        eligible, blocked, seen = [], [], set()
        for c in candidates:
            try:
                dest,d = resolve(c["target"],self.reg)
                k = (key(c["work_id"]),dest)
                require(k not in seen,"duplicate candidate")
                seen.add(k)
                w = self.work(c)
                require(d["kind"] in DELIVERY_KINDS, "not a submission destination")
                require(k not in self.deliveries,"historical or current receipt exists")
                require(c.get("decision") == "eligible","not currently eligible")
                g = check_gates(c["gates"], planning=True)
                require(not self.peer_conflict(w,dest,g),"competing exclusive submission")
                require(c.get("priority") in {"P0","routine"}, "missing Police priority")
                require(c.get("effort") in {"small","medium","large"}, "unknown effort")
                gain = POINTS[d["kind"]] + (POINTS["new_destination"] if dest not in self.known_destinations and g.get("new_destination_history_confirmed") is True else 0)
                gain += POINTS["adaptation"] if c.get("adaptation_required") is True else 0
                eligible.append({"work_id":k[0],"target":dest,"priority":c["priority"],
                                 "potential_points":gain,"effort":c["effort"],
                                 "action":"adapt_then_preflight" if c.get("adaptation_required") is True else "recheck_and_reserve"})
            except (ValueError,KeyError,TypeError) as exc:
                blocked.append({"work_id":c.get("work_id"),"target":c.get("target"),"reason":str(exc)})
        effort={"small":1,"medium":2,"large":3}
        eligible.sort(key=lambda c:(c["priority"]!="P0",-c["potential_points"]/effort[c["effort"]],
                                    -c["potential_points"],c["work_id"],c["target"]))
        return {"eligible":eligible,"blocked":blocked,
                "note":"Potential points are not earned. Recheck live history, exclusivity, authority, policy and reserve serially before any action."}

def read_events(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]

def replay(events, reg):
    score=Score(reg)
    for event in events:
        score.apply(event)
    return score

def seal(payload, previous):
    require("hash" not in payload and "prev_hash" not in payload, "provide unsealed payload")
    event=dict(payload,prev_hash=previous)
    return dict(event,hash=digest(event))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--routing",type=Path,default=HERE.parent/"research/workflow/coverage/routing.json")
    parser.add_argument("--extensions",type=Path)
    parser.add_argument("--ledger",type=Path,required=True,help="authorized private JSONL ledger")
    sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("score")
    p=sub.add_parser("plan");p.add_argument("candidates",type=Path)
    a=sub.add_parser("seal");a.add_argument("payload",type=Path)
    args=parser.parse_args()
    try:
        reg=registry(json.loads(args.routing.read_text()),
                     json.loads(args.extensions.read_text()) if args.extensions else [])
        score=replay(read_events(args.ledger),reg)
        if args.command=="score":
            out=score.summary()
        elif args.command=="plan":
            out=score.plan(json.loads(args.candidates.read_text()))
        else:
            event=seal(json.loads(args.payload.read_text()),score.tip)
            score.apply(event)
            out=event  # caller persists with canonical private CAS, never this process
        print(json.dumps(out,indent=2,sort_keys=True))
        return 0
    except (ValueError,KeyError,TypeError,AttributeError,OSError) as exc:
        parser.exit(2,"BLOCKED: "+str(exc)+"\n")

if __name__=="__main__":
    raise SystemExit(main())
