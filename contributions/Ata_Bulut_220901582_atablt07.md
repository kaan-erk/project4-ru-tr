# Ata Bulut

- Student ID: 220901582
- GitHub username: [atablt07](https://www.google.com/search?q=https%3A%2F%2Fgithub.com%2Fatablt07)
- Project: Project 4 — Russian → Turkish direct versus English pivot

## Contributions

- Implemented `report.py` to generate automatic evaluation reports (`results/REPORT.md` by default, with a `--diagnostic` mode for provisional seed pairs) without claiming uncollected human or LLM judge results.
- Added input, checkpoint, and metrics integrity checks verifying translation row validation, checkpoint completeness, matching row counts/translation directions, and SHA-256 checksums against the translation file.
- Built report formatting for run metadata (model checkpoint, revision, input SHA-256, UTC start time, device, beam count, token generation caps, batch size history, and empty prediction counts), Corpus BLEU and chrF++ comparison tables with signatures for direct and pivot routes, interpretation limits, and the first three qualitative translation examples.

Other team members will document their own identities and contributions in separate files.
