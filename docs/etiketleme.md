# Etiketleme Rehberi

Modelin ne kadar doğru çalıştığını ölçmek için bazı ilanların doğru cevabını hazırlayıp elle kontrol ediyoruz.

1. `python src/etiketle.py` komutu rastgele 20 ilan seçip `data/etiketler/etiketler.csv` dosyasını hazırlar.
2. `python src/etiket_gir.py` ilanları sırayla açar ve soruları terminalde sorar.
3. Her ilan bitince kaydedilir. `q` ile çıkıp sonra kaldığın yerden devam edebilirsin.
4. `python src/degerlendir.py` raporu `reports/dogruluk.md` dosyasına yazar.

**Modelin cevabına bakmadan doldur.** Önce ona bakarsan hatalarını doğru sanabilirsin.

| Sütun | Ne yazılır | İlanda yoksa |
|---|---|---|
| `rol_kategorisi` | veri_analisti, veri_bilimci, veri_muhendisi, ml_ai_muhendisi, is_zekasi, diger | diger |
| `seviye` | stajyer, junior, mid, senior, lead (aşağıdaki kurala bak) | belirtilmemis |
| `min_deneyim_yil` | En az yıl, sadece sayı. "3-5 yıl" için 3, "yeni mezun veya en fazla 2 yıl" için 0 | boş bırak |
| `calisma_sekli` | uzaktan, hibrit, ofis | belirtilmemis |
| `sehir` | İl adı: İstanbul (ilçe yazma) | boş bırak |
| `egitim` | lise, onlisans, lisans, yuksek_lisans, doktora (en düşük kabul edilen) | belirtilmemis |
| `zorunlu_beceriler` | Virgülle ayır: Python, SQL, Power BI. "En az biri" denen listelerde hepsini yaz | boş bırak |
| `tercih_sebebi_beceriler` | "Tercih sebebi", "plus", "nice to have" denenler | boş bırak |
| `llm_genai_geciyor_mu` | evet / hayır. LLM, RAG, prompt, üretken yapay zekâ gibi kavramlardan biri geçiyorsa evet | hayır |
| `ingilizce_isteniyor_mu` | evet / hayır. İlanın İngilizce yazılmış olması tek başına evet sayılmaz | hayır |

## Seviye kuralı

Yalnızca ilanda açıkça yazan seviyeyi işaretle, deneyim yılından tahmin etme. Yoksa "junior ilanlar kaç yıl istiyor?" sorusunun cevabını baştan biz belirlemiş oluruz.

| Seviye | İlanda geçen ifade |
|---|---|
| stajyer | stajyer, intern |
| junior | junior, yeni mezun, new graduate, uzman yardımcısı, assistant specialist |
| mid | mid-level, orta seviye |
| senior | senior, kıdemli |
| lead | lead, lider, yönetici ya da ekip yönetimi görevi |
| belirtilmemis | Sadece "uzman", "specialist" ya da "mühendis" yazıyorsa |

`ilan_001`, `ilan_002` ve `ilan_003` ölçüme girmez, çünkü bu kurallar onların sonuçlarına bakılarak düzeltildi.

## Yalnızca Türkçe ilanlar

`python src/etiketle.py --dil tr` yalnızca Türkçe ilanları seçer. Bu durumda ölçülen doğruluk da yalnızca Türkçe ilanlar için geçerlidir; İngilizce ilanlar hakkında bir şey söylemez. Raporda ve README'de bunu belirt.

`--dil karisik --adet 10` beş Türkçe ve beş İngilizce ilan seçip sırayla dizer. Türkçe ilanlar veri setinde azınlıkta olduğu için bu örneklemde payları gerçekte olduğundan yüksektir; raporda bunu belirt.
