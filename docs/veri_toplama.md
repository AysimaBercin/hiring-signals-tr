# İlan Toplama Rehberi

Hedef: Türkiye'deki veri ve yapay zekâ pozisyonlarından **150-300 ilan**. İlk turda 43 ilan toplandı.

## Hangi ilanlar?

Başlığında ya da içeriğinde şunlardan biri geçen ilanlar:

- Veri Analisti / Data Analyst
- Veri Bilimci / Data Scientist
- Veri Mühendisi / Data Engineer
- Makine Öğrenmesi / Yapay Zekâ Mühendisi / ML / AI Engineer
- İş Zekâsı / Business Intelligence

Dengeli bir veri seti için her rol grubundan en az 25 ilan toplamaya çalış.

## Nasıl toplanır?

1. İlanı tarayıcıda aç.
2. İlan metnini kopyala.
3. `data/raw/` klasörüne `ilan_001.txt`, `ilan_002.txt` ... adlarıyla kaydet.
4. Dosyanın en üstüne aşağıdaki gibi kaynak ve tarih yaz, sonra `---` satırından sonra ilan metnini yapıştır:

```
Kaynak: https://ilanin-adresi.com/...
Tarih: 2026-12-18
---
(ilan metni buraya)
```

Örnek için `data/ornek_ilan.txt` dosyasına bak.

## Kurallar

- **Otomatik veri çekme (scraping) yapma.** LinkedIn gibi siteler kullanım koşullarında bunu yasaklıyor. İlanları elle kopyala.
- **Aynı ilanı iki kez kaydetme.** Aynı ilan birden fazla sitede yayınlanmış olabilir.
- **Dosyaları UTF-8 olarak kaydet** ki Türkçe karakterler bozulmasın. Not Defteri'nde "Farklı Kaydet" ekranında kodlamayı UTF-8 seç.
- `data/raw/` klasörü `.gitignore` içinde: ham ilan metinleri GitHub'a yüklenmez. İlanların telif hakkı şirketlere ait; biz sadece çıkardığımız bilgileri ve analiz sonuçlarını paylaşıyoruz.
