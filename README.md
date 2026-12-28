# hiring-signals-tr

**Türkiye'deki veri ve yapay zekâ ilanları ne istiyor?**

İş ilanlarını büyük dil modeliyle (Claude) yapılandırılmış veriye dönüştüren, analiz eden ve modelin doğruluğunu ölçen bir proje.

| İlan | En çok istenen | LLM geçen ilan | Ortanca deneyim |
|:---:|:---:|:---:|:---:|
| **43** | **Python %74, SQL %60** | **%72** | **3 yıl** |

<details>
<summary><b>English summary</b></summary>

This project collects data analyst, data scientist, data engineer and AI engineer job postings from Turkey and uses a large language model (Claude, via structured outputs) to turn each free-text posting into a structured record: role, seniority, minimum years of experience, work mode, required and nice-to-have skills, and whether LLM / generative AI skills are mentioned.

The goals are to answer questions about the Turkish data & AI job market (which skills are most requested, how much experience "junior" roles really ask for, how common LLM skills are) and to **measure how accurately the LLM extracts this information** by comparing its output against labelled postings.

**Results so far (43 postings):** Python (74%) and SQL (60%) are the most requested skills. On 10 labelled postings the model matched the labels in 9-10 of 10 cases on single-value fields, and scored 87% F1 on required skills. The labels were manually checked. Ten postings is a small sample, so treat the accuracy as preliminary.

Raw postings are not published for copyright reasons; only the extracted fields and aggregate results are shared.

</details>

## Bulgular

![En çok istenen beceriler](reports/grafikler/beceriler.png)

- **İstenen beceriler role göre değişiyor.** Yapay zekâ ilanlarında Python'u RAG ve vektör veritabanları izliyor. Diğer veri rollerinde ilk sırada SQL var; ardından Python ve Power BI geliyor.
- **LLM bilgisi yapay zekâ mühendisliğinin dışına taşmış.** Diğer veri rollerindeki 21 ilanın 9'unda da LLM ya da üretken yapay zekâ geçiyor.
- **Hibrit çalışma yaygın.** 25 ilan hibrit, 9 ilan ofis, 8 ilan uzaktan; 1 ilanda belirtilmemiş.

Ayrıntılar: [analiz raporu](reports/analiz.md)

## Model doğruluğu

Modelin çıktısı, elle kontrol edilen 10 ilanın etiketleriyle karşılaştırıldı.

| Alan | Uyum |
|---|---|
| Rol, deneyim yılı, çalışma şekli, şehir, LLM, İngilizce | 10/10 |
| Seviye, eğitim | 9/10 |
| Zorunlu beceriler (F1) | %87 |
| Tercih sebebi beceriler (F1) | %96 |

Güven aralıkları ve farkların listesi: [doğruluk raporu](reports/dogruluk.md)

## Yöntem

```
İlan metni  →  Claude ile bilgi çıkarma  →  Tablo  →  Analiz ve grafikler
               (şemaya uygun JSON)           ↓
                                     Doğruluk ölçümü
```

1. **Toplama:** İlanlar 25 Aralık 2026'da LinkedIn'den elle toplandı.
2. **Çıkarma:** Claude Opus 5.5 her ilandan rol, seviye, deneyim, şehir, eğitim ve beceriler gibi alanları çıkardı. Yanıtlar structured outputs ile [sabit bir şemaya](src/sema.py) bağlandı; modele ilanda olmayan bilgiyi tahmin etmemesi söylendi.
3. **Ölçme:** Tek değerli alanlarda doğruluk ve %95 güven aralığı, becerilerde kesinlik, duyarlılık ve F1 hesaplandı.
4. **Analiz:** Beceri adlarındaki yazım farkları birleştirilip sayıldı.

## Sınırlar

- 43 ilan küçük bir örneklem ve yarısı yapay zekâ ilanı. Sonuçlar bütün piyasayı temsil etmez.
- Doğruluk 10 ilanda ölçüldü. 10/10 sonucun bile %95 güven aralığı %72 ile %100 arasında.
- Yalnızca 4 junior ilan olduğu için junior deneyim beklentisi hakkında sonuç çıkarılamıyor.
- "Tableau ya da Power BI" gibi alternatif araçlar ayrı ayrı sayıldı; bazı araçların payı gerçekte olduğundan yüksek görünebilir.
- Yazım farkları ("QlikSense" / "Qlik Sense") sonuçlar görüldükten sonra eşleştirildi. Öncesinde zorunlu becerilerde F1 %79'du.

## Çalıştırma

```powershell
pip install -r requirements.txt
setx ANTHROPIC_API_KEY "anahtarin"   # sonra terminali yeniden aç
```

İlanları `data/raw/` klasörüne koyduktan sonra ([toplama rehberi](docs/veri_toplama.md)):

| Komut | Ne yapar |
|---|---|
| `python src/cikar.py --limit 3` | 3 ilanla deneme yapar (`--limit` olmadan hepsini işler) |
| `python src/etiketle.py` | Etiketlenecek ilanları seçer ([rehber](docs/etiketleme.md)) |
| `python src/etiket_gir.py` | Etiketleri terminalde sorar |
| `python src/degerlendir.py` | Doğruluk raporunu üretir |
| `python src/analiz.py` | Analizi ve grafikleri üretir |
| `python -m pytest` | Testleri çalıştırır |

<details>
<summary><b>Proje yapısı</b></summary>

```
├── data/
│   ├── ornek_ilan.txt      # ilan dosyası formatı örneği
│   ├── raw/                # ham ilanlar (GitHub'a yüklenmez)
│   ├── processed/          # çıkarılan tablo
│   └── etiketler/          # elle kontrol edilen doğru cevaplar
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

</details>

## Sonraki adımlar

- Daha çok junior ve veri analisti ilanı eklemek
- Etiketli ilan sayısını artırmak
- İlanlarla sohbet edilebilen bir RAG asistanı

## Veri ve etik

Ham ilan metinleri telif hakkı nedeniyle paylaşılmaz; yalnızca çıkarılan alanlar ve toplu sonuçlar yer alır. İlanlar elle toplanır, otomatik veri çekme kullanılmaz.

---

[Aysima Berçin](https://github.com/AysimaBercin) · [LinkedIn](https://www.linkedin.com/in/aysima-ber%C3%A7in-8356a3408/)
