# hiring-signals-tr

**Türkiye'de Veri ve AI İlanları Ne İstiyor?**

*Extracting hiring signals from Turkish data & AI job postings with LLMs.*

Türkiye'deki veri analisti, veri bilimci, veri mühendisi ve yapay zekâ mühendisi ilanlarından **büyük dil modeli (LLM) ile yapılandırılmış bilgi çıkaran** ve bu bilgileri analiz eden bir proje.

> 🚧 Proje geliştirme aşamasında. İlk tur için 43 ilan toplandı; sonuçlar çıkarma ve doğruluk ölçümü bitince eklenecek.

<details>
<summary><b>🇬🇧 English summary</b></summary>

This project collects data analyst, data scientist, data engineer and AI engineer job postings from Turkey and uses a large language model (Claude, via structured outputs) to turn each free-text posting into a structured record: role, seniority, minimum years of experience, work mode, required and nice-to-have skills, and whether LLM / generative AI skills are mentioned.

The goals are to answer questions about the Turkish data & AI job market (which skills are most requested, how much experience "junior" roles really ask for, how common LLM skills are) and to **measure how accurately the LLM extracts this information** by comparing its output against a hand-labelled sample.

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
                                         Doğruluk ölçümü (elle etiketlenmiş örneklerle)
```

- **Model:** Claude Opus 5.5, structured outputs ile. Model, yanıtını `src/sema.py` dosyasındaki şemaya uymak zorunda.
- **Şema:** Başlık, rol, seviye, deneyim yılı, çalışma şekli, şehir, eğitim, zorunlu ve tercih sebebi beceriler, LLM/GenAI geçiyor mu, İngilizce isteniyor mu.
- **Bilgi yoksa:** Model tahmin yürütmez; sayı ve metin alanları boş, seçenekli alanlar `belirtilmemis` olur.
- **Doğruluk ölçümü:** İlanların bir kısmı elle etiketlenip modelin çıktısıyla alan alan karşılaştırılacak.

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
│   └── etiketler/          # elle yazılan doğru cevaplar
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
- [ ] 43 ilanı modelle işlemek
- [ ] 20 ilanı elle etiketleyip doğruluğu ölçmek
- [ ] Sonuçları grafiklerle README'ye yazmak
- [ ] RAG ile "ilanlarla sohbet" asistanı (2. aşama)

## Veri ve etik

Ham ilan metinleri telif hakkı nedeniyle paylaşılmaz; yalnızca çıkarılmış alanlar ve toplu analiz sonuçları paylaşılır. İlanlar elle toplanır, otomatik veri çekme kullanılmaz.
