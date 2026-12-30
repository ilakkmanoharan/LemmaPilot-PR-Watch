"""Deterministic evidence accounting. No network or publication side effects."""
import argparse
import json
import re
from collections import Counter
from pathlib import Path

STATES = {"merged", "closed_unmerged", "open", "draft"}
ORIGINS = {"scheduled", "manual", "unknown"}
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
SHA = re.compile(r"[0-9a-f]{40}")
HTTPS = re.compile(r"https://\S+")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def evidence_origin(row):
    origin = row.get("origin", "unknown")
    require(origin in ORIGINS, "invalid origin")
    if origin != "unknown":
        require(row.get("origin_receipt") and row.get("origin_run"),
                "known origin requires creation/generation receipt and run identifier")
    return origin


def pr_key(row):
    require(isinstance(row.get("repo"), str) and row["repo"].count("/") == 1
            and all(row["repo"].split("/")), "invalid PR repository")
    require(type(row.get("number")) is int and row["number"] > 0, "invalid PR number")
    return f'{row["repo"].lower()}#{row["number"]}'


def proof_key(row):
    require(row.get("declaration") and isinstance(row["declaration"], str), "missing declaration")
    require(SHA.fullmatch(row.get("source_blob", "")), "missing exact git source blob")
    return row["declaration"] + "@" + row["source_blob"]


def qualified_proof(row):
    # A successful workflow alone, test count, or copied text is not proof.
    return (row.get("kind") == "theorem"
            and row.get("kernel_conclusion") == "success"
            and row.get("source_readback") == row.get("source_blob")
            and bool(SHA.fullmatch(row.get("checked_commit", "")))
            and bool(HTTPS.fullmatch(row.get("job", "")))
            and bool(row.get("audit_receipt"))
            and row.get("axiom_evidence") in {"reported_allowlist", "enforced_allowlist"}
            and isinstance(row.get("axioms"), list)
            and all(isinstance(x, str) and x in ALLOWED_AXIOMS for x in row["axioms"])
            and row.get("scope") in {"support", "conditional", "full_hypothesis"})


def unique(rows, key, label):
    out = {}
    for row in rows:
        k = key(row)
        require(k not in out, f"duplicate {label} identity: {k}")
        out[k] = row
    return out


def counts(rows):
    c = Counter(evidence_origin(row) for row in rows)
    return {k: c[k] for k in sorted(ORIGINS)}


def publication_key(row):
    require(row.get("venue") and row.get("record_id"), "missing publication identity")
    return row["venue"].casefold() + ":" + row["record_id"]


def qualified_publication(row):
    return (row.get("state") == "published" and row.get("owner_verified") is True
            and row.get("version_verified") is True
            and bool(row.get("paper_id"))
            and bool(HTTPS.fullmatch(row.get("receipt", ""))))


