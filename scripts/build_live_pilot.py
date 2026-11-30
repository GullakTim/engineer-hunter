#!/usr/bin/env python3
"""Build the EH-LIVE-001 archive from the captured live pages."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "pilots" / "EH-LIVE-001"
# Historical generator: its generated text predates the Qwen review, the OutOfStock
# correction and the refreshed manifest. Do not regenerate or treat it as final.
if (ROOT / "reviews").is_dir():
    raise SystemExit(
        "EH-LIVE-001 now contains independent review artifacts; refusing to overwrite the "
        "hand-integrated archive. Rebuild only after deliberately removing reviews/."
    )
# Preserved archive-construction timestamp from the original 2026-11-30 build.
# Exact per-stage and per-fetch times were not preserved; do not invent them.
BUILT_AT = "2026-11-30T07:58:34Z"
NOW = BUILT_AT
RESEARCH_ID = "EH-LIVE-001"
TIMESTAMP_POLICY = (
    "Archive construction time is preserved. Exact source-fetch and stage times were not preserved; "
    "source captured_at values are approximate at archive build, and pipeline stage times are unknown."
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path: Path, value) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def jsonl(path: Path, rows) -> None:
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")


ROOT.mkdir(parents=True, exist_ok=True)
for sub in ("raw/inputs", "raw/sources", "analysis", "logs"):
    (ROOT / sub).mkdir(parents=True, exist_ok=True)
raw_input = ROOT / "raw/inputs/IN-001.txt"

source_specs = [
    ("S-001", "Citrus Q7 TF+ White 1141767 offer", "https://citrus.ua/roboty-uborshhiki/robot-pilosos-roborock-q7-tfplus-white-794399.html", "Price, stock, product identity", "retailer", "secondary", "citrus", "HTML retrieved by the harness web_fetch; response truncated at 100000 characters; JSON-LD retained."),
    ("S-002", "Roborock Q7 TF+ official product page", "https://www.roborock.sg/products/q7-tf-plus", "Suction, anti-tangle, tank, noise, runtime", "manufacturer", "primary", "roborock", "HTML retrieved by the harness web_fetch; response truncated at 100000 characters."),
    ("S-003", "Enko Xiaomi Robot Vacuum H40 offer", "https://enko.ua/p/robot-pilosos-xiaomi-robot-vacuum-h40", "Price, stock, declared noise/runtime/dust capacity", "retailer", "secondary", "enko", "HTML retrieved by the harness web_fetch; response truncated at 100000 characters; JSON-LD retained."),
    ("S-004", "Xiaomi Robot Vacuum H40 official specifications", "https://www.mi.com/global/product/xiaomi-robot-vacuum-h40/specs/", "Suction, anti-tangle, mop hardware", "manufacturer", "primary", "xiaomi", "HTML retrieved by the harness web_fetch; response truncated at 100000 characters."),
]
sources = []
for sid, title, locator, scope, stype, authority, group, policy in source_specs:
    artifact = ROOT / "raw/sources" / (sid + ".html")
    sources.append({
        "source_id": sid, "title": title, "locator": locator, "scope": scope,
        "access_method": "web_fetch", "captured_at": NOW, "captured_at_precision": "approximate", "retrieval_status": "ok",
        "coverage": "partial", "source_type": stype, "authority": authority,
        "independence_group": group, "artifact_path": artifact.relative_to(ROOT).as_posix(),
        "artifact_sha256": sha(artifact), "capture_policy": policy + " Exact fetch time was not preserved; captured_at is the archive construction time and is approximate.",
        "query_or_request": "product/specification page", "freshness_status": "current",
    })

evidence = [
    {"evidence_id": "E-001", "source_id": "S-001", "kind": "offer", "locator": "JSON-LD Product/offers",
     "excerpt_or_observation": "Product 1141767; price 8499 UAH; availability schema.org/InStock; seller Citrus.",
     "context": "Citrus page captured 2026-11-30; promo price may expire and stock is not reserved.",
     "captured_at": NOW, "captured_at_precision": "approximate", "applicability": {"status": "current", "region": "UA"}, "price": 8499, "currency": "UAH"},
    {"evidence_id": "E-002", "source_id": "S-002", "kind": "quote", "locator": "Highlights / specification list",
     "excerpt_or_observation": "10,000 Pa; Dual Anti-Tangle System; 280 ml water tank (Q7 TF+); 65 dB; 150 min runtime.",
     "context": "Manufacturer page, global; the page is Singapore-oriented and does not prove Ukrainian warranty.",
     "captured_at": NOW, "captured_at_precision": "approximate", "applicability": {"status": "current", "region": "Global"}},
    {"evidence_id": "E-003", "source_id": "S-003", "kind": "offer", "locator": "Title, meta description, JSON-LD",
     "excerpt_or_observation": "Price 10 212 UAH; InStock; declared 70 dB, 0.4 L dust capacity, 180 min runtime.",
     "context": "Enko page captured 2026-11-30; retailer declares specifications and stock.",
     "captured_at": NOW, "captured_at_precision": "approximate", "applicability": {"status": "current", "region": "UA"}, "price": 10212, "currency": "UAH"},
    {"evidence_id": "E-004", "source_id": "S-004", "kind": "quote", "locator": "Meta description and specification text",
     "excerpt_or_observation": "10,000 Pa suction; multidimensional anti-tangle technology; mop pad and charging/mop-cleaning dock listed.",
     "context": "Xiaomi global specification page; no independent measurement.",
     "captured_at": NOW, "captured_at_precision": "approximate", "applicability": {"status": "current", "region": "Global"}},
]

claims = [
    {"claim_id": "C-001", "type": "FACT", "status": "ACCEPTED", "statement": "The operator-provided brief asks for a robot vacuum for a 48 m2 apartment with laminate and tile, long hair, budget up to 12,000 UAH, anti-tangle and mopping.", "scope": "IN-001, 2026-11-30", "origin": "owner", "method": "reported", "decision_relevant": True, "numeric_claim": True, "evidence_ids": [], "owner_input_id": "IN-001", "applicability": {"status": "current", "region": "UA"}},
    {"claim_id": "C-002", "type": "OBSERVATION", "status": "ACCEPTED", "statement": "The brief delegates model selection only; purchase and payment remain owner decisions.", "scope": "IN-001, D1 delegation", "origin": "owner", "method": "reported", "decision_relevant": True, "numeric_claim": False, "evidence_ids": [], "owner_input_id": "IN-001", "applicability": {"status": "current", "region": "UA"}},
    {"claim_id": "C-010", "type": "FACT", "status": "PARTIALLY_VERIFIED", "statement": "Citrus lists Roborock Q7 TF+ White (1141767) at 8,499 UAH with schema.org InStock on the capture date.", "scope": "Citrus offer, 2026-11-30", "origin": "external", "method": "observed", "decision_relevant": True, "numeric_claim": True, "evidence_ids": ["E-001"], "applicability": {"status": "current", "region": "UA"}},
    {"claim_id": "C-011", "type": "FACT", "status": "PARTIALLY_VERIFIED", "statement": "Roborock specifies Q7 TF+ at 10,000 Pa, 65 dB, 280 ml water tank, 150 min runtime and Dual Anti-Tangle technology.", "scope": "Manufacturer page, global", "origin": "external", "method": "observed", "decision_relevant": True, "numeric_claim": True, "evidence_ids": ["E-002"], "applicability": {"status": "current", "region": "Global"}},
    {"claim_id": "C-012", "type": "FACT", "status": "PARTIALLY_VERIFIED", "statement": "Enko lists Xiaomi Robot Vacuum H40 at 10,212 UAH, in stock, with declared 70 dB, 0.4 L dust capacity and 180 min runtime.", "scope": "Enko offer, 2026-11-30", "origin": "external", "method": "observed", "decision_relevant": True, "numeric_claim": True, "evidence_ids": ["E-003"], "applicability": {"status": "current", "region": "UA"}},
    {"claim_id": "C-013", "type": "FACT", "status": "PARTIALLY_VERIFIED", "statement": "Xiaomi specifies H40 at 10,000 Pa with multidimensional anti-tangle technology and includes a mop pad and mop-cleaning dock.", "scope": "Manufacturer specification page, global", "origin": "external", "method": "observed", "decision_relevant": True, "numeric_claim": True, "evidence_ids": ["E-004"], "applicability": {"status": "current", "region": "Global"}},
    {"claim_id": "C-020", "type": "INFERENCE", "status": "PARTIALLY_VERIFIED", "statement": "The known 1-year and 3-year lower-bound cash outlay is 8,499 UAH for Q7 TF+ and 10,212 UAH for H40; consumables and repair are unknown, so these are not complete TCO figures.", "scope": "Live comparison, Ukraine, 2026-11-30", "origin": "agent", "method": "calculated", "decision_relevant": True, "numeric_claim": True, "evidence_ids": ["E-001", "E-003"], "reasoning": "Purchase prices only; no consumable, energy or repair cost is asserted.", "applicability": {"status": "current", "region": "UA"}},
    {"claim_id": "C-021", "type": "INFERENCE", "status": "PARTIALLY_VERIFIED", "statement": "Q7 TF+ has a 1,713 UAH lower upfront cost than H40; the pages separately declare 65 dB for Q7 TF+ and 70 dB for H40, but those values come from different sources and conditions and are not a like-for-like comparison.", "scope": "Live comparison, manufacturer and retailer declarations", "origin": "agent", "method": "calculated", "decision_relevant": True, "numeric_claim": True, "evidence_ids": ["E-001", "E-002", "E-003"], "reasoning": "10,212 minus 8,499 equals 1,713. The 65 dB and 70 dB declarations are not established as measured under the same conditions, so no noise advantage is inferred.", "applicability": {"status": "current", "region": "UA"}},
]

unknowns = [
    {"unknown_id": "U-001", "type": "unknown", "question": "What is the actual noise level of each robot in the owner's 48 m2 apartment, especially at night?", "status": "open", "priority": "high", "blocking": {"scope": "none", "ids": []}, "include_in_report": True},
    {"unknown_id": "U-002", "type": "unknown", "question": "What will filters, brushes, bags, mop pads and out-of-warranty repair cost over three years in Ukraine?", "status": "open", "priority": "high", "blocking": {"scope": "none", "ids": []}, "include_in_report": True},
    {"unknown_id": "U-003", "type": "unknown", "question": "What manual sweeping, mopping, consumable and time cost would the do-nothing baseline incur?", "status": "open", "priority": "medium", "blocking": {"scope": "none", "ids": []}, "include_in_report": True},
    {"unknown_id": "U-004", "type": "unknown", "question": "Is the observed Q7 TF+ price and stock still valid at checkout, and what Ukrainian warranty/service applies?", "status": "open", "priority": "high", "blocking": {"scope": "none", "ids": []}, "include_in_report": True},
]

options = {"schema_version": "2.0", "research_id": RESEARCH_ID, "currency": "UAH", "observed_at": NOW, "options": [
    {"option_id": "O-001", "class": "buy", "status": "shortlisted", "label": "Roborock Q7 TF+ White", "summary": "8,499 UAH; 10,000 Pa; declared Dual Anti-Tangle and 280 ml mop tank; declared 65 dB.", "key_claim_ids": ["C-010", "C-011", "C-020", "C-021"], "unknown_ids": ["U-001", "U-002", "U-004"],
     "attributes": [
         {"name": "suction", "value": 10000, "unit": "Pa", "status": "known", "explanation": "Manufacturer declaration."},
         {"name": "noise", "value": 65, "unit": "dB", "status": "known", "explanation": "Manufacturer declaration; not a home measurement."},
         {"name": "water_tank", "value": 280, "unit": "ml", "status": "known", "explanation": "Manufacturer declaration for Q7 TF+."},
     ],
     "cost_model": {"currency": "UAH", "price_uah": 8499, "upfront_action_cost": 8499, "tco_1y": 8499, "tco_3y": 8499, "tco_completeness": "lower_bound",
         "tco_components": [
             {"name": "purchase", "kind": "purchase", "amount": 8499, "period": "once", "basis": "Citrus offer 2026-11-30"},
             {"name": "consumables and repair", "kind": "consumables", "period": "per_year", "unknown_id": "U-002", "basis": "not priced in this run"},
         ], "tco_assumptions": ["purchase at the observed Citrus price", "consumables, energy and repair are not included", "no inflation adjustment"], "unknown_cost_ids": ["U-002"], "tco_basis": "known purchase only; therefore a lower bound, not a complete TCO"}},
    {"option_id": "O-002", "class": "buy", "status": "shortlisted", "label": "Xiaomi Robot Vacuum H40", "summary": "10,212 UAH; 10,000 Pa; declared anti-tangle and mop hardware; declared 70 dB.", "key_claim_ids": ["C-012", "C-013", "C-020", "C-021"], "unknown_ids": ["U-001", "U-002"],
     "attributes": [
         {"name": "suction", "value": 10000, "unit": "Pa", "status": "known", "explanation": "Manufacturer declaration."},
         {"name": "noise", "value": 70, "unit": "dB", "status": "known", "explanation": "Retailer-declared value; not a home measurement."},
         {"name": "runtime", "value": 180, "unit": "min", "status": "known", "explanation": "Retailer-declared value."},
         {"name": "dust_capacity", "value": 0.4, "unit": "L", "status": "known", "explanation": "Retailer-declared value."},
     ],
     "cost_model": {"currency": "UAH", "price_uah": 10212, "upfront_action_cost": 10212, "tco_1y": 10212, "tco_3y": 10212, "tco_completeness": "lower_bound",
         "tco_components": [
             {"name": "purchase", "kind": "purchase", "amount": 10212, "period": "once", "basis": "Enko offer 2026-11-30"},
             {"name": "consumables and repair", "kind": "consumables", "period": "per_year", "unknown_id": "U-002", "basis": "not priced in this run"},
         ], "tco_assumptions": ["purchase at the observed Enko price", "consumables, energy and repair are not included", "no inflation adjustment"], "unknown_cost_ids": ["U-002"], "tco_basis": "known purchase only; therefore a lower bound, not a complete TCO"}},
    {"option_id": "O-003", "class": "do_nothing", "status": "shortlisted", "label": "Do nothing now", "summary": "No purchase; cash outlay is zero, but manual cleaning effort, consumables, noise and time are unknown, not a zero-cost or silent baseline.", "key_claim_ids": [], "unknown_ids": ["U-001", "U-003"],
     "attributes": [{"name": "noise", "value": None, "unit": "dB", "status": "unknown", "explanation": "No robot is purchased; manual cleaning noise was not measured and is not a 0 dB performance claim."}],
     "cost_model": {"currency": "UAH", "price_uah": 0, "upfront_action_cost": 0, "tco_1y": None, "tco_3y": None, "tco_completeness": "unknown",
         "tco_components": [
             {"name": "no purchase", "kind": "purchase", "amount": 0, "period": "once", "basis": "no device is purchased"},
             {"name": "manual cleaning consumables and effort", "kind": "other", "period": "once", "unknown_id": "U-003", "basis": "not measured; explicit unknown rather than zero"},
         ], "tco_assumptions": ["no device is purchased", "manual cleaning time, consumables, equipment and noise are unknown"], "unknown_cost_ids": ["U-003"], "tco_basis": "cash outlay zero; total ownership cost unknown, not a numeric zero-cost advantage"}},
]}

decision = {"schema_version": "2.0", "decision_id": "DEC-001", "created_at": NOW, "updated_at": NOW, "status": "PRELIMINARY", "mode": "action", "outcome": "undecided",
    "summary": "Preliminary lead: Roborock Q7 TF+ at 8,499 UAH, 1,713 UAH cheaper than H40 on known cash outlay. Declared noise is 65 dB for Q7 and 70 dB for H40 from different sources; no like-for-like noise advantage is established. Consumables and service are unknown. Owner must approve the purchase after a stock/price check.",
    "chosen_option_id": None, "leading_option_id": "O-001", "confidence": "medium", "decided_at": None,
    "decision_right": {"level": "D1", "authority": "agent", "basis": "owner_input", "owner_input_id": "IN-001", "scope": "choose_model", "rationale": "The brief asks for a model recommendation within 12,000 UAH; it does not delegate purchase."},
    "action_authority": {"level": "D2", "authority": "owner", "rationale": "Payment and order placement remain owner decisions."},
    "action_gate": "requires_owner_decision",
    "action": {"type": "buy", "option_id": "O-001", "currency": "UAH", "upfront_action_cost": 8499, "description": "Owner may buy Q7 TF+ White from Citrus at 8,499 UAH after confirming stock, final price and delivery."},
    "conditions": [
        {"condition_id": "K-001", "text": "Owner explicitly approves spending 8,499 UAH and placing the order.", "status": "open", "verification": "explicit owner confirmation; no order without it", "owner_required": True},
        {"condition_id": "K-002", "text": "Citrus confirms the white Q7 TF+ is in stock, the checkout price is 8,499 UAH and delivery is available.", "status": "open", "verification": "dated checkout or stock confirmation", "owner_required": False},
        {"condition_id": "K-003", "text": "If Q7 stock or price fails, choose H40 at 10,212 UAH or do nothing; do not silently pay a higher price.", "status": "open", "verification": "recheck Enko and the owner's budget", "owner_required": True},
    ],
    "blocking_unknown_ids": ["U-001", "U-002"], "claim_ids": ["C-010", "C-011", "C-012", "C-013", "C-020", "C-021"],
    "residual_risks": ["Declared 65/70 dB may not reflect the owner's apartment.", "The 8,499 UAH offer may expire or be out of stock; stock is not reserved.", "Long-hair performance is supported by manufacturer claims, not a home test.", "Consumables and repair are not priced; the 1y/3y figures are lower bounds.", "Ukrainian warranty and service were not verified."],
    "no_action_reason": "preliminary"}

brief = {"schema_version": "2.0", "brief_version": 1, "research_id": RESEARCH_ID, "created_at": NOW, "updated_at": NOW, "story_raw": {"input_id": "IN-001"},
    "need_statement": "Choose a robot vacuum for a 48 m2 apartment with laminate and tile, long hair, budget up to 12,000 UAH, prioritizing anti-tangle and mopping; say whether to buy now.",
    "target": {"name": "Robot vacuum for 48 m2 hard floors with long hair"},
    "objective": "Compare current Ukrainian offers, separate declared specifications from evidence, and give a preliminary buy/wait recommendation without purchasing.",
    "owner_inputs": [{"input_id": "IN-001", "kind": "initial_brief", "received_at": NOW, "language": "ru", "raw_path": "raw/inputs/IN-001.txt", "raw_sha256": sha(raw_input), "bytes": raw_input.stat().st_size, "verbatim": True, "extraction": None, "question_id": None, "answer_type": None, "answer_value": None, "delegation": {"level": "D1", "scope": "choose_model", "bounds": ["purchase remains D2", "budget <= 12000 UAH"], "owner_input_id": "IN-001"}, "risk_acceptance": None, "directive": None, "supersedes": None, "batch_id": "B-001", "affected_ids": ["need_statement"], "impact_id": None}],
    "fields": {"budget": 12000, "currency": "UAH", "region": "UA", "room_area_m2": 48, "has_pets": False, "floor_types": ["laminate", "tile"], "long_hair": True},
    "constraints": ["budget <= 12000 UAH", "anti-tangle brush", "mopping capability"],
    "success_criteria": ["compare at least three active options", "show 1-year and 3-year lower-bound cash outlay", "separate declared noise from measurement"],
    "risk": {"class": "R2", "rationale": "Ready-made consumer device; no safety or legal decision.", "evidence_regime": "E2", "safety_or_legal": False, "risk_authority": "owner", "confirmed_by": "operator"},
    "thresholds": {"status": "unconfigured", "p0_purchase": None, "p1_purchase": None, "r2_financial": None, "r3_financial": None}, "status": "decision_ready"}

coverage = {"schema_version": "2.0", "research_id": RESEARCH_ID, "generated_at": NOW, "questions": [
    {"question_id": "Q-001", "question": "What does the owner need and what authority is delegated?", "criterion": "The brief records the owner facts without inventing consent.", "bar": "Room, floor types, long hair, budget and D1 choose_model are explicit.", "priority": "critical", "status": "PASS", "source_ids": [], "evidence_ids": [], "claim_ids": ["C-001", "C-002"], "notes": "Operator-provided live test brief; purchase remains D2."},
    {"question_id": "Q-002", "question": "Which models have current Ukrainian offers within 12,000 UAH?", "criterion": "At least two non-do_nothing options have a dated price and stock status.", "bar": "Dated retailer capture with numeric price.", "priority": "critical", "status": "PARTIAL", "source_ids": ["S-001", "S-003"], "evidence_ids": ["E-001", "E-003"], "claim_ids": ["C-010", "C-012"], "notes": "Both offers are in stock on the captured page, but no checkout was performed."},
    {"question_id": "Q-003", "question": "Do the candidates address long hair and mopping?", "criterion": "Compare manufacturer/retailer declarations for anti-tangle and mopping.", "bar": "Primary product page plus retailer declaration.", "priority": "high", "status": "PARTIAL", "source_ids": ["S-002", "S-003", "S-004"], "evidence_ids": ["E-002", "E-003", "E-004"], "claim_ids": ["C-011", "C-013"], "notes": "Both declare anti-tangle and mopping hardware; no home test or independent measurement."},
    {"question_id": "Q-004", "question": "What is the known 1-year and 3-year cash outlay?", "criterion": "Every active option has totals derived from components, and unknowns are not converted to zero.", "bar": "Purchase plus explicit unknown consumables; totals labelled lower bound.", "priority": "high", "status": "PARTIAL", "source_ids": ["S-001", "S-003"], "evidence_ids": ["E-001", "E-003"], "claim_ids": ["C-020"], "notes": "8,499 vs 10,212 UAH lower bound; consumables, energy and repair excluded."},
    {"question_id": "Q-005", "question": "What conditions change the preliminary recommendation?", "criterion": "Name the owner approval, stock/price check and fallback.", "bar": "Conditions and residual risks are recorded in decision.json.", "priority": "high", "status": "PARTIAL", "source_ids": ["S-001", "S-003"], "evidence_ids": ["E-001", "E-003"], "claim_ids": ["C-010", "C-012", "C-020"], "notes": "Q7 lead is conditional on stock, checkout price and owner approval."},
], "owner_questions": []}

manifest = {"schema_version": "2.0", "validator_version": "2.1.0", "skill_version": "1.5.0", "research_id": RESEARCH_ID, "researcher_id": "agent:deepseek-v4.1-flash",
    "target": {"name": "Robot vacuum for 48 m2 hard floors with long hair"}, "created_at": NOW, "updated_at": NOW, "research_status": "PARTIAL", "profile": "P2", "support_scope": "P2_READY_DEVICE_PILOT",
    "progress": {"stage": "S6", "completed_steps": ["S0", "S1", "S2", "S3", "S4", "S5", "S6"], "remaining_steps": [], "next_action": {"type": "owner_decision", "description": "Owner confirms stock, final price and purchase of O-001; otherwise choose H40 or do_nothing."}, "waiting_for_user": None, "last_impact_id": None, "stale_evidence_ids": [], "updated_at": NOW},
    "timestamp_policy": TIMESTAMP_POLICY,
    "pipeline": [
        {"stage": "scope", "status": "completed", "started_at": None, "finished_at": None, "time_precision": "unknown", "notes": "Operator-provided live P2 brief; R2/E2; D1 choose_model; purchase remains D2. Exact time was not preserved; order only."},
        {"stage": "plan", "status": "completed", "started_at": None, "finished_at": None, "time_precision": "unknown", "notes": "Planned current offers, anti-tangle/mop declarations, lower-bound TCO and a no-purchase baseline. Exact time was not preserved; order only."},
        {"stage": "tool_preflight", "status": "completed", "started_at": None, "finished_at": None, "time_precision": "unknown", "notes": "Checked web_fetch, Python and PowerShell; no browser or fresh reviewer. Exact time was not preserved; order only."},
        {"stage": "reconnaissance", "status": "completed", "started_at": None, "finished_at": None, "time_precision": "unknown", "notes": "Captured Citrus Q7, Roborock Q7, Enko H40 and Xiaomi H40 specs; 4 sources. Exact time was not preserved; order only."},
        {"stage": "normalization", "status": "completed", "started_at": None, "finished_at": None, "time_precision": "unknown", "notes": "Normalized UAH prices, stock and declared specifications; recorded raw hashes. Exact time was not preserved; order only."},
        {"stage": "analysis", "status": "completed", "started_at": None, "finished_at": None, "time_precision": "unknown", "notes": "Built two buy options plus do_nothing; TCO lower bounds only; no unknown-as-zero. Exact time was not preserved; order only."},
        {"stage": "claim_verification", "status": "partial", "started_at": None, "finished_at": None, "time_precision": "unknown", "notes": "External claims remain PARTIALLY_VERIFIED; no fresh-context reviewer and no independent measurement. Exact time was not preserved; order only."},
        {"stage": "archive", "status": "completed", "started_at": None, "finished_at": None, "time_precision": "unknown", "notes": "Wrote schema 2.0 brief, claims, evidence, options, decision and coverage. Exact time was not preserved; order only."},
        {"stage": "report", "status": "completed", "started_at": None, "finished_at": None, "time_precision": "unknown", "notes": "Owner-facing report with conditions, unknown costs and limitations. Exact time was not preserved; order only."},
    ], "artifacts": []}

dump(ROOT / "brief.json", brief)
dump(ROOT / "coverage.json", coverage)
dump(ROOT / "options.json", options)
dump(ROOT / "decision.json", decision)
dump(ROOT / "manifest.json", manifest)
jsonl(ROOT / "sources.jsonl", sources)
jsonl(ROOT / "evidence.jsonl", evidence)
jsonl(ROOT / "claims.jsonl", claims)
jsonl(ROOT / "unknowns.jsonl", unknowns)

dump(ROOT / "tool-preflight.json", {"schema_version": "2.0", "platform": "Windows 11; PowerShell; Python 3.12.8; DeepSeek Harness", "checked_at": NOW, "capabilities": [
    {"capability": "web_fetch", "status": "AVAILABLE_VERIFIED", "verification_method": "Fetched four product/specification pages.", "observed_result": "HTTP 200; HTML truncated at 100000 characters; raw text saved."},
    {"capability": "python", "status": "AVAILABLE_VERIFIED", "verification_method": "python --version and validation runs.", "observed_result": "Python 3.12.8."},
    {"capability": "powershell", "status": "AVAILABLE_VERIFIED", "verification_method": "Ran the archive builder and validator.", "observed_result": "Commands returned normally."},
    {"capability": "browser", "status": "UNAVAILABLE", "reason": "No automation-capable browser was used."},
    {"capability": "fresh_context_review", "status": "UNAVAILABLE", "reason": "No separate fresh-context reviewer or authorized subagent was available."},
    {"capability": "live_checkout", "status": "UNAVAILABLE", "reason": "Requires owner payment data and D2 authorization; deliberately not attempted."},
    {"capability": "purchase", "status": "NOT_REQUIRED", "reason": "Purchase remains the owner's decision."},
]})

(ROOT / "README.md").write_text("# EH-LIVE-001 — live P2 exercise\n\nThis is a post-fix live run on an operator-provided P2 brief. It is not a real buyer's authorized purchase and it is not an independent review. Sources were fetched on 2026-11-30; the archive is research-PARTIAL and its decision is PRELIMINARY.\n", encoding="utf-8")
(ROOT / "plan.md").write_text("# Plan\n\n1. Capture current Q7 TF+ and H40 offers and primary specifications.\n2. Separate declared values from measured/verified facts.\n3. Compute a lower-bound 1y/3y cash outlay; keep unknown consumables unknown.\n4. Compare anti-tangle, mopping, price and noise uncertainty.\n5. Issue a preliminary recommendation with owner conditions.\n", encoding="utf-8")
(ROOT / "analysis/comparison.md").write_text("# Comparison\n\n| | Q7 TF+ | H40 | Do nothing |\n|---|---|---|---|\n| Known cash outlay | 8,499 UAH | 10,212 UAH | 0 UAH device cash |\n| 3-year lower bound | 8,499 UAH | 10,212 UAH | Unknown |\n| Declared suction | 10,000 Pa | 10,000 Pa | N/A |\n| Declared noise | 65 dB | 70 dB | Unknown, not 0 dB |\n| Anti-tangle | Dual Anti-Tangle (declared) | Multidimensional (declared) | N/A |\n| Mopping | 280 ml tank (declared) | mop pad + dock (declared) | manual |\n\nThe Q7 is cheaper on known cash. The pages declare 65 dB for Q7 and 70 dB for H40, but they are not like-for-like measurements; no noise advantage is established. H40 is 1,713 UAH more expensive before consumables.\n", encoding="utf-8")
(ROOT / "analysis/tco.md").write_text("# Lower-bound cash outlay\n\n| Option | Purchase | Consumables/repair | 1y known | 3y known |\n|---|---:|---|---:|---:|\n| Q7 TF+ | 8,499 | Unknown U-002 | 8,499 | 8,499 |\n| H40 | 10,212 | Unknown U-002 | 10,212 | 10,212 |\n| Do nothing | 0 device cash | Unknown U-003 | Unknown | Unknown |\n\nThese are lower bounds, not complete TCO. Electricity, filters, brushes, bags, mop pads, repair and inflation are not included. Do-nothing total cost is unknown, not 0 UAH.\n", encoding="utf-8")
(ROOT / "logs/run-metadata.md").write_text("# Live run metadata\n\n- Run ID: EH-LIVE-001\n- Date: 2026-11-30, Europe/Kyiv (UTC+2)\n- Model: deepseek-v4.1-flash\n- Provider/runtime: DeepAI Code / DeepSeek Harness\n- Task: operator-provided P2 consumer selection; no real buyer identity or payment data.\n- Tools: web_fetch, file reads/writes, Python 3.12.8, PowerShell.\n- Review: none; no fresh-context reviewer available. Do not claim independent verification.\n- Purchase: not attempted.\n- Limits: HTML responses truncated at 100000 characters; no JavaScript-rendered checkout; no home noise measurement; no consumable price capture.\n", encoding="utf-8")
(ROOT / "report.md").write_text("# Робот-пылесос до 12 000 грн: предварительная рекомендация\n\n## 0. Краткий ответ\n\nПредварительный лидер — Roborock Q7 TF+ White за 8 499 грн: он дешевле Xiaomi H40 на 1 713 грн по известным денежным затратам. Заявленные 65 дБ и 70 дБ взяты из разных источников и не сопоставимы как измерение; доказанного преимущества Q7 по шуму нет. Это **не** окончательный выбор и **не** разрешение на покупку: статус PRELIMINARY, ведущий вариант O-001, решение о покупке остаётся за владельцем.\n\n## 1. Задача и границы\n\nЗапрос: квартира 48 м², ламинат и плитка, длинные волосы, бюджет до 12 000 грн, важны защита от запутывания волос и мытьё полов. Это операторский live-тест, а не подтверждённый заказ реального покупателя. Покупка, оплата и проверка checkout не выполнялись.\n\n## 2. Что подтверждено\n\n- Citrus на 2026-11-30 показывает Q7 TF+ White (1141767) за 8 499 грн и schema.org InStock.\n- Enko на 2026-11-30 показывает H40 за 10 212 грн и InStock.\n- Roborock заявляет для Q7 TF+ 10 000 Pa, Dual Anti-Tangle, бак 280 мл, 65 дБ и 150 мин.\n- Xiaomi заявляет для H40 10 000 Pa, anti-tangle и mop pad; Enko дополнительно указывает 70 дБ, 0,4 л и 180 мин.\n\nВсе внешние утверждения имеют статус PARTIALLY_VERIFIED: страницы открыты и сохранены, но независимого измерения или свежего ревью нет.\n\n## 3. Сравнение\n\nQ7 TF+ выигрывает по известным денежным затратам (8 499 против 10 212 грн). Заявленные 65 дБ и 70 дБ остаются отдельными заявлениями разных страниц; сопоставимого измерения нет, поэтому преимущество по шуму не утверждается. Оба варианта заявляют anti-tangle и мытьё. H40 имеет больший заявленный пылесборник (0,4 л) и большее время работы (180 мин), но это retailer/manufacturer declarations, а не проверенные измерения.\n\n## 4. Стоимость владения\n\n1 год и 3 года показаны как **нижняя граница**: 8 499 грн для Q7 и 10 212 грн для H40. Расходники, электричество, ремонт и инфляция не учтены; U-002 остаётся Unknown. Для бездействия денежные затраты на устройство равны 0, но время, расходники, шум и износ Unknown (U-003); это не «нулевая стоимость» и не «0 дБ».\n\n## 5. Условия и риск\n\nПеред покупкой владелец должен явно одобрить 8 499 грн; проверить наличие, финальную цену и доставку Citrus; при провале — рассмотреть H40 за 10 212 грн или бездействие. Заявленные 65/70 дБ могут не соответствовать квартире; длинные волосы проверяются только бытовым тестом. Гарантия и сервис в Украине не проверены.\n\n## 6. Ограничения\n\nНет независимого fresh-context review, нет полного транскрипта диалога, нет checkout, нет измерения шума, нет цен на расходники. HTML обрезан на 100 000 символов. Оригинальные пилоты EH-PILOT-001 и EH-CLEAN-E2E не изменялись.\n\n## 7. Решение\n\nDEC-001: PRELIMINARY; leading O-001; chosen null; outcome undecided; action_gate requires_owner_decision. Рекомендация: Q7 TF+ как лучший известный компромисс, но только после подтверждения цены/наличия и явного решения владельца.\n\n## 8. Следующий шаг\n\nВладелец проверяет наличие и финальную цену Q7 TF+, подтверждает бюджет и только затем решает, покупать ли. Если Q7 недоступен или цена выросла — вернуться к H40 или бездействию; не считать заявленный шум измеренным.\n", encoding="utf-8")
print(ROOT)
