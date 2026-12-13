# Conflict review register

**Status: 17 items flagged. Independent bilingual adjudication: 0 of 17.**

This register includes a source-aware automated inspection of the completed outputs and recorded votes. It is not an independent human decision set and cannot satisfy the required bilingual review or human calibration.

| Check | Count |
| --- | ---: |
| Round 1 vs swapped round | 13 |
| Round 1 vs reference round | 13 |
| In both conflict sets | 9 |
| Unique items requiring bilingual review | 17 |
| Independently human-adjudicated items | 0 |

Unique conflicts = 13 + 13 − 9 = 17. Original votes remain unchanged.

| ID | Round 1 | Round 2 | Round 3 | Source of conflict | Status |
| --- | --- | --- | --- | --- | --- |
| devtest-83 | tie | pivot | tie | Units and omitted detail | Human review required |
| devtest-98 | tie | tie | direct | Technical terminology | Human review required |
| devtest-143 | tie | pivot | pivot | Emphasis and near-equivalence | Human review required |
| devtest-248 | pivot | direct | pivot | Competing errors and unsupported detail | Human review required |
| devtest-299 | tie | pivot | pivot | Institutional role wording | Human review required |
| devtest-531 | tie | pivot | pivot | Competing lexical errors | Human review required |
| devtest-557 | tie | tie | direct | Qualifier loss and temporal meaning | Human review required |
| devtest-562 | tie | pivot | pivot | Omission across pivot stages | Human review required |
| devtest-565 | direct | direct | tie | Degree and future suffering | Human review required |
| devtest-649 | pivot | direct | direct | Scientific terminology versus relation accuracy | Human review required |
| devtest-676 | tie | direct | direct | Near-equivalent paraphrase | Human review required |
| devtest-707 | direct | tie | tie | Named entities and omitted qualifier | Human review required |
| devtest-749 | tie | direct | tie | Degree and lexical choice | Human review required |
| devtest-824 | tie | direct | direct | Lexical narrowing and malformed wording | Human review required |
| devtest-860 | pivot | tie | pivot | Administrative terminology and error propagation | Human review required |
| devtest-871 | tie | pivot | pivot | Repetition versus meaning equivalence | Human review required |
| devtest-990 | direct | direct | pivot | Omission versus ambiguous reference | Human review required |

## Automated inspection notes

### devtest-83: Units and omitted detail

Both candidates change 20 feet to 20 metres and omit waist-level water. The pivot retains administrative-district wording more explicitly. A relative preference can change while both candidates remain factually flawed.

### devtest-98: Technical terminology

Direct preserves the more specific strain term, while the pivot uses a broader type term. Both preserve the causal link between mortality and concern. The reference round shifts the relative preference toward terminology precision.

### devtest-143: Emphasis and near-equivalence

The pivot explicitly marks made clear, while direct reports that she said she would return. Both preserve the central return claim. The disagreement concerns a small difference in emphasis.

### devtest-248: Competing errors and unsupported detail

Direct has malformed wheelchair wording but retains an explicit them object. The pivot states wheelchairs more clearly but adds men and weakens the object relation. These competing errors explain an unstable relative preference.

### devtest-299: Institutional role wording

The pivot renders presidential commission more naturally. Direct has awkward president-commission wording. Both retain the previous council, resignation recommendation and election purpose.

### devtest-531: Competing lexical errors

Direct preserves ants but corrupts easily digestible. The pivot preserves digestibility but produces a malformed word for ants. Neither candidate is a clean translation, so relative weighting changes the vote.

### devtest-557: Qualifier loss and temporal meaning

Both lose the cart-specific road qualifier. The pivot changes the historical timing toward since the sixteenth century. The reference round favors the more direct temporal statement, while neither fully preserves the source.

### devtest-562: Omission across pivot stages

Both final candidates omit upright walking and the explanation of Homo erectus. Upright is already missing from the English intermediate, while the name explanation remains in English and disappears in the English-to-Turkish step. The pivot describes walking more clearly than direct foot movements.

### devtest-565: Degree and future suffering

Both preserve environmental involvement and activism but weaken the future/further suffering detail. Direct better reflects caring, while the pivot retains the small-degree qualifier. Different details receive different weights.

### devtest-649: Scientific terminology versus relation accuracy

Direct uses a malformed nucleus term. The pivot gives a clearer nucleus term but narrows little or no influence to collision and weakens decay terminology. The rounds trade terminology clarity against physical-relation precision.

### devtest-676: Near-equivalent paraphrase

Both preserve new technology, unseen brain structures and processes. Direct uses research/investigate, while the pivot uses explore/discover. The conflict is a small lexical preference, not a major factual reversal.

### devtest-707: Named entities and omitted qualifier

Direct retains the modern-city qualifier that the pivot omits. The pivot renders the Phoenician name more clearly, while both have other ethnonym problems. Both preserve the date and Anfa port relation.

### devtest-749: Degree and lexical choice

Both preserve Asuncion, 1537, Paraguay and retention of character and identity. Direct states much of the original character more explicitly. The conflict concerns degree and near-equivalent wording.

### devtest-824: Lexical narrowing and malformed wording

Both narrow pests to insects and weaken irritation. Direct has a clearer poison-release phrase, while the pivot uses a malformed verb. Other listed risks remain in both candidates.

### devtest-860: Administrative terminology and error propagation

The pivot explicitly retains visa application. Both literalize bureaucratic paperwork, with paper fuss already present in the English intermediate. The disagreement concerns how much weight to give the application wording versus the shared idiom error.

### devtest-871: Repetition versus meaning equivalence

Direct repeats the news word, while the pivot avoids that repetition. Both preserve the limited, brief description of one country. A tie versus pivot preference reflects a fluency/meaning trade-off.

### devtest-990: Omission versus ambiguous reference

Direct retains a garbled navigation phrase and makes the arriving subject ambiguous. The pivot clearly expresses the traveller arriving but omits easy navigation, even though English retained it. The reference round weighs those errors differently.

## Review separation

The private `results/conflict_review.csv` contains sources, references, English intermediates, candidates and all three canonical votes. Human-adjudication fields remain empty. This is a post-calibration queue. A reviewer must record independent blind decisions before seeing this unblinded dossier. The separate `results/judge_human_blind.csv` remains unchanged and contains no LLM votes.

The team confirmed that no independent bilingual reviewer will be available. Therefore the required human review and Cohen kappa remain incomplete, rather than being replaced by automated labels.
