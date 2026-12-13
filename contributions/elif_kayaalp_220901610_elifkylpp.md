# Elif Kayaalp

- Student ID: 220901610
- GitHub username: [elifkylpp](https://github.com/elifkylpp)
- Project: Project 4 — Russian → Turkish direct versus English pivot

## MY Contributions

  - Wrote `src/prepare_flores.py` to prepare the frozen Russian–Turkish dataset from FLORES+.
  - It downloads the rus_Cyrl and tur_Latn data for the dev (997 pairs) and devtest (1012 pairs) splits. If no revision is given, it uses the latest commit on Hugging Face.
  - It matches the Russian and Turkish sentences by ID. It stops if there are duplicate IDs or if the counts are wrong.
  - It also checks that both sentences come from the same article URL.
  - It saves dev.csv and devtest.csv with id, split, source_ru, reference_tr, article_url and domain columns.
  - It saves a manifest.json with the revision, the counts, the license and SHA-256 checksums of the CSV files.
  - If the dataset already exists, it checks the manifest and checksums and reuses the files. It does not overwrite them.
