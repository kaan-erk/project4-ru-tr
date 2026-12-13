# Rusça → Türkçe: doğrudan ve İngilizce pivot karşılaştırması

## Sonuç

Tam 1.012 FLORES+ test cümlesinde pivotun BLEU puanı doğrudan rotadan 0.9708, chrF++ puanı 0.9383 puan yüksek çıktı. Bu, bu koşunun sayısal sonucudur; istatistiksel anlamlılık veya bütün cümlelerde daha iyi anlam koruma iddiası değildir.

| Rota | Corpus BLEU | chrF++ | Test cümlesi |
| --- | ---: | ---: | ---: |
| Doğrudan | 13.5826 | 43.1358 | 1.012 |
| İngilizce pivot | 14.5534 | 44.0741 | 1.012 |


## Kapsam ve paralel veri kıtlığı

`rus_Cyrl -> tur_Latn` yönü, İngilizce çıktıya bağlı kalmadan genel ve haber niteliğindeki
metinleri Türkçe okuması gereken kullanıcıları hedefler. FLORES+ genel/haber tarzı çok dilli
cümleleri ölçer; doğrudan `ru-tr` paralel kaynakları (örneğin OPUS Infopankki `ru-tr`
eğitim bölümündeki 42.587 yayımlanmış cümle çifti) İngilizce merkezli (`ru-en` ve `en-tr`)
derlemlere kıyasla sınırlıdır.

## Deney yöntemi

- Aynı NLLB-200 distilled 600M ağırlıkları kullanıldı. Doğrudan rota bir, pivot rota iki model çağrısı yapar.
- Model commit: `f8d333a098d19b4fd9a8b18f94170487ad3f821d`.
- Dil kodları: `rus_Cyrl` → `tur_Latn`; ara dil `eng_Latn`.
- Beam=4, sampling kapalı, seed=42; kaynak üst sınırı 512 token, her çağrıda en fazla 512 yeni token.
- RTX 4070 üzerinde float32; ilk 544 satır batch=8, kalan satırlar kayıtlı bellek ayarlamasıyla batch=2.
- FLORES+ dev: 997; devtest: 1.012 eşleşmiş Rusça/Türkçe ID. Ana puanlarda hiçbir test satırı çıkarılmadı.
- Ayrıntılı inceleme: kaynak ID'lerinden seed=8317 ile yerine koymadan seçilen ortak 100 öğe. Seçim çıktı kalitesine göre yapılmadı.
- Test CSV SHA256: `8494c61e1613cb017bc5e87b6aaa5041bae3a6e9343080b8d288be84a5fe56c9`.
- Çeviri CSV SHA256: `6419f2c2a5b49b8679b7615b05e718b367abbda66a28ab4612899be5cd7f90bc`.
- BLEU imzası: `nrefs:1|case:mixed|eff:no|tok:13a|smooth:exp|version:2.6.0`.
- chrF++ imzası: `nrefs:1|case:mixed|eff:yes|nc:6|nw:2|space:no|version:2.6.0`.

## Üç kör LLM turu

Her tur ayrı bir model bağlamında yürütüldü. İlk tur kaynak ve A/B adaylarını; ikinci tur ters A/B sırasını; üçüncü tur kaynak, adaylar ve referansı gördü. Her karar için Rusça kaynak ifadelerine dayanan kısa gerekçe kaydedildi. Tamamlanmış çeviriler iki parça halinde aktarıldı; bütün istemler nihai kör dosyalarla birebir doğrulandı.

| Tur | Doğrudan tercih | Pivot tercih | Berabere | Çekimser | Kapsama |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 36 | 38 | 26 | 0 | 100% |
| 2 | 40 | 41 | 19 | 0 | 100% |
| 3 | 38 | 43 | 19 | 0 | 100% |

3. tur, 2. turdaki ters çevrilmiş sırayı değil 1. turun A/B sırasını korur ve
referansın hatalı olabileceği uyarısıyla birlikte referansı ekler.

A/B ters çevirme turunda 13/100, referans eklenen turda 13/100 karar değişti. Bu sayılar bağlam, sıralama ve referans duyarlılığını gösterir; tek başına saf konum yanlılığının nedensel ölçümü değildir.

Yargıçlar OpenAI GPT-6 ailesinin ayrı ajan bağlamlarıdır; üç farklı model değildir. Kesin model snapshot'ı ve üretim sıcaklığı arayüzde açığa çıkmadığından tam LLM tekrarlanabilirliği sınırlıdır. Öznel güven değerleri kalibre olasılıklar değildir. Değerlendirme tarihi: 13 Aralık 2026.

