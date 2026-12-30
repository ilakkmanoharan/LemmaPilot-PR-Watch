#!/usr/bin/env python3
"""Offline, read-only regression gates for the existing PR Watch worker.

Inputs must come from a trusted live observer. A structurally valid receipt is
not independent verification, and a route is not authorization to submit.
"""
import argparse
import csv
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from batch_gate import plan, require, HEX, SHA

REPO_STATES = {"open", "closed", "merged", "draft"}
DECISIONS = {"eligible", "blocked", "not_applicable"}
VENUE_STATES = {
    "preprint": {"submitted", "published", "rejected", "withdrawn"},
    "archive": {"deposited", "registered", "published", "withdrawn"},
    "formal": {"submitted", "checker_accepted", "merged", "rejected", "closed_unmerged"},
    "index": {"listed", "indexed", "not_indexed"},
    "journal": {"submitted", "under_review", "accepted", "rejected", "published", "withdrawn"},
    "conference": {"submitted", "under_review", "accepted", "rejected", "published", "withdrawn"},
}

def unique(rows, field):
    require(isinstance(rows, list), f"{field}: expected list")
    out = {}
    for row in rows:
        key = row[field]
        require(isinstance(key, str) and key and key not in out, f"duplicate/invalid {field}: {key}")
        out[key] = row
    return out

def https(value):
    if not isinstance(value, str):
        return False
    u = urlsplit(value)
    return u.scheme == "https" and bool(u.hostname) and not u.username and not u.password

def repository_receipt_matches(receipt, repository, needs_pr):
    """Bind the observed public URL to the configured repo and exact record."""
    value = receipt.get("url", "")
    if not isinstance(value, str) or any(c.isspace() or ord(c) < 32 for c in value):
        return False
    try:
        u = urlsplit(value)
    except ValueError:
        return False
    if u.scheme != "https" or u.netloc.lower() != "github.com" or u.query or u.fragment:
        return False
    prefix = "/" + repository.lower()
    number = receipt.get("pr_number")
    if needs_pr or number is not None:
        return type(number) is int and number > 0 and u.path.lower() == prefix + "/pull/" + str(number)
    sha = receipt.get("commit_sha", "")
    return isinstance(sha, str) and bool(SHA.fullmatch(sha)) and u.path.lower() == prefix + "/commit/" + sha.lower()

def timestamp(value):
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.utcoffset() is not None
    except (AttributeError, TypeError, ValueError):
        return False

def substantive(value):
    return isinstance(value, str) and bool(value.strip())

def load_routing(path=HERE / "routing.json"):
    cfg = json.loads(Path(path).read_text())
    require(cfg["schema"] == "lemmapilot.coverage-routing.v1", "wrong routing schema")
    repos, venues = unique(cfg["repositories"], "id"), unique(cfg["venues"], "id")
    counts = cfg["scope"]
    require(len(repos) == counts["core_repositories"] == 38, "core repository scope changed")
    require(sum(x["visibility"] == "public" for x in repos.values()) == counts["public"] == 17, "public count changed")
    require(sum(x["visibility"] == "private" for x in repos.values()) == counts["private"] == 21, "private count changed")
    for repo in repos.values():
        if repo["visibility"] == "private":
            require(not ({"repository", "branch", "url", "head"} & repo.keys()), "private repository metadata in public routes")
        else:
            require(repo["visibility"] == "public" and substantive(repo.get("repository")), "invalid public repo")
        if repo["role"] == "fork":
            require(substantive(repo.get("upstream")) and repo["upstream"] != repo["repository"], "fork cannot be its own upstream")
    for v in venues.values():
        require(v["kind"] in VENUE_STATES, "unknown venue kind")
        if "fork_slot" in v:
            require(repos[v["fork_slot"]]["upstream"] == v["official_repository"], "fork/upstream mismatch")
    covered = set()
    for topic, route in cfg["topics"].items():
        for field, universe in (("repositories", repos), ("venues", venues)):
            ids = route[field]
            require(len(ids) == len(set(ids)) and set(ids) <= universe.keys(), f"bad {topic} {field}")
        covered.update(route["repositories"])
    require(covered == repos.keys(), "unrouted core repository")
    return cfg, repos, venues

