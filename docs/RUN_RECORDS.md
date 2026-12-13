# Run records

These tables reconstruct the fields explicitly required in the course announcement from saved metadata. The exact record-table layout in the 90-minute lecture/project brief has not been supplied or independently checked. Do not claim this is a verbatim copy of that template.

## Final scored run

| Route | Items | Model calls per sentence | Beams | Seed | BLEU | chrF++ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | 1,012 | 1 | 4 | 42 | 13.5826 | 43.1358 |
| English pivot | 1,012 | 2 | 4 | 42 | 14.5534 | 44.0741 |

Shared final-run start: `2026-12-13T18:27:50.925166+00:00`. Route-specific end times were not recorded and are not invented.

Model revision: `f8d333a098d19b4fd9a8b18f94170487ad3f821d`.
Dataset revision: `286d1e920e5ad8cf3a5bbbb5baac111d13d082de`.
Input SHA256: `8494c61e1613cb017bc5e87b6aaa5041bae3a6e9343080b8d288be84a5fe56c9`.
Output SHA256: `6419f2c2a5b49b8679b7615b05e718b367abbda66a28ab4612899be5cd7f90bc`.

The tokenizer uses the source language code and generation forces the target language code. Sampling is disabled. The English intermediate is stored for every pivot item. Limits apply equally to both routes.

## Earlier technical attempts excluded from final scores

| Attempt | Recorded start (UTC) | Saved items | Device | New-token cap | Disposition |
| --- | --- | ---: | --- | ---: | --- |
| cpu_initial_run | 2026-12-13T18:13:09.583028+00:00 | 20 | cpu | 128 | stopped_for_cuda_backend |
| gpu_sequential_initial_run | 2026-12-13T18:21:14.196731+00:00 | 123 | cuda | 128 | stopped_for_batched_execution |
| failed_cap128_run | 2026-12-13T18:23:43.297398+00:00 | 544 | cuda | 128 | interrupted |

## Execution changes and limitations

- CPU-only Torch initially prevented GPU use. Installing CUDA-enabled Torch enabled the existing RTX 4070. CPU results were kept separate.
- The initial 128-token run stopped after 544 saved items. The complete test was restarted at 512 new tokens for all routes before scoring.
- Memory pressure led to a recorded execution-only change from batch 8 to batch 2 after 544 completed items in the final run.
- At the 842-item continuation point, empty-output handling was changed to retain and flag a model failure rather than excluding the item. Previously saved items contained no empty outputs.
- Final scores retain all 1,012 items, including three direct cap events and one empty direct output within those events.
- This is not a fully preregistered experiment. No score- or judge-based selection was used to choose these technical fixes.

## Judge records

The same frozen 100 IDs appear in three separate contexts of the same GPT-6 model family. Prompts, choices, source-span evidence, subjective confidence, blind mapping and date are stored privately. Exact model snapshot, temperature and provider-level sampling settings were not exposed and cannot be reconstructed.

Independent human decisions: 0. Cohen kappa: not computed. This required component is incomplete.
