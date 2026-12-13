# Russian-to-Turkish direct versus English-pivot translation

Team: NL Pioneers

## Result

On the complete 1,012-item FLORES+ test set, the pivot achieved a small automatic-score advantage. The supplementary sentence-level paired-bootstrap analysis supports a positive difference on this test set. The LLM preference gap is small. Independent human calibration was not performed, so the required human-validation baseline remains incomplete.

| Route | Corpus BLEU | chrF++ | Items |
| --- | ---: | ---: | ---: |
| Direct | 13.5826 | 43.1358 | 1,012 |
| English pivot | 14.5534 | 44.0741 | 1,012 |

## Who needs this translation?

The motivating use case is Turkish-speaking readers accessing Russian-language public information, such as factual news and travel information. They need names, quantities, conditions and full clauses to survive translation. We compare whether an English intermediate helps preserve those details or creates another opportunity for loss. This is a stated use case, not evidence from a user study. FLORES+ is a general-domain benchmark and does not establish performance for a specialized public-service deployment.

Russian-to-Turkish gives the project two non-English endpoints with different writing systems and grammatical structures. We make no unsupported numerical claim about how rare the pair is. Class-sheet completion was confirmed by the team; pair reservation was not independently audited.

## Scope and controls

- Same facebook/nllb-200-distilled-600M weights for both routes, four beams, no sampling, seed 42.
- Language codes: rus_Cyrl, eng_Latn and tur_Latn. Source tags and forced target tags are set explicitly.
- Direct uses one call per sentence. Pivot uses two calls, with the English intermediate retained.
- Main test: 1,012 aligned devtest items. Development: 997 separate dev items. Fine-tuning examples: 0.
- Detailed review: 100 source-only randomly sampled IDs, seed 8317, frozen with the input checksum.
- Test word count: 19,299 Russian source words and 17,404 Turkish reference words, excluding numbers and standalone punctuation. These are word forms, not model subword tokens.
- Generation cap: 512 new tokens per call. Batch 8 for the first 544 final-run items, then batch 2 for the remaining 468 after memory pressure.
- Model revision: `f8d333a098d19b4fd9a8b18f94170487ad3f821d`.
- Dataset revision: `286d1e920e5ad8cf3a5bbbb5baac111d13d082de`.
- Source CSV SHA256: `8494c61e1613cb017bc5e87b6aaa5041bae3a6e9343080b8d288be84a5fe56c9`.
- Predictions SHA256: `6419f2c2a5b49b8679b7615b05e718b367abbda66a28ab4612899be5cd7f90bc`.

## Supplementary uncertainty analysis

Post-hoc exploratory paired bootstrap, 5,000 resamples, seed 12345. Each resample uses the same sentence IDs for both systems. Intervals below are percentile intervals of pivot-minus-direct score differences. p-values use SacreBLEU paired bootstrap.

| Metric | Pivot minus direct | 95% difference interval | p-value |
| --- | ---: | --- | ---: |
| BLEU | +0.9708 | +0.3093 to +1.6574 | 0.002599 |
| chrF++ | +0.9383 | +0.3363 to +1.5413 | 0.002200 |

This is sentence-level resampling, without a separate model of within-article dependence. The analysis is exploratory and limited to this set/checkpoint. Similarity metrics are not translation-accuracy percentages and do not establish adequacy on every sentence.

## Three-round source-aware LLM review

| Round | Direct preferred | Pivot preferred | Tie | Review | Coverage |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 36 | 38 | 26 | 0 | 100% |
| 2 | 40 | 41 | 19 | 0 | 100% |
| 3 | 38 | 43 | 19 | 0 | 100% |

Round 1 shows the source and blind A/B candidates. Round 2 swaps A/B in a fresh context. Round 3 adds the reference. Round 3 retains the original round-1 A/B order and warns that the reference may itself contain errors. Choices and source-span evidence are preserved. Names, roles, numbers, negation, dates and commitments are the substantive criteria.

There are 13 swap conflicts and 13 reference-round conflicts, with 9 shared items: **17 distinct conflicts**. They are flagged in `CONFLICT_REVIEW.md` and the private adjudication queue. Independent bilingual adjudications completed: **0**. The automated inspection notes do not count as human adjudication.

