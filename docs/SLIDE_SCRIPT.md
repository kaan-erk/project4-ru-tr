# NL Pioneers: short presentation script

## Slide 1

Turkish readers need reliable access to Russian-language public information. We compared direct translation with an English pivot to see whether the extra step preserves meaning or loses details.

## Slide 2

Across 1,012 test sentences, the pivot scored 0.97 BLEU and 0.94 chrF++ points higher. Both paired-bootstrap confidence intervals are above zero, supporting a small advantage on this test set.

## Slide 3

The LLM only slightly preferred the pivot, and 13 decisions changed in each comparison with Round 1. Nine changed items overlap, leaving 17 distinct conflicts that require bilingual review.

## Slide 4

Both routes can distort meaning: direct added unsupported information, while the pivot omitted an important limitation. The English intermediate preserved that limitation, so we located the loss in the English-to-Turkish step.

## Slide 5

We enabled GPU inference, reran the test with a higher generation cap and reduced batch size to handle memory pressure. All items remain in the scores, but required human calibration and Cohen kappa are still missing.