def check_private_map(mapping, repos):
    require(mapping["schema"] == "lemmapilot.private-routing-map.v1", "wrong private mapping schema")
    rows = unique(mapping["repositories"], "id")
    require(set(rows) == {k for k,v in repos.items() if v["visibility"] == "private"}, "private scope incomplete")
    require(len({v["repository"].lower() for v in rows.values()}) == len(rows), "duplicate private repo")
    require(all(v["visibility"] == "private" and substantive(v["branch"]) and substantive(v["repository"]) for v in rows.values()), "unsafe private map")
    return len(rows)

def check_objective(manifest, root, base="main"):
    """Extends v2 hash/DAG/Lean-metadata gate for newly reviewed manifests."""
    result = plan(manifest, root, base)
    lid = manifest["lemma_id"]
    review = manifest.get("decomposition_review", {})
    require(review.get("smallest_meaningful") is True and substantive(review.get("reviewer")) and timestamp(review.get("checked_at")), "missing reviewed decomposition/atomicity attestation")
    require(substantive(manifest.get("lemma_statement")), "missing focal lemma statement")
    by_id = {x["id"]: x for x in manifest["components"]}
    papers = [(lid, manifest["parent_paper"])] + [(i["id"], i["paper"]) for i in by_id.values()]
    used = set()
    for cid, paper in papers:
        paths = [paper[k]["path"] for k in ("source", "pdf")]
        require(not used.intersection(paths), f"paper files reused: {cid}")
        used.update(paths)
        context = paper.get("context", {})
        require(all(substantive(context.get(k)) for k in ("title", "conjecture", "research_area", "lemma", "claim_scope")), f"missing manuscript context: {cid}")
        require(context.get("lemma_id") == lid and context.get("component_id") == cid, f"incorrect paper traceability: {cid}")
        if cid != lid:
            item = by_id[cid]
            prefix = {"reduction":"R","hypothesis":"H","proof":"P"}[item["kind"]]
            require(re.fullmatch(prefix+r"[0-9]{2,}", cid.rsplit(".",1)[-1]), f"component not explicitly numbered: {cid}")
            r = cid if item["kind"] == "reduction" else (item["parent_id"] if item["kind"] == "hypothesis" else by_id[item["parent_id"]]["parent_id"])
            require(context.get("reduction_id") == r, f"missing exact reduction link: {cid}")
            if item["kind"] in {"hypothesis","proof"}:
                h = cid if item["kind"] == "hypothesis" else item["parent_id"]
                require(context.get("hypothesis_id") == h, f"missing exact hypothesis link: {cid}")
            if item["kind"] == "proof":
                require(context.get("proof_id") == cid, f"missing proof link: {cid}")
            require(context.get("status") == item["status"], f"paper status differs: {cid}")
    for hid in result["open_obligations"]:
        h = by_id[hid]
        require(h["status"] in {"open","conditional","candidate"} and substantive(h.get("open_reason")) and substantive(h.get("next_action")), f"unexplained open obligation: {hid}")
    return result

def read_registers(root):
    """Historical links only; not an authoritative fresh discovery snapshot."""
    with (root/"PUBLIC_PR_REGISTER.tsv").open(newline="",encoding="utf-8") as f:
        prs=list(csv.DictReader(f,delimiter="\t"))
    with (root/"VENUE_LINKS.tsv").open(newline="",encoding="utf-8") as f:
        links=list(csv.DictReader(f,delimiter="\t"))
    keys = []
    for r in prs:
        require(r.get("visibility") == "public" and r.get("pr_number","").isdigit() and https(r.get("url")), "bad public PR register row")
        keys.append(r["repo"].lower()+"#"+r["pr_number"])
    venue_keys = [r["stable_key"] for r in links]
    require(all(https(r.get("public_link")) for r in links), "bad venue link")
    return {"pr_rows":len(prs),"unique_pr_keys":len(set(keys)),"duplicate_pr_rows":len(keys)-len(set(keys)),
            "venue_rows":len(links),"unique_venue_keys":len(set(venue_keys)),"duplicate_venue_rows":len(links)-len(set(venue_keys)),
            "venue_counts":{k:sum(r["venue"]==k for r in links) for k in sorted({r["venue"] for r in links})},
            "pr_keys":sorted(set(keys)),"venue_keys":sorted(set(venue_keys)),
            "status":"historical_index_only"}

