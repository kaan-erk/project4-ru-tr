# Russian → Turkish: direct versus English pivot

**Code license: [MIT](LICENSE).** See [third-party licenses and attribution](THIRD_PARTY_NOTICES.md) for the datasets and model.

This project compares Russian → Turkish translation with Russian → English →
Turkish translation using the same NLLB checkpoint. It measures whether the
English intermediate preserves or loses source meaning.

## Problem and course requirements

Our motivating use case is Turkish readers accessing Russian-language public information. Names, quantities and limiting clauses must survive translation. The experiment tests whether an English intermediate helps or loses those details on a general-domain benchmark, without claiming a deployment or user study.

The team confirmed the course Project 4 sheet is complete. The exact lecture record-table template was not supplied. See [requirement status](docs/REQUIREMENT_CHECKLIST.md), [run records](docs/RUN_RECORDS.md) and [17 flagged conflicts](docs/CONFLICT_REVIEW.md). **Independent human calibration and bilingual conflict adjudication are required baselines that remain incomplete.**

The revised [five-slide presentation](presentations/NL_Pioneers_Project4_Final.pptx) and [short English speaking script](docs/SLIDE_SCRIPT.md) focus on results, source-meaning errors and the unresolved human-validation requirement.

## Experimental design

| Setting | Value |
| --- | --- |
| Checkpoint | facebook/nllb-200-distilled-600M |
| Model revision | f8d333a098d19b4fd9a8b18f94170487ad3f821d |
| Direct route | rus_Cyrl → tur_Latn; one model call |
| Pivot route | rus_Cyrl → eng_Latn → tur_Latn; two model calls |
| Decoding | 4 beams, no sampling, seed 42 |
| Input / output limits | 512 source tokens / 512 new tokens per call |
| Final inference | Float32, RTX 4070; batch 8 then 2 (recorded memory adjustment) |
| Automatic evaluation | All 1,012 FLORES+ devtest IDs; corpus BLEU and chrF++ |
| Detailed review | Same 100 source-only random IDs in all three LLM rounds; human review not performed |
| Review sampling | Uniform without replacement, seed 8317; frozen source checksum |

Full test BLEU: direct **13.5826**, pivot **14.5534**. Three independent contexts completed 100 judgments each; swap/reference conflicts: 13/13, with 9 overlapping and 17 distinct items. `docs/RESULTS.md` contains the experiment report. **Required human calibration was not performed.** No independent bilingual reviewer is available and no Cohen kappa estimate exists.
The three LLM sessions are separate contexts of the same model family, not three
different models or statistically independent replications.

## Data

[FLORES+](https://huggingface.co/datasets/openlanguagedata/flores_plus) supplies
997 development and 1,012 test items per language. Russian and Turkish are
joined by ID and checked for matching article URLs. Dataset revision and both
CSV SHA256 checksums are recorded. The development split is for setup checks;
test data are not used to tune prompt quality or select favorable examples.

Access requires accepting the dataset conditions in your own Hugging Face
account. Full gated CSVs are excluded from the repository. The frozen review
sample contains IDs and provenance, not source text.

`data/seed_pairs.csv` contains eight provisional diagnostic pairs transcribed
from [InfoFinland](https://infofinland.fi/tr/open-data). These references still
require bilingual verification. Their diagnostic scores are not FLORES+ results.
[OPUS Infopankki](https://huggingface.co/datasets/Helsinki-NLP/opus_infopankki)
is documented in `sheet-entry.md`; it was not used as the main test corpus.

## Run on Windows

Use Python 3.12 and PowerShell from this directory:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

For the recorded CUDA environment, install Torch from the official CUDA index:

```powershell
.\.venv\Scripts\python.exe -m pip install 'torch==2.11.0+cu128' --index-url https://download.pytorch.org/whl/cu128
```

Accept the FLORES+ conditions on its dataset page, then authenticate locally:

```powershell
.\.venv\Scripts\hf.exe auth login
.\run_experiment.ps1
```

The runner validates the frozen dataset and review IDs, translates the entire
test set, calculates metrics, prepares blind review files and renders a report.
For the separate provisional eight-pair diagnostic, use
`.\run_experiment.ps1 -Diagnostic`.

Every completed translation row is saved atomically. An interrupted run can be
continued with the same `translate.py` command plus `--resume`. Resume checks
input checksum/order, checkpoint, language direction, decoding settings, batch
size, package versions and device. Existing outputs are never silently replaced.
Incomplete runs cannot be scored. Empty model outputs are explicitly flagged and retained in corpus metrics. Generation-limit hits are explicitly recorded
and retained in corpus scoring rather than removing difficult items.

The initial 128-token-cap run stopped at 544/1,012 rows before scoring because
one candidate did not produce EOS. The final protocol reruns the entire test
with a 512-token cap for all routes. Earlier partial CPU/GPU trials are excluded
from final metrics. This protocol revision is an execution limitation, not a
preregistered experiment.

## Independent review

See `EVALUATION_PROTOCOL.md`. Three fresh LLM sessions evaluate the same blind
sample: round 1 source + candidates, round 2 swapped candidates, round 3 source +
candidates + reference. Judges provide a choice and source-span evidence.
If an independent Russian–Turkish reviewer becomes available, provide only the human blind form,
without system mapping, LLM votes or automatic scores.

```powershell
.\.venv\Scripts\python.exe src/judge_summary.py
.\.venv\Scripts\python.exe src/calibrate.py --translations results/judge_sample_translations.csv
```

Calibration requires complete genuine human decisions. `review` is abstention.
Cohen kappa is computed on jointly decided direct/pivot/tie items; mathematically
undefined kappa is JSON null. Coverage and swap/reference conflicts are reported
separately. Do not present LLM decisions as human decisions.

## Validation

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Regression checks use synthetic temporary fixtures and are not experiment
results. They cover input validation, resume integrity, incomplete runs, frozen
data/sample checksums, blind label swaps, vote preservation, stale metric
rejection, abstentions and undefined kappa.

## Contributors and licensing

Member contributions are recorded under `contributions/`.
Original scripts: MIT (`LICENSE`). Third-party materials keep their licenses:
FLORES+ CC BY-SA 4.0 with access conditions; InfoFinland/OPUS Infopankki CC BY 4.0;
[NLLB model](https://huggingface.co/facebook/nllb-200-distilled-600M) CC BY-NC 4.0.
This is a research comparison, not a certified translation service.
