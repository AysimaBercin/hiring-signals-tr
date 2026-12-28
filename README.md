# hiring-signals-tr

**Türkiye'de Veri ve AI İlanları Ne İstiyor?**

*Extracting hiring signals from Turkish data & AI job postings with LLMs.*

Türkiye'deki veri analisti, veri bilimci, veri mühendisi ve yapay zekâ mühendisi ilanlarından **büyük dil modeli (LLM) ile yapılandırılmış bilgi çıkaran** ve bu bilgileri analiz eden bir proje.

## Sonuçlar

25 Aralık 2026'da LinkedIn'den elle toplanan **43 ilan** üzerinden:

![En çok istenen beceriler](reports/grafikler/beceriler.png)

- **Python (%74) ve SQL (%60)** en çok istenen iki beceri.
- **İstenen beceriler role göre değişiyor.** Yapay zekâ ilanlarında Python'dan sonra RAG ve vektör veritabanları geliyor. Diğer veri rollerinde ilk sırada SQL var, onu Python ve Power BI izliyor.
- **LLM artık yalnızca yapay zekâ mühendisliğinin konusu değil:** yapay zekâ mühendisliği dışındaki 21 ilanın 9'unda da LLM ya da üretken yapay zekâ geçiyor.
- **Hibrit çalışma yaygın:** 25 hibrit, 9 ofis, 8 uzaktan, 1 belirtilmemiş.
- Deneyim yılı yazan 28 ilanda ortanca **3 yıl**.

Ayrıntılar: [analiz](reports/analiz.md)

### Model ne kadar doğru çıkarıyor?

10 ilanın etiketleriyle karşılaştırıldı:

| Alan | Etiketle uyum |
|---|---|
| Rol, deneyim yılı, çalışma şekli, şehir, LLM geçiyor mu, İngilizce isteniyor mu | 10/10 |
| Seviye, eğitim | 9/10 |
| Zorunlu beceriler (F1) | %87 |
| Tercih sebebi beceriler (F1) | %96 |

Farkların listesi: [doğruluk raporu](reports/dogruluk.md)

**Bu sayıları okurken:**
- 10 etiketin **yalnızca 2'si insan tarafından** yazıldı. Diğer 8'ini Claude Opus 5.6, çıkarma sonuçlarını görmeden yazdı. Çıkarmayı yapan model de Claude (Opus 5.5) olduğu için ikisi aynı hataları paylaşabilir; gerçek doğruluk daha düşük olabilir.
- 10 ilan az: 10/10 sonucun %95 güven aralığı bile %72 ile %100 arasında.
- Her fark modelin hatası değil. Örneğin `ilan_016`'da model "lead" demiş, etikette "belirtilmemiş" yazıyor; ilanda ise yönetici unvanı ve ekip yönetimi geçiyor.
- Beceri adlarındaki yazım farkları ("QlikSense" / "Qlik Sense") sonuçlar görüldükten sonra eşleştirildi. Eşleştirmeden önce zorunlu becerilerde F1 %79'du.
- "Tableau ya da Power BI" gibi birbirinin alternatifi olan araçlar ayrı ayrı sayıldı, bu yüzden bazı araçların payı gerçekte olduğundan yüksek görünebilir.
- 43 ilan küçük bir örneklem ve yarısı yapay zekâ ilanı. Yalnızca 4 junior ilan var, bu yüzden junior deneyim sorusuna henüz cevap verilemiyor.

<details>
<summary><b>🇬🇧 English summary</b></summary>

This project collects data analyst, data scientist, data engineer and AI engineer job postings from Turkey and uses a large language model (Claude, via structured outputs) to turn each free-text posting into a structured record: role, seniority, minimum years of experience, work mode, required and nice-to-have skills, and whether LLM / generative AI skills are mentioned.

The goals are to answer questions about the Turkish data & AI job market (which skills are most requested, how much experience "junior" roles really ask for, how common LLM skills are) and to **measure how accurately the LLM extracts this information** by comparing its output against labelled postings.

**Results so far (43 postings):** Python (74%) and SQL (60%) are the most requested skills. On 10 labelled postings the model matched the labels in 9-10 of 10 cases on single-value fields, and scored 87% F1 on required skills. Only 2 of those labels are human-written; the other 8 were written by Claude Opus 5.6, so treat the accuracy as preliminary.

