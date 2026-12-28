# Doğruluk ölçümü

Etiketlenmiş 10 ilan, modelin çıktısıyla alan alan karşılaştırıldı.

- İnsanın etiketlediği ilan: 2
- Claude Opus 5.6'nın etiketlediği ilan: 8

## Tek değerli alanlar

| Alan | Doğru | Doğruluk | %95 güven aralığı |
|---|---|---|---|
| `rol_kategorisi` | 9/10 | %90 | %60 - %98 |
| `seviye` | 9/10 | %90 | %60 - %98 |
| `min_deneyim_yil` | 9/10 | %90 | %60 - %98 |
| `calisma_sekli` | 10/10 | %100 | %72 - %100 |
| `sehir` | 10/10 | %100 | %72 - %100 |
| `egitim` | 9/10 | %90 | %60 - %98 |
| `llm_genai_geciyor_mu` | 10/10 | %100 | %72 - %100 |
| `ingilizce_isteniyor_mu` | 10/10 | %100 | %72 - %100 |

## Beceriler

| Alan | Kesinlik | Duyarlılık | F1 | Modelin eklediği | Modelin kaçırdığı |
|---|---|---|---|---|---|
| `zorunlu_beceriler` | %87 | %87 | %87 | 16 | 15 |
| `tercih_sebebi_beceriler` | %98 | %94 | %96 | 1 | 3 |

Kesinlik: modelin yazdığı becerilerin kaçı doğru. Duyarlılık: ilandaki becerilerin kaçını buldu.

## Farklar

| İlan | Alan | Etiket | Model | Fark türü |
|---|---|---|---|---|
| ilan_024 | rol_kategorisi | veri_muhendisi | ml_ai_muhendisi | karıştırma |
| ilan_016 | seviye | belirtilmemis | lead | ekleme |
| ilan_043 | min_deneyim_yil | (boş) | 0 | ekleme |
| ilan_016 | egitim | belirtilmemis | lisans | ekleme |

Ekleme: etikette yok, model yazmış. Kaçırma: etikette var, model boş bırakmış. Karıştırma: ikisi de dolu ama farklı.
