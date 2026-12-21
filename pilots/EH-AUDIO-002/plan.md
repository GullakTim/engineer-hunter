# Research plan — EH-AUDIO-002

Purpose: continue the owner's audio project (radio receiver vs digital player) in a new schema 2.2
archive that must satisfy the strict traceability contract, without rewriting EH-AUDIO-001.

1. Carry the owner's intent forward unchanged. The owner still has not chosen between the radio
   receiver and the digital player; both directions are researched independently and the report
   says so explicitly.
2. Treat EH-AUDIO-001 as the previous research base, not as evidence. Re-fetch primary sources;
   copy no price, stock or firmware statement from the old archive.
3. Save every fetch verbatim into `raw/sources/` and record the true HTTP status. A failed fetch
   stays a failed fetch; a page that moved is recorded as moved.
4. Build evidence only from what the saved captures actually say. Where the capture is a summary or
   a truncated page body, the claim is at most PARTIALLY_VERIFIED and the limitation goes into the
   source record.
5. Run the coverage closure discipline from the start: each research question lists the claims, the
   evidence and the source IDs that support it, so schema 2.2 closure holds by construction.
6. Compare Buy / Build / Hybrid for both directions. A Build option stays non-purchasable until the
   BOM, the board revision and the stock evidence are all verified.
7. Keep every unresolved price, compatibility and availability question in `unknowns.jsonl` with a
   concrete next check. Do not invent a number to fill a gap.
8. Ask at most one owner question and only if it changes the result; continue meanwhile.
9. Validate with the 2.5.0 validator, refresh the manifest once at the end, and keep the archive
   reproducible from the saved captures.
