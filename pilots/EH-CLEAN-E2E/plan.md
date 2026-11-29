# Research plan — EH-CLEAN-E2E

- Research ID: EH-CLEAN-E2E
- Date: 2026-11-29 (Europe/Kyiv, UTC+2)
- Profile: P2 / R2 / E2 / safety_or_legal=false
- Owner input: IN-001, verbatim Russian brief, 271 bytes, SHA-256 24ed0112544368b38aa20d17e30b9f7ade358d0943b9aac3f392f2dc44e50935
- Delegation: D1 choose_model only; purchase/payment remain D2 owner decisions.

## Question

Which robot vacuum fits a 60 m² apartment with a cat, budget up to 15,000 UAH and a quiet-operation requirement, and is it worth buying now?

## Scope and method

1. Capture current Ukrainian retailer offers and primary manufacturer specifications.
2. Normalize price, stock, declared noise, suction, runtime and dust capacity.
3. Capture consumable prices and replacement intervals; build 1-year and 3-year TCO.
4. Compare at least three active options, including a genuine do_nothing.
5. Separate declared noise from measured noise; do not invent a quiet-mode figure.
6. Make a PRELIMINARY decision if no fresh-context review is available.

## Source strategy

- Primary: Roborock and Xiaomi official product/specification pages.
- Offers: Citrus, Allo, Rozetka, Vencon, Enko, Vodafone, TechnoTochka.
- Consumables: Epicentr, Citrus, Allo, MOYO, mi.ua.
- Independent: Stuff South Africa hands-on review (2026-11-05).
- Rozetka pages were captured with web_fetch and are truncated at 100,000 characters; this is disclosed in sources.jsonl.

## Decision rules

- Hard budget: total upfront <= 15,000 UAH.
- Prefer the lowest 3-year TCO among options that meet the functional need.
- Quietness: only a declared figure is available, so the decision must stay PRELIMINARY and carry a test/return condition.
- Promo timing: the Q7 TF+ 8,499 UAH price is dated to 2026-11-30; without it, the fallback is H40 at 10,212 UAH or do_nothing.
- Never place an order or claim a purchase; the owner must approve payment.

## Stop conditions

- Stop when offers, specifications, consumables and TCO are sufficient for a conditional recommendation.
- Stop if a source requires bypassing a bot challenge or paying for access; record the gap instead.
- Do not mark claims VERIFIED without a fresh-context or subagent review.