def audit(packet, cfg, repos, venues, registers=None):
    """Reconcile a trusted observer packet; all gaps fail closed, no write actions."""
    require(packet.get("schema") == "lemmapilot.coverage-observation.v1", "wrong observation schema")
    require(timestamp(packet.get("observed_at")), "missing observation date")
    # Public reports must never echo private metadata.
    require(packet.get("classification") == "public-safe", "run on redacted observations only")
    units = unique(packet.get("units", []), "id")
    scans = unique(packet.get("scans", []), "target")
    targets = set(repos) | set(venues)
    gaps=[]
    def gap(code, key, **extra):
        gaps.append({"code":code, "key":key, **extra})
    require(set(scans) <= targets, "unknown scan target")
    for target in sorted(targets):
        scan=scans.get(target,{})
        if not (scan.get("complete") is True and scan.get("pagination_exhausted") is True and timestamp(scan.get("checked_at"))):
            gap("discovery_incomplete",target)
        if target in repos and set(scan.get("states",[])) != REPO_STATES:
            gap("pr_states_incomplete",target)
    # Every observed PR (including closed/draft) must map to a covered research unit
    # or to an explicit nonresearch / superseded disposition with a reason.
    known = set(registers["pr_keys"] if registers else [])
    known_venues = set(registers["venue_keys"] if registers else [])
    observed = unique(packet.get("pr_inventory",[]),"key")
    received = unique(packet.get("venue_inventory",[]),"key")
    for key in sorted(known | set(observed)):
        row=observed.get(key,{})
        if row.get("unit_id") not in units and not (row.get("disposition") in {"nonresearch","superseded","unavailable"} and substantive(row.get("reason"))):
            gap("pr_unreconciled",key)
        elif row.get("disposition") == "unavailable":
            gap("pr_unavailable",key)
    for key in sorted(known_venues | set(received)):
        row=received.get(key,{})
        if row.get("unit_id") not in units or row.get("readback") is not True:
            gap("venue_record_unreconciled",key)
    if not units:
        gap("objective_inventory_empty","all")
    # Objective inventory must enumerate every distinct atom, not just papers
    # that already have PRs. Compare against the independently discovered set.
    objectives = unique(packet.get("objectives", []), "id")
    if not objectives or packet.get("objective_discovery_complete") is not True:
        gap("objective_discovery_incomplete","all")
    assigned=set()
    for oid, objective in objectives.items():
        ids=objective.get("unit_ids",[])
        if not isinstance(ids,list) or not ids or len(ids)!=len(set(ids)) or not set(ids)<=units.keys():
            gap("objective_unit_inventory_invalid",oid);continue
        if assigned.intersection(ids):
            gap("objective_unit_duplicate",oid)
        assigned.update(ids)
        parents=[i for i in ids if units[i].get("kind")=="lemma"]
        if parents != [oid] or objective.get("decomposition_readback") is not True:
            gap("objective_parent_or_decomposition_unconfirmed",oid)
        for uid in ids:
            unit=units[uid]
            if uid==oid: continue
            parent=unit.get("parent_id")
            expected_kind={"reduction":"lemma","hypothesis":"reduction","proof":"hypothesis"}.get(unit.get("kind"))
            if parent not in ids or units[parent].get("kind")!=expected_kind or not uid.startswith(parent+"."):
                gap("invalid_objective_hierarchy",uid)
        for uid in ids:
            unit=units[uid]
            children=[i for i in ids if units[i].get("parent_id")==uid]
            if unit.get("kind")=="lemma" and not any(units[i].get("kind")=="reduction" for i in children):
                gap("lemma_without_reduction",uid)
            if unit.get("kind")=="reduction" and not any(units[i].get("kind")=="hypothesis" for i in children):
                gap("reduction_without_hypothesis",uid)
            if unit.get("kind")=="hypothesis" and unit.get("proof_status")=="verified" and not any(units[i].get("kind")=="proof" and units[i].get("proof_status")=="verified" for i in children):
                gap("verified_hypothesis_without_proof",uid)
    for uid in sorted(units.keys()-assigned):
        gap("unit_not_in_objective",uid)
    decisions={}
    for row in packet.get("deliveries",[]):
        key=(row["unit_id"], row["target"])
        require(key not in decisions and key[0] in units and key[1] in targets, "duplicate/unknown delivery")
        decisions[key]=row
    expected=set()
    for uid,unit in units.items():
        dois=set()
        active_peer=[]
        require(unit.get("topic") in cfg["topics"] and HEX.fullmatch(unit.get("artifact_sha256","")), f"invalid unit: {uid}")
        require(unit.get("kind") in {"lemma","reduction","hypothesis","proof"}, f"invalid unit kind: {uid}")
        require(unit.get("classification")=="public-safe", "private unit in public audit")
        require(unit.get("proof_status") in {"open","conditional","candidate","verified","counterexample","not_applicable"}, "invalid proof status")
        if unit["proof_status"] == "verified":
            ev=unit.get("verification",{})
            if not (ev.get("readback") is True and ev.get("verdict")=="pass" and ev.get("statement_match") is True and ev.get("axiom_policy_pass") is True and SHA.fullmatch(ev.get("head_sha","")) and HEX.fullmatch(ev.get("source_sha256","")) and https(ev.get("url")) and timestamp(ev.get("checked_at"))):
                gap("verification_unconfirmed",uid)
        route=cfg["topics"][unit["topic"]]
        for target in route["repositories"]+route["venues"]:
            key=(uid,target);expected.add(key)
            row=decisions.get(key,{})
            decision=row.get("decision")
            label=uid+"@"+target
            if decision not in DECISIONS:
                gap("missing_eligibility_decision",label);continue
            if decision == "not_applicable" and target in {"ecosystem-1","ecosystem-2","ecosystem-4","ecosystem-5"}:
                gap("mandatory_core_not_applicable",label)
            if decision != "eligible":
                if not substantive(row.get("reason")) or not timestamp(row.get("checked_at")):
                    gap("unexplained_decision",label)
                if decision=="blocked":
                    if not substantive(row.get("next_action")):
                        gap("missing_next_action",label)
                    gap("blocked_delivery",label)
                continue
            if target in repos and repos[target]["role"]=="restricted":
                gap("restricted_target_delivery_prohibited",label);continue
            if target in repos and repos[target]["visibility"]=="private":
                # Exact private receipts must be verified by private observer; public packet carries only aggregate flag.
                if row.get("private_readback_confirmed") is not True:
                    gap("private_delivery_unconfirmed",label)
                continue
            receipt=row.get("receipt",{})
            if not (receipt.get("readback") is True and receipt.get("artifact_sha256")==unit["artifact_sha256"] and timestamp(receipt.get("checked_at")) and https(receipt.get("url"))):
                gap("missing_or_stale_receipt",label);continue
            if target in repos:
                role=repos[target]["role"]
                if not SHA.fullmatch(receipt.get("commit_sha","")):
                    gap("missing_commit_readback",label)
                needs_pr = role in {"topic","archive","fork","control","benchmark"}
                if not repository_receipt_matches(receipt, repos[target]["repository"], needs_pr):
                    gap("repository_destination_mismatch",label)
                if needs_pr:
                    if not (receipt.get("draft") is False and type(receipt.get("pr_number")) is int and receipt["pr_number"]>0 and SHA.fullmatch(receipt.get("head_sha","")) and receipt.get("pr_state") in {"open","merged","closed_unmerged"}):
                        gap("non_draft_pr_unconfirmed",label)
                    if receipt.get("pr_state")=="closed_unmerged":
                        gap("closed_without_merge",label)
            else:
                v=venues[target]
                doi=receipt.get("canonical_doi")
                if substantive(doi):
                    dois.add(doi.lower().removeprefix("https://doi.org/").removeprefix("doi:").strip())
                if v["kind"] in {"journal","conference"} and receipt.get("status") in {"submitted","under_review","accepted"}:
                    active_peer.append((target, receipt.get("exclusive")))
                if receipt.get("status") not in VENUE_STATES[v["kind"]] or not substantive(receipt.get("record_id")):
                    gap("invalid_venue_receipt",label)
                elif receipt["status"] in {"rejected","withdrawn","closed_unmerged","not_indexed"}:
                    gap("venue_disposition_requires_followup",label)
                if v["kind"]=="formal" and v.get("official_repository"):
                    if receipt.get("official_repository","").lower()!=v["official_repository"].lower() or not receipt["url"].lower().startswith("https://github.com/"+v["official_repository"].lower()+"/pull/"):
                        gap("fork_not_official",label)
        if len(dois)>1:
            gap("conflicting_canonical_doi",uid)
        if len(active_peer)>1:
            if any(exclusive is True for _, exclusive in active_peer):
                gap("competing_exclusive_submissions",uid)
            elif any(exclusive is not False for _, exclusive in active_peer):
                gap("exclusivity_policy_unconfirmed",uid)
    # Every applicable active repository has one integration PR with exact
    # distinct component PRs. An independently observed ancestry readback is
    # required; sharing one PR number between units is not stacked review.
    for oid, objective in objectives.items():
        ids=[i for i in objective.get("unit_ids",[]) if i in units]
        if oid not in ids:
            continue
        for target in cfg["topics"].get(units[oid].get("topic"),{}).get("repositories",[]):
            repo=repos[target]
            if repo["visibility"]!="public" or repo["role"] not in {"topic","archive","fork"}:
                continue
            parent=decisions.get((oid,target),{})
            if parent.get("decision")!="eligible":
                continue
            batch=parent.get("receipt",{})
            comps={i:decisions.get((i,target),{}).get("receipt",{}) for i in ids if i!=oid and decisions.get((i,target),{}).get("decision")=="eligible"}
            if not comps:
                continue
            numbers=[batch.get("pr_number")]+[r.get("pr_number") for r in comps.values()]
            heads={i:r.get("head_sha") for i,r in comps.items()}
            if (None in numbers or len(numbers)!=len(set(numbers)) or batch.get("component_heads")!=heads
                    or batch.get("ancestry_readback") is not True or any(not h or not SHA.fullmatch(h) for h in heads.values())):
                gap("batch_integration_unconfirmed",oid+"@"+target)
    for uid,target in sorted(decisions.keys()-expected):
        gap("out_of_route_delivery",uid+"@"+target)
    return {"status":"gaps" if gaps else "observed_coverage_complete", "observed_at":packet["observed_at"],
            "units":len(units),"route_checks":len(expected),"gaps":gaps,
            "note":"Shape and metadata reconciliation only; trusted observer must validate exact live receipts, pagination, proof truth and policy."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--routing",type=Path,default=HERE/"routing.json")
    sub=p.add_subparsers(dest="command",required=True)
    r=sub.add_parser("baseline");r.add_argument("--root",type=Path,default=HERE.parents[2])
    a=sub.add_parser("audit");a.add_argument("packet",type=Path);a.add_argument("--root",type=Path,default=HERE.parents[2])
    b=sub.add_parser("objective");b.add_argument("manifest",type=Path);b.add_argument("--base",default="main")
    m=sub.add_parser("private-map");m.add_argument("mapping",type=Path)
    args=p.parse_args()
    try:
        cfg,repos,venues=load_routing(args.routing)
        if args.command=="baseline":
            counts=read_registers(args.root)
            counts.pop("pr_keys");counts.pop("venue_keys")
            out={**counts,"repositories":len(repos),"venue_candidates":len(venues),"topic_routes":len(cfg["topics"]),"live_coverage":"not_verified"}
        elif args.command=="objective":
            out=check_objective(json.loads(args.manifest.read_text()),args.manifest.parent,args.base)
        elif args.command=="private-map":
            out={"private_slots_validated":check_private_map(json.loads(args.mapping.read_text()),repos)}
        else:
            out=audit(json.loads(args.packet.read_text()),cfg,repos,venues,read_registers(args.root))
        print(json.dumps(out,indent=2))
        return 2 if out.get("status")=="gaps" else 0
    except (OSError,ValueError,KeyError,TypeError) as error:
        p.exit(2,f"BLOCKED: {error}\n")

if __name__=="__main__":
    raise SystemExit(main())
