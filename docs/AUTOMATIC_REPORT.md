# Russian → Turkish translation experiment

Automatic evaluation is complete for the rows below. Independent judgments are reported separately.

- Direction: `rus_Cyrl->tur_Latn`
- Evaluated rows: 1012
- Model: `facebook/nllb-200-distilled-600M`
- Revision: `f8d333a098d19b4fd9a8b18f94170487ad3f821d`
- Input SHA256: `8494c61e1613cb017bc5e87b6aaa5041bae3a6e9343080b8d288be84a5fe56c9`
- Recorded run start (UTC): 2026-12-13T18:27:50.925166+00:00
- Device: cuda; beams: 4

- Generation cap: 512 new tokens per call; flagged cap hits: 3. Capped outputs remain in corpus scores; no affected rows are removed.

- Final execution batch size: 2; recorded execution batch changes: [{'after_completed_rows': 544, 'previous': 8, 'new': 2, 'reason': 'Explicit execution-memory adjustment; decoding unchanged'}]

- Empty prediction counts (included in scores): {'direct': 1, 'pivot': 0}

| Route | Corpus BLEU | chrF++ |
| --- | ---: | ---: |
| direct | 13.5826 | 43.1358 |
| pivot | 14.5534 | 44.0741 |

BLEU signature: `nrefs:1|case:mixed|eff:no|tok:13a|smooth:exp|version:2.6.0`

chrF++ signature: `nrefs:1|case:mixed|eff:yes|nc:6|nw:2|space:no|version:2.6.0`

## Interpretation limits

These descriptive automatic scores do not establish statistical significance. Pivot uses two model calls while direct uses one. Independent LLM rounds, bilingual human judgments, and Cohen kappa are not reported here because this command does not collect or verify them.

## Examples (first three input IDs; no score-based selection)

### devtest-0

Source: "Теперь у нас есть четырёхмесячные мыши, у которых больше нет диабета", — добавил он.

Reference: Daha önce diyabetik olup şimdi diyabetik olmayan 4 aylık farelerimiz var, diye ekledi.

Direct: Şöyle ekledi: "Şimdi dört aylık dişi farelerimiz var ve artık diyabetleri yok".

English intermediate: "Now we have four-month-old mice who no longer have diabetes", he added.

Pivot: Şöyle ekledi: "Şimdi diyabet hastalığı olmayan dört aylık farelerimiz var.

### devtest-1

Source: Согласно предупреждению доктора Эхуда Ура (Ehud Ur), профессора медицины в Университете Дэлхаузи в Галифаксе (Новая Шотландия) и председателя клинико-научного отдела Канадской диабетической ассоциации, исследования все еще находятся на начальной стадии.

Reference: Halifax, Nova Scotia'daki Dalhousie Üniversitesi'nde tıp profesörü ve Kanada Diyabet Derneği'nin klinik ve bilim alanı başkanı olan Dr. Ehud Ur, çalışmanın henüz başlangıç aşamasında olduğu konusunda uyarıda bulundu.

Direct: Halifax'taki Dalhausi Üniversitesi tıp profesörü Dr. Ehud Ur'un (Ehud Ur) ve Kanada Diyabet Birliği'nin klinik-bilim bölümünün başkanı olan Dr. Ehud Ur'un uyarısına göre, araştırmalar henüz başlangıç aşamasındadır.

English intermediate: According to Dr. Ehud Ur, a professor of medicine at Dalhousie University in Halifax, Nova Scotia, and chairman of the Canadian Diabetes Association's clinical science department, the research is still in its infancy.

Pivot: Halifax, Nova Scotia'daki Dalhousie Üniversitesi tıp profesörü ve Kanada Diyabet Derneği'nin klinik bilim departmanının başkanı Dr. Ehud Ur'a göre, bu araştırma henüz başlangıçta.

### devtest-2

Source: Как и некоторые другие эксперты, он сомневается, что диабет излечим, отмечая, что эти открытия не относятся к людям, у которых уже развился диабет 1 типа.

Reference: Bazı diğer uzmanlar gibi o da, bu bulguların zaten Tip 1 diyabeti olan kişilerle bir ilişkisi olmadığına dikkat çekerek diyabetin tedavi edilebileceği ile ilgili şüpheci kalmıştır.

Direct: Bazı uzmanlar gibi o da diyabetin tedavi edilebileceğinden şüphe ediyor ve bu bulguların tip 1 diyabet geliştiren kişiler için geçerli olmadığını söylüyor.

English intermediate: Like some other experts, he doubts that diabetes can be cured, noting that these findings do not apply to people who have already developed type 1 diabetes.

Pivot: Bazı uzmanlar gibi o da diyabetin iyileştirilebileceğinden şüphe ediyor.
