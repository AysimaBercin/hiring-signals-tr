# Etiketleme Rehberi

Modelin ne kadar doğru çalıştığını ölçmek için bazı ilanların doğru cevabını elle yazıyoruz.

1. `python src/etiketle.py` komutu rastgele 20 ilan seçip `data/etiketler/etiketler.csv` dosyasını hazırlar.
2. Dosyayı Excel'de aç. Her satır için `data/raw/` klasöründeki ilanı oku ve doldur.
3. Kaydederken türü değiştirme: **CSV UTF-8** kalsın.
4. `python src/degerlendir.py` raporu `reports/dogruluk.md` dosyasına yazar.

**Modelin cevabına bakmadan doldur.** Önce ona bakarsan hatalarını doğru sanabilirsin.

| Sütun | Ne yazılır | İlanda yoksa |
|---|---|---|
| `rol_kategorisi` | veri_analisti, veri_bilimci, veri_muhendisi, ml_ai_muhendisi, is_zekasi, diger | diger |
| `seviye` | stajyer, junior, mid, senior, lead | belirtilmemis |
| `min_deneyim_yil` | En az yıl, sadece sayı. "3-5 yıl" için 3 | boş bırak |
| `calisma_sekli` | uzaktan, hibrit, ofis | belirtilmemis |
| `sehir` | Şehir adı: İstanbul | boş bırak |
| `egitim` | lise, onlisans, lisans, yuksek_lisans, doktora (en düşük kabul edilen) | belirtilmemis |
| `zorunlu_beceriler` | Virgülle ayır: Python, SQL, Power BI | boş bırak |
| `tercih_sebebi_beceriler` | "Tercih sebebi", "plus", "nice to have" denenler | boş bırak |
| `llm_genai_geciyor_mu` | evet / hayır | hayır |
| `ingilizce_isteniyor_mu` | evet / hayır. İlanın İngilizce yazılmış olması tek başına evet sayılmaz | hayır |