def reconcile(data, previous=None):
    for name in ("run_id", "observed_at", "prs", "proofs", "publications", "coverage"):
        require(name in data, f"missing {name}")
    require(data["run_id"] and data["observed_at"], "missing run identity/time")
    prs = unique(data["prs"], pr_key, "PR")
    for row in prs.values():
        require(row["status"] in STATES, "invalid PR state")
        evidence_origin(row)
    proofs = unique([r for r in data["proofs"] if qualified_proof(r)], proof_key, "proof")
    for row in proofs.values():
        evidence_origin(row)
        if row["scope"] == "full_hypothesis":
            require(row.get("hypothesis_id") and row.get("statement_match") is True
                    and row.get("statement_receipt"), "full hypothesis requires exact statement evidence")
    pubs = unique([r for r in data["publications"] if qualified_publication(r)], publication_key, "publication")
    for row in pubs.values():
        evidence_origin(row)
    cov = data["coverage"]
    shards = cov.get("pr_shards", [])
    complete = bool(shards) and all(
        s["retrieved"] == s["total"] and s["total"] < 1000 and s.get("complete") is True
        for s in shards) and sum(s["total"] for s in shards) == len(prs)
    counts_by_state = Counter(r["status"] for r in prs.values())
    counts_by_scope = Counter(r["scope"] for r in proofs.values())
    visibility = Counter(r.get("visibility", "unknown") for r in prs.values())
    result = {
        "schema": "lemmapilot.hourly-metrics.v1",
        "run_id": data["run_id"], "observed_at": data["observed_at"],
        "coverage": {**cov, "pr_census_complete_within_search_scope": complete,
                     "proof_global_complete": False, "publication_global_complete": False},
        "prs": {"total": len(prs), "repositories": len({k.split("#")[0] for k in prs}),
                "by_status": {k: counts_by_state[k] for k in sorted(STATES)},
                "by_visibility": dict(visibility), "creation_origin": counts(prs.values()),
                "scheduled_this_run": sum(r.get("origin") == "scheduled" and
                    r.get("origin_run") == data["run_id"] for r in prs.values())},
        "lean": {"exact_declaration_source_pairs": len(proofs),
                 "distinct_declaration_names": len({r["declaration"] for r in proofs.values()}),
                 "by_scope": {k: counts_by_scope[k] for k in ("support", "conditional", "full_hypothesis")},
                 "distinct_full_hypotheses": len({r["hypothesis_id"] for r in proofs.values()
                         if r["scope"] == "full_hypothesis"}),
                 "generation_origin": counts(proofs.values()),
                 "scheduled_this_run": sum(r.get("origin") == "scheduled" and
                    r.get("origin_run") == data["run_id"] for r in proofs.values()),
                 "unqualified_input_rows": len(data["proofs"]) - len(proofs)},
        "publications": {"verified_versioned_venue_records": len(pubs),
                         "distinct_papers": len({r["paper_id"] for r in pubs.values()}),
                         "submission_origin": counts(pubs.values()),
                         "unqualified_input_rows": len(data["publications"]) - len(pubs)},
        "identities": {"prs": sorted(prs), "proofs": sorted(proofs), "publications": sorted(pubs)},
        "pr_statuses": {k: r["status"] for k, r in sorted(prs.items())},
        "delta": None,
    }
    if previous is not None:
        require(previous["schema"] == result["schema"], "previous schema mismatch")
        delta = {}
        for name, current in result["identities"].items():
            prior = set(previous["identities"][name])
            now = set(current)
            require(prior <= now, f"{name} evidence disappeared; preserve historical rows and flag stale coverage")
            delta[name + "_newly_observed"] = len(now - prior)
        delta["pr_status_changes"] = sum(previous["pr_statuses"][k] != v
                                          for k, v in result["pr_statuses"].items()
                                          if k in previous["pr_statuses"])
        result["delta"] = delta
    return result


def markdown(report):
    p, l, v = report["prs"], report["lean"], report["publications"]
    lines = ["# Mandatory hourly metrics", "", f'Run: {report["run_id"]}',
             f'Observed: {report["observed_at"]}', "",
             f'- Authored PRs: {p["total"]} across {p["repositories"]} repositories '
             f'(search-scope complete: {report["coverage"]["pr_census_complete_within_search_scope"]}).',
             f'- PR states: {json.dumps(p["by_status"], sort_keys=True)}.',
             f'- PR creation attribution: {json.dumps(p["creation_origin"], sort_keys=True)}; '
             f'scheduled-created this run: {p["scheduled_this_run"]}.',
             f'- Lean: {l["exact_declaration_source_pairs"]} exact theorem/source pairs; '
             f'{l["distinct_declaration_names"]} distinct names; {l["distinct_full_hypotheses"]} '
             'full hypothesis IDs with exact statement evidence.',
             f'- Lean scope: {json.dumps(l["by_scope"], sort_keys=True)}.',
             f'- Lean generation attribution: {json.dumps(l["generation_origin"], sort_keys=True)}; '
             f'scheduled-generated this run: {l["scheduled_this_run"]}.',
             f'- Verified versioned publication receipts: {v["verified_versioned_venue_records"]} '
             f'across {v["distinct_papers"]} paper IDs (not a global total).',
             f'- Newly observed historical evidence/status changes: {report["delta"]}.',
             '- Historical proof and publication totals are lower bounds, not exhaustive totals.',
             '- Unknown origins remain unknown; connector activity is not schedule attribution.',
             '- A verification replay does not create a new proof; archived copies do not multiply proofs.',
             '- Coverage, blockers and pending cursors: ' + json.dumps(report["coverage"], sort_keys=True), ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("--previous", type=Path)
    parser.add_argument("--json", type=Path, required=True)
    parser.add_argument("--markdown", type=Path, required=True)
    args = parser.parse_args()
    data = json.loads(args.input.read_text())
    for name in ("prs", "proofs", "publications"):
        if isinstance(data[name], str):
            data[name] = json.loads((args.input.parent / data[name]).read_text())
        elif data[name] and all(isinstance(x, str) for x in data[name]):
            data[name] = [row for part in data[name]
                          for row in json.loads((args.input.parent / part).read_text())]
    previous = json.loads(args.previous.read_text()) if args.previous else None
    report = reconcile(data, previous)
    args.json.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    args.markdown.write_text(markdown(report))


if __name__ == "__main__":
    main()
