# Third-party materials and attribution

The original project scripts are licensed under the [MIT License](LICENSE).
Third-party datasets, model weights and quoted material retain their own licenses.

| Material | Provider / source | Upstream license | Project use |
| --- | --- | --- | --- |
| FLORES+ | [Open Language Data Initiative](https://huggingface.co/datasets/openlanguagedata/flores_plus) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) and dataset access conditions | Russian and Turkish development/test evaluation; full downloaded CSVs excluded from Git. Report excerpts retain the upstream license. |
| NLLB-200 distilled 600M | [Meta model card](https://huggingface.co/facebook/nllb-200-distilled-600M) | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) | Same checkpoint for direct and English-pivot inference. Model weights are not distributed in this repository. |
| InfoFinland text | [InfoFinland open-data notice](https://infofinland.fi/tr/open-data) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | Eight provisional diagnostic pairs in `data/seed_pairs.csv`. Text was selected, transcribed and aligned; individual Russian/Turkish page URLs are recorded in the CSV. Bilingual verification remains outstanding. |
| OPUS Infopankki | [Helsinki-NLP dataset card](https://huggingface.co/datasets/Helsinki-NLP/opus_infopankki) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | Documented as an alternative source; no OPUS rows were used in the main experiment. |

The MIT License for the project code does not replace these upstream licenses or dataset access conditions. InfoFinland's text license does not cover its photographs or illustrations; none are included here.

## Recorded revisions

- FLORES+: `286d1e920e5ad8cf3a5bbbb5baac111d13d082de`.
- NLLB model: `f8d333a098d19b4fd9a8b18f94170487ad3f821d`.

Dependency versions used in the experiment are recorded in `requirements-repro.txt`. Installed dependencies retain their respective upstream licenses; their source code and package binaries are not bundled with this project.
