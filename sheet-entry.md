# Project 4 class-sheet entry

Status: the team confirmed the shared class sheet is already complete. The remote entry was not independently audited. The following is a clean record of the actual experiment, not proof of a new submission.

- Team: NL Pioneers
- Source language: Russian (`rus_Cyrl`)
- Target language: Turkish (`tur_Latn`)
- Pivot language: English (`eng_Latn`)
- Dataset: [FLORES+](https://huggingface.co/datasets/openlanguagedata/flores_plus)
- Evaluated corpus: 1,012 aligned devtest sentence pairs
- Separate development corpus: 997 dev sentence pairs
- Additional training by this group: 0 pairs
- Detailed review: 100 preselected test IDs, three LLM rounds, 300 decisions
- Evaluation: corpus BLEU, chrF++, exploratory paired bootstrap, source-aware LLM preferences and conflict counts
- Human calibration: required but not performed; Cohen kappa unavailable
- Repository: https://github.com/kaan-erk/project4-ru-tr

OPUS Infopankki was documented as an alternative but was not used for the main experiment. The eight provisional InfoFinland pairs were separate diagnostics, not the main dataset or a verified human test set. Language-pair uniqueness/rarity was not independently checked in the shared sheet.
