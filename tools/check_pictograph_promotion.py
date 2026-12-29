#!/usr/bin/env python3
"""Fail-closed review of an evidence-bound pictograph promotion checklist; no remote actions."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGETS = {
    "chatgpt":"generated/openai/chatgpt/skills/social-media-pictograph/instructions.md",
    "claude":"generated/claude/skills/social-media-pictograph/SKILL.md",
    "cursor":"generated/cursor/skills/social-media-pictograph/instructions.md",
    "codex":"generated/openai/codex/skills/social-media-pictograph/SKILL.md",
}
GATES = {
    "canonical_validation":"local",
    "synthetic_response_records":"bounded",
    "local_artwork_accessibility":"local",
    "codex_catalog_discovery":"native",
    "chatgpt_native_activation_and_delivery":"native",
    "claude_native_activation_and_delivery":"native",
    "cursor_native_activation_and_delivery":"native",
    "codex_native_activation_and_delivery":"native",
    "hosted_linux_ci":"hosted_ci",
    "hosted_windows_ci":"hosted_ci",
    "destination_overlay_review":"destination",
}
STATES = {"passed","blocked","not_run","failed"}


def assess(report, root=ROOT):
    if not isinstance(report,dict) or set(report)!={"version","instruction_sha256","gates"}:
        raise ValueError("Invalid promotion report fields")
    if report["version"]!="0.2.2":
        raise ValueError("This checklist is version-bound to v0.2.2")
    hashes = {key:hashlib.sha256((Path(root)/path).read_bytes()).hexdigest() for key,path in TARGETS.items()}
    if report["instruction_sha256"]!=hashes:
        raise ValueError("Promotion evidence does not match the exact generated entrypoints")
    if not isinstance(report["gates"],dict) or set(report["gates"])!=set(GATES):
        raise ValueError("Missing, duplicate or unexpected gate (all known gates required)")
    outstanding=[]
    for name,scope in GATES.items():
        row=report["gates"][name]
        if not isinstance(row,dict) or set(row)!={"state","scope","evidence"} or row["state"] not in STATES or row["scope"]!=scope or not isinstance(row["evidence"],str) or not row["evidence"].strip():
            raise ValueError(f"Invalid or incorrectly scoped gate: {name}")
        if row["state"]!="passed":outstanding.append({"gate":name,**row})
    return {"version":report["version"],"decision":"HOLD" if outstanding else "eligible_for_owner_review","outstanding":outstanding,
            "limitations":"Checks complete declared gate states and exact entrypoint hashes only; does not authenticate evidence, certify native support, approve merge or perform publication."}


def no_duplicates(pairs):
    result={}
    for k,v in pairs:
        if k in result:raise ValueError("Duplicate JSON key in promotion checklist")
        result[k]=v
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("report",type=Path)
    args=p.parse_args()
    try:result=assess(json.loads(args.report.read_text(encoding="utf-8"),object_pairs_hook=no_duplicates))
    except (ValueError,TypeError,OSError) as exc:p.exit(2,f"Promotion evidence rejected: {exc}\n")
    print(json.dumps(result,indent=2,ensure_ascii=False))
    return 1 if result["outstanding"] else 0

if __name__=="__main__":
    raise SystemExit(main())
