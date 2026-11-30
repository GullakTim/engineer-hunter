#!/usr/bin/env python3
"""Create a transparent, structurally migrated copy of a v2 P2 pilot.

The source archive is never modified. This tool only normalizes the fields that
the v2.1 validator newly enforces: decision status/chosen/leading semantics,
the canonical action shape, TCO component periods/kinds/completeness, and an
explicit unknown baseline for do_nothing. It does not invent research evidence.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def dump(path: Path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def component_kind(name: str) -> str:
    low = name.lower()
    if any(word in low for word in ("purchase", "price", "device", "product")):
        return "purchase"
    if any(word in low for word in ("consumable", "filter", "bag", "brush", "mop", "kit", "accessor")):
        return "consumables"
    if "repair" in low:
        return "repair"
    if any(word in low for word in ("energy", "electric")):
        return "energy"
    if "deliver" in low:
        return "delivery"
    return "other"


def normalize_period(value):
    return {
        "once": "once",
        "upfront": "once",
        "per year": "per_year",
        "per_year": "per_year",
        "annual": "per_year",
    }.get(str(value).strip().lower(), value)


def unknown_kind(question: str) -> str:
    low = question.lower()
    if "repair" in low or "service" in low:
        return "repair"
    if any(word in low for word in ("bag", "filter", "brush", "mop", "consumable", "price")):
        return "consumables"
    if any(word in low for word in ("energy", "electric")):
        return "energy"
    return "other"


def recompute(cost):
    once = one = three = 0.0
    purchase = 0.0
    for component in cost.get("tco_components", []):
        component["period"] = normalize_period(component.get("period"))
        if not component.get("kind"):
            component["kind"] = component_kind(component.get("name", ""))
        if component.get("unknown_id"):
            component["amount"] = None
            continue
        amount = component.get("amount")
        if not isinstance(amount, (int, float)) or isinstance(amount, bool):
            continue
        if component["period"] == "once":
            once += amount
            one += amount
            three += amount
            if component["kind"] == "purchase":
                purchase += amount
        elif component["period"] == "per_year":
            one += amount
            three += amount * 3
    return once, one, three, purchase


def migrate_decision(root: Path, options_doc: dict):
    path = root / "decision.json"
    decision = load(path)
    rows = {o.get("option_id"): o for o in options_doc.get("options", [])}
    status = decision.get("status")
    old_chosen = decision.get("chosen_option_id")
    old_leading = decision.get("leading_option_id")
    if status in {"FINAL", "CONDITIONAL"}:
        decision["chosen_option_id"] = old_chosen
        decision["leading_option_id"] = None
        decision["no_action_reason"] = None
        decision["outcome"] = rows.get(old_chosen, {}).get("class", decision.get("outcome"))
    else:
        decision["status"] = "PRELIMINARY"
        decision["chosen_option_id"] = None
        decision["leading_option_id"] = old_leading or old_chosen
        decision["outcome"] = "undecided"
        decision["no_action_reason"] = "preliminary"
    action = decision.get("action") if isinstance(decision.get("action"), dict) else {}
    if action.get("target") is not None:
        action["option_id"] = action.pop("target")
    if action.get("upfront_cost") is not None:
        action["upfront_action_cost"] = action.pop("upfront_cost")
    option_id = action.get("option_id") or decision.get("leading_option_id") or decision.get("chosen_option_id")
    action["option_id"] = option_id
    selected = rows.get(option_id, {})
    cost = selected.get("cost_model", {})
    action["currency"] = cost.get("currency", options_doc.get("currency"))
    action["upfront_action_cost"] = cost.get("upfront_action_cost")
    decision["action"] = action
    dump(path, decision)


def migrate_options(root: Path, do_nothing_unknown: dict):
    path = root / "options.json"
    doc = load(path)
    unknown_questions = {
        row.get("unknown_id"): row.get("question", "")
        for row in (
            json.loads(line)
            for line in (root / "unknowns.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()
        )
    }
    for option in doc.get("options", []):
        cost = option.get("cost_model")
        if not isinstance(cost, dict):
            continue
        if option.get("class") == "do_nothing":
            unknown_id = do_nothing_unknown["unknown_id"]
            cost["tco_components"] = [
                component for component in cost.get("tco_components", [])
                if component.get("kind") == "purchase"
                or "purchase" in component.get("name", "").lower()
                or "cash outlay" in component.get("name", "").lower()
            ]
            for component in cost["tco_components"]:
                component["kind"] = "purchase"
                component["period"] = "once"
            cost["tco_components"].append({
                "name": "manual cleaning consumables and effort",
                "kind": "other",
                "period": "once",
                "unknown_id": unknown_id,
                "basis": "not measured; explicit unknown rather than zero",
            })
            cost["unknown_cost_ids"] = [unknown_id]
            cost["tco_completeness"] = "unknown"
            cost["tco_1y"] = None
            cost["tco_3y"] = None
            cost["price_uah"] = 0
            cost["upfront_action_cost"] = 0
            cost["tco_basis"] = "cash outlay zero; total ownership cost unknown, not a numeric zero-cost advantage"
            option["unknown_ids"] = sorted(set(option.get("unknown_ids", []) + [unknown_id]))
            option["attributes"] = [{
                "name": "noise",
                "value": None,
                "unit": "dB(A)",
                "status": "unknown",
                "explanation": "No robot is purchased; household/manual cleaning noise was not measured and is not a 0 dB performance claim.",
            }]
            option["summary"] = (
                "Keep manual cleaning. Device cash outlay is zero, but manual time, "
                "consumables and household noise are not measured; this is not a zero-cost or guaranteed-silence advantage."
            )
        else:
            for unknown_id in cost.get("unknown_cost_ids", []):
                if any(component.get("unknown_id") == unknown_id for component in cost.get("tco_components", [])):
                    continue
                cost.setdefault("tco_components", []).append({
                    "name": f"Unpriced cost {unknown_id}",
                    "kind": unknown_kind(unknown_questions.get(unknown_id, "")),
                    "period": "per_year",
                    "unknown_id": unknown_id,
                    "basis": "declared unknown in the source archive; no amount asserted",
                })
            once, one, three, purchase = recompute(cost)
            cost["price_uah"] = purchase
            cost["upfront_action_cost"] = once
            if cost.get("tco_completeness") is None:
                cost["tco_completeness"] = "lower_bound" if cost.get("unknown_cost_ids") else "complete"
            if cost["tco_completeness"] == "unknown":
                cost["tco_1y"] = None
                cost["tco_3y"] = None
            else:
                cost["tco_1y"] = one
                cost["tco_3y"] = three
    dump(path, doc)
    return doc


def append_unknown(root: Path, unknown: dict):
    path = root / "unknowns.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not any(row.get("unknown_id") == unknown["unknown_id"] for row in rows):
        rows.append(unknown)
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--new-id", required=True)
    parser.add_argument("--do-nothing-unknown", required=True)
    parser.add_argument("--source-zip", type=Path, required=True)
    args = parser.parse_args()
    source = args.source.resolve()
    destination = args.destination.resolve()
    if not source.is_dir():
        raise SystemExit(f"source archive not found: {source}")
    if destination.exists():
        raise SystemExit(f"destination already exists: {destination}")
    source_zip_sha = sha_file(args.source_zip.resolve()) if args.source_zip.is_file() else "MISSING"
    shutil.copytree(source, destination)
    for name in ("brief.json", "options.json", "manifest.json"):
        path = destination / name
        doc = load(path)
        if "research_id" in doc:
            doc["research_id"] = args.new_id
        if name == "manifest.json":
            doc["validator_version"] = "2.1.0"
            doc["skill_version"] = "1.5.0"
        dump(path, doc)
    unknown = {
        "unknown_id": args.do_nothing_unknown,
        "type": "unknown",
        "question": "What manual cleaning consumables, equipment and time would the no-purchase baseline require?",
        "status": "open",
        "priority": "medium",
        "blocking": {"scope": "none", "ids": []},
        "include_in_report": True,
    }
    append_unknown(destination, unknown)
    options_doc = migrate_options(destination, unknown)
    migrate_decision(destination, options_doc)
    manifest = load(destination / "manifest.json")
    manifest["migration"] = {
        "migration_version": "2.1.0",
        "source_archive": source.name,
        "source_zip_sha256": source_zip_sha,
        "migrated_archive": destination.name,
        "migrated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
    }
    dump(destination / "manifest.json", manifest)
    (destination / "MIGRATION.md").write_text(
        "# Migration record\n\n"
        f"- Source archive: \x60{source.name}\x60 (left untouched)\n"
        f"- Migrated archive: \x60{destination.name}\x60\n"
        f"- Source ZIP SHA-256: \x60{source_zip_sha}\x60\n"
        "- Migration version: 2.1.0\n"
        "- Changed: research_id; preliminary chosen_option_id -> leading_option_id and chosen_option_id=null; "
        "outcome=undecided; no_action_reason=preliminary; canonical action option_id/upfront_action_cost; "
        "TCO component kind/period labels, tco_completeness, recomputed TCO; do_nothing totals replaced by an explicit unknown; "
        "comparison/TCO/report wording for do_nothing.\n"
        "- Unchanged: raw captures, source/evidence/claim records, prices, product identity, and the substantive recommendation.\n"
        "- This is a migrated copy, not the original archive. The original remains the historical record.\n",
        encoding="utf-8",
    )
    print(json.dumps({"destination": str(destination), "source_zip_sha256": source_zip_sha}, ensure_ascii=False))


if __name__ == "__main__":
    main()
