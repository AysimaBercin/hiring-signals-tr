# hiring-signals-tr

**Türkiye'de Veri ve AI İlanları Ne İstiyor?**

*Extracting hiring signals from Turkish data & AI job postings with LLMs.*

Türkiye'deki veri analisti, veri bilimci, veri mühendisi ve yapay zekâ mühendisi ilanlarından **büyük dil modeli (LLM) ile yapılandırılmış bilgi çıkaran** ve bu bilgileri analiz eden bir proje.

> 🚧 Proje geliştirme aşamasında. Sonuçlar ilan toplama tamamlandığında eklenecek.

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
python src/cikar.py
```

## Proje yapısı

```
├── data/
│   ├── ornek_ilan.txt      # ilan dosyası formatı örneği
│   ├── raw/                # ham ilanlar (GitHub'a yüklenmez)
│   └── processed/          # çıkarılan tablo
├── docs/
│   └── veri_toplama.md     # ilan toplama rehberi
└── src/
    ├── sema.py             # çıkarılacak alanların şeması
    └── cikar.py            # LLM ile bilgi çıkarma betiği
```

## Yol haritası

- [x] Şema ve bilgi çıkarma betiği
- [ ] 150-300 ilan toplamak
- [ ] Doğruluk ölçümü (eval) için örnekleri elle etiketlemek
- [ ] Analiz ve grafikler
- [ ] Sonuçların yazısı
- [ ] RAG ile "ilanlarla sohbet" asistanı (2. aşama)

## Veri ve etik

Ham ilan metinleri telif hakkı nedeniyle paylaşılmaz; yalnızca çıkarılmış alanlar ve toplu analiz sonuçları paylaşılır. İlanlar elle toplanır, otomatik veri çekme kullanılmaz.