Decision changes reflect context, ordering and reference sensitivity; they are not a causal estimate of pure position bias. The three contexts use one GPT-6 model family. They are not three different vendors or independent samples. The exact model snapshot and sampling controls were not exposed, limiting judge reproducibility. Confidence values are subjective and uncalibrated.

## Problems encountered and responses

| Problem | Response | Effect / remaining limitation |
| --- | --- | --- |
| CPU-only Torch despite an RTX 4070 | Installed CUDA-enabled Torch in the project environment and restarted on GPU | Earlier CPU outputs excluded from final scores |
| Candidate reached the initial 128-token cap | Reran the entire test at a common 512-token cap | Three direct cap events still remain and are reported |
| GPU memory pressure | Recorded an execution-only batch change from 8 to 2 | Same weights, beam, seed and length limit retained |
| Empty final output | Retained the item and recorded its failure explicitly | One direct empty output remains in corpus scoring |
| Unstable judge decisions | Exported all 17 unique conflicts and inspected error trade-offs automatically | Independent bilingual adjudication remains missing |
| No independent bilingual reviewer | Recorded the baseline gap explicitly | No human decisions or Cohen kappa reported |

The protocol changed during technical execution and is not fully preregistered. The final run reused no outputs from the earlier 128-token attempts. Source/checkpoint/decoding changes were not chosen using test scores or LLM preferences. Full records and archived-attempt details appear in `RUN_RECORDS.md`.

## Failure counts and examples

Direct: 3 of 1,012 outputs reached the generation cap (0.30%). One of those also produced an empty final output (0.10%). Pivot: 0 logged cap events and 0 empty final outputs. These categories overlap and do not measure all semantic errors. Zero technical events does not mean perfect translation accuracy. All 1,012 rows remain in scoring.

The first three input IDs provide illustrative cases without score-based example selection:

- devtest-0: Direct adds a female-sex attribute to four-month-old mice that the Russian source does not specify.
- devtest-1: Direct repeats a name/role construction. The pivot preserves the role relations more cleanly.
- devtest-2: The pivot drops the limitation about people who already developed type 1 diabetes. The English intermediate preserves that clause, locating this loss in the English-to-Turkish step.

Full original examples are in `AUTOMATIC_REPORT.md`. English glosses in the slide deck explain the original Russian/Turkish text and are not extra English model outputs.

## Required human calibration: not performed

The course announcement requires independent bilingual decisions on held-out items, Cohen kappa and inspection of disagreements. The team confirmed no reviewer will be available. Therefore this required component is incomplete. There are 0 independent human decisions and no Cohen kappa estimate. It is unavailable, not zero. Additional LLM contexts and automated code tests do not replace a human decision set.

A blind 100-item form remains available privately if a genuine reviewer becomes available. Such a reviewer must label it without seeing LLM votes or the unblinded conflict dossier. Only after real decisions are recorded can calibration and independent disagreement review be completed.

## Submission and verification

- Class Project 4 sheet: confirmed complete by the team, not independently inspected or modified here.
- Run tables: reconstructed from saved metadata and announcement requirements. Exact lecture-template compliance has not been checked because those slides were not supplied.
- Team identity: NL Pioneers. Other members document their own contributions.
- Optional reverse direction, training/adapters and multi-vendor council are not claimed.

## Reverse-direction limitation

Turkish-to-Russian was not run. Its route ranking could differ because Turkish leaves gender unspecified in pronouns and Russian requires additional grammatical choices. This is a linguistic motivation for future testing, not an observed reverse-direction result.

## Sources

- [FLORES+ dataset card](https://huggingface.co/datasets/openlanguagedata/flores_plus)
- [NLLB model card](https://huggingface.co/facebook/nllb-200-distilled-600M)
- [SacreBLEU paired testing](https://github.com/mjpost/sacrebleu)
- Course Project 4 baseline announcement supplied by the team and inspected in Blackboard.

Full gated CSVs, credentials, private A/B mappings and human forms remain excluded from the public repository. The eight provisional InfoFinland diagnostics are separate from the main experiment. See `THIRD_PARTY_NOTICES.md` for licensing.
