# Project 4 requirement checklist

## Completed technical work

- Non-English endpoints: Russian to Turkish.
- Same 1,012 held-out items and same NLLB checkpoint for direct and English-pivot translation.
- Correct NLLB language/script tags, forced target tag, four beams, recorded seed/date/revisions.
- Saved English intermediate strings.
- Corpus BLEU, chrF++ and exploratory paired-bootstrap analysis.
- Three source-aware blind LLM rounds on the same frozen 100-item subset.
- All 17 distinct conflicting items flagged and exported for review.
- A practical motivating use case and a visible account of technical problems and fixes.
- Run-record tables reconstructed from actual metadata.
- Shared class sheet: reported complete by the team. It was not edited or independently verified here.

## Required components not completed

- Independent bilingual decisions on held-out items: no reviewer available, 0 human decisions.
- Human-versus-LLM Cohen kappa and inspection of human disagreements: not computed.
- Independent bilingual adjudication of the 17 flagged conflicts: 0 completed.

These are baseline requirements in the course announcement, not optional bonuses. Prepared forms, software tests and additional LLM analysis do not replace them. The project must not be described as satisfying every baseline.

## Verification boundary

The full 90-minute lecture slides and their exact record-table template were not provided. The tables here cover the fields named in the announcement, without claiming exact template compliance. Language-pair reservation/rarity was not independently checked in the class sheet.

## Optional work not claimed

Reverse direction, tagged-model training/adapters, Jev, multi-vendor judge council, fact graphs, subtitle experiments and cross-group testing were not performed. Three contexts of one model family are not a multi-vendor council.