## Sınır ve hata kayıtları

Son koşuda 3 üretim sınırı olayı kaydedildi. Boş son çıktı: doğrudan 1, pivot 0. Bu çıktılar ve kaynak satırları çıkarılmadan corpus puanlarına dahil edildi.

- `devtest-546` / `direct`: 512 token sınırı.
- `devtest-787` / `direct`: 512 token sınırı.
- `devtest-842` / `direct`: 512 token sınırı.

İlk 128-token denemesi 544 satırda teknik kontrolde durdu ve puanlanmadı. Son protokol tüm testi 512 sınırıyla yeniden yürüttü. Son koşunun 842 satırlık noktasında boş model çıktısını açıkça kaydederek veri setinde tutma desteği eklendi; önceki tamamlanmış satırlarda boş çıktı yoktu. Test puanları veya LLM kararlarıyla ayar seçilmedi; yürütme sırasında protokol düzeltildiği için çalışma tam önkayıtlı deney olarak sunulmaz.

## Örnekler: test sırasındaki ilk üç ID

- `devtest-0`: Kaynaktaki “четырёхмесячные мыши” yaş belirtir. Doğrudan çevirideki “dişi farelerimiz” kaynakta olmayan cinsiyet bilgisi ekler.
- `devtest-1`: Doğrudan çıktı doktorun adını ve rollerini tekrarlar. Pivot çıktı görev ilişkilerini daha düzenli aktarır.
- `devtest-2`: Pivot çıktı tip 1 diyabeti olan kişilere ilişkin ikinci yan cümleyi atar; doğrudan çıktı bu içeriği korur.

Bu dilsel örnekler puana göre seçilmedi; test dosyasındaki ilk üç satırdır. Kaynak, referans, doğrudan çıktı ve İngilizce ara çıktı `AUTOMATIC_REPORT.md` dosyasında görülebilir. Örnekler herhangi bir sağlık tavsiyesi olarak kullanılmaz.

## Bağımsız insan incelemesi ve Cohen kappa

**Bekliyor.** Gerçek Rusça–Türkçe değerlendirici için 100 satırlık kör CSV ve Türkçe yönerge hazır. İnsan kararı üretilmedi veya LLM oyundan türetilmedi. İnsan formu dönene kadar Cohen kappa hesaplanamaz. İnceleyiciye LLM oyları, metrikler, örnek yorumları ve gizli eşleştirme gösterilmemelidir.

Tamamlanan form yerel projede `results/judge_human_blind.csv` olarak kaydedildiğinde:

```powershell
.\.venv\Scripts\python.exe src/calibrate.py --translations results/judge_sample_translations.csv
```

Kappa tur 1 ile insanın ikisinin de karar verdiği direct/pivot/tie öğelerinde hesaplanır. Çekimserler dışlanır ve kapsama ayrıca sunulur. Tanımsız kappa null olarak kaydedilir.


## Ters yön değerlendirmesi (`tr → ru`)

Yön `tur_Latn -> rus_Cyrl` olarak tersine çevrildiğinde kazanan rota değişebilir.
Türkçe cinsiyetsiz zamir (`o`) ve eklemeli morfoloji kullandığından, Rusça üretiminde
gramatikal cinsiyet, fiil görünüşü (bitmiş/bitmemiş) ve hal eklerinin kaynakta açık
olmayan bağlamdan çözülmesi gerekir. İngilizce ara dili bazı sözcük anlamlarını
netleştirebilse de İngilizce de Rusça morfolojiyi eksik belirttiği için iki aşamalı
çeviride hata birikimi artabilir.

## Kaynaklar

- [FLORES+ veri kartı — Open Language Data Initiative](https://huggingface.co/datasets/openlanguagedata/flores_plus)
- [NLLB-200 distilled 600M model kartı — Meta](https://huggingface.co/facebook/nllb-200-distilled-600M)
- [SacreBLEU](https://github.com/mjpost/sacrebleu)

Tam erişim koşullu FLORES+ CSV'leri, gizli A/B eşleştirmesi ve insan formu kamuya açık depoya eklenmez. Kod ve toplu sonuçlar yayımlanır. Sekiz geçici InfoFinland tanılama çifti ana deneyle birleştirilmez.