Raw postings are not published for copyright reasons; only the extracted fields and aggregate results are shared.

</details>

## Araştırma soruları

1. Veri ve AI ilanlarında en çok istenen teknik beceriler neler?
2. Junior ilanları gerçekte kaç yıl deneyim istiyor?
3. İlanların ne kadarında LLM ve üretken yapay zekâ becerileri geçiyor?
4. Uzaktan, hibrit ve ofis çalışmanın oranları ne?
5. **LLM bu bilgileri ne kadar doğru çıkarıyor?** Model nerede yanılıyor, nerede uyduruyor?

## Yöntem

```
İlan metinleri  →  LLM ile bilgi çıkarma  →  Tablo (CSV)  →  Analiz ve grafikler
                   (şemaya uygun JSON)          ↓
                                         Doğruluk ölçümü (etiketlenmiş örneklerle)
```

- **Model:** Claude Opus 5.5, structured outputs ile. Model, yanıtını `src/sema.py` dosyasındaki şemaya uymak zorunda.
- **Şema:** Başlık, rol, seviye, deneyim yılı, çalışma şekli, şehir, eğitim, zorunlu ve tercih sebebi beceriler, LLM/GenAI geçiyor mu, İngilizce isteniyor mu.
- **Bilgi yoksa:** Model tahmin yürütmez; sayı ve metin alanları boş, seçenekli alanlar `belirtilmemis` olur.
- **Doğruluk ölçümü:** 10 ilanın etiketleri modelin çıktısıyla alan alan karşılaştırıldı.

## Kurulum

```powershell
pip install -r requirements.txt
```

Claude API anahtarını ortam değişkeni olarak tanımla:

```powershell
setx ANTHROPIC_API_KEY "anahtarin"
```

İlanları `data/raw/` klasörüne koy ([toplama rehberi](docs/veri_toplama.md)), sonra:

```powershell
python src/cikar.py --limit 3   # önce 3 ilanla dene
python src/cikar.py             # kalanları işle
python src/etiketle.py          # elle etiketlenecek 20 ilanı seç
python src/etiket_gir.py        # etiketleri soru soru doldur
python src/degerlendir.py       # doğruluk raporu
python src/analiz.py            # analiz ve grafikler
```

Etiketlerin nasıl doldurulacağı: [etiketleme rehberi](docs/etiketleme.md). Testler: `python -m pytest`

## Proje yapısı

```
├── data/
│   ├── ornek_ilan.txt      # ilan dosyası formatı örneği
│   ├── raw/                # ham ilanlar (GitHub'a yüklenmez)
│   ├── processed/          # çıkarılan tablo
│   └── etiketler/          # insan ve Claude etiketleri, ayrı dosyalarda
├── docs/
│   ├── veri_toplama.md     # ilan toplama rehberi
│   └── etiketleme.md       # elle etiketleme rehberi
├── reports/                # doğruluk raporu, analiz ve grafikler
├── src/
│   ├── sema.py             # çıkarılacak alanların şeması
│   ├── cikar.py            # LLM ile bilgi çıkarma
│   ├── beceriler.py        # beceri adlarını tek biçime getirme
│   ├── etiketle.py         # etiketleme tablosu hazırlama
│   ├── etiket_gir.py       # etiketleri terminalde doldurma
│   ├── degerlendir.py      # doğruluk ölçümü
│   └── analiz.py           # analiz ve grafikler
└── tests/
```

## Yol haritası

- [x] Şema ve bilgi çıkarma betiği
- [x] İlk tur: 43 ilan toplamak
- [x] Doğruluk ölçümü ve analiz betikleri
- [x] 43 ilanı modelle işlemek
- [x] İlk doğruluk ölçümü (10 ilan)
- [ ] İnsan etiketlerini artırmak
- [ ] Daha çok junior ve veri analisti ilanı eklemek
- [x] Sonuçları grafiklerle README'ye yazmak
- [ ] RAG ile "ilanlarla sohbet" asistanı (2. aşama)

## Veri ve etik

Ham ilan metinleri telif hakkı nedeniyle paylaşılmaz; yalnızca çıkarılmış alanlar ve toplu analiz sonuçları paylaşılır. İlanlar elle toplanır, otomatik veri çekme kullanılmaz.
