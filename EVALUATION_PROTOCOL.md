# Bağımsız değerlendirme protokolü

## Önceden sabitlenen deney

Rusça → Türkçe, aynı NLLB-200 distilled 600M commit'i, beam=4, sampling kapalı.
Doğrudan tek model çağrısı; pivot Rusça → İngilizce → Türkçe için iki çağrı.
Kaynak üst sınırı 512 token, her üretim üst sınırı 512 yeni token. EOS olmadan
sınıra ulaşan çeviriler çalışma kaydında ID ve aşamayla açıkça işaretlenir;
zor örnekler çıkarılmadan corpus puanlarına dahil edilir. İlk 128 token koşusu
544 satırda teknik kontrolde durdu ve puanlanmadı. Son protokol tüm testi 512
sınırıyla yeniden yürütür. Test puanlarıyla ayar seçilmez; bu çalışma tam
önkayıtlı bir deney olarak sunulmaz. Ters yön ayrı deneydir.

Son koşu CUDA float32 ile başlar. GPU bellek baskısı nedeniyle ilk 544 satırdaki
batch=8 sonrası batch=2 ile devam edilmesi çalışma JSON'unda kaydedilmiştir;
model ağırlıkları, beam, seed ve uzunluk sınırı değişmemiştir. Yeni temiz
çalıştırmalar için varsayılan batch=2'dir. Aynı ortamdaki küçük kayan nokta
farkları bit düzeyinde özdeşliği garanti etmez.

## Körlük

Corpus BLEU/chrF++ tam 1.012 test satırında hesaplanır. Ayrıntılı LLM ve insan
incelemesi için kaynak dosyasındaki ID'lerden, çıktı kalitesine bakılmadan,
seed=8317 ile yerine koymadan 100 öğe seçilir. Seçim
`data/evaluation_sample_ids.json` içinde kaynak SHA256 ile dondurulur. Kapsama ve
kappa için payda bu 100 öğedir; 1.012 öğenin insan tarafından incelendiği
iddia edilmez. İnsan ve üç LLM turu aynı örneklemi kullanır.

`*_secret_mapping.csv` yalnızca koordinatörde kalır. İnsan değerlendiriciye
yalnızca `*_human_blind.csv` verilir; model adları, metrikler ve LLM oyları
gösterilmez. Aynı kişi LLM çıktılarını gördüyse bağımsız insan değerlendirmesi
yapmış sayılmaz. `diagnostic_*` dosyaları FLORES+ deneyiyle birleştirilmez.

## LLM turları

Her tur yeni bir oturumda çalıştırılır. Aynı model/sürüm ve üretim ayarları
kullanılır. Tur 1 kaynak + A/B; tur 2 kaynak + ters A/B; tur 3 kaynak + A/B +
referans içerir. Önceki tur yanıtları oturuma eklenmez. Her satırın `choice`
alanına yalnızca `A`, `B`, `tie`, `review` yazılır; `evidence` alanında kaynak
metinden anlamı destekleyen ifadeler ve kısa gerekçe bulunur. Kararsızlık ve
yetersiz bağlam `review` ile kaydedilir. Referansın doğru olduğu varsayılmaz.

Her oturum için ayrı kayıt tutun: sağlayıcı/model, sürüm, tarih/saat, üretim
ayarları, tur dosyasının adı ve ham yanıtların saklandığı yer. Üç turun gerçek
çıktıları yoksa tamamlandığını iddia etmeyin.

## İnsan değerlendirmesi

Rusça ve Türkçe bilen bağımsız kişi `human_choice` alanını `A`, `B`, `tie`,
`review` ile doldurur; `notes` alanında gerekçe verir. İsimler, sayılar, olumsuzluk,
özne/nesne ilişkileri, tarihler ve yükümlülükler kaynakla karşılaştırılır.
Katılımcının kimliği paylaşılacaksa kendi onayıyla paylaşılır. Yapay zekâ
etiketleri insan etiketi olarak kaydedilmez.

## Hesaplama ve raporlama

```powershell
.\.venv\Scripts\python.exe src/calibrate.py --translations results/judge_sample_translations.csv
```

Kappa tur 1 ile insanın ikisinin de karar verdiği `direct/pivot/tie` öğelerinde
hesaplanır; `review` dışarıda bırakılır ve kapsama ayrıca raporlanır. Sabit aynı
etiketler nedeniyle tanımsız olan kappa `null` olur. Tur 2 konum yanlılığına,
tur 3 referans etkisine ilişkin çatışma sayıları sunar. Çatışmalar ve insan
uyuşmazlıkları tek tek incelenir; inceleme orijinal oyların üzerine yazılmaz.
