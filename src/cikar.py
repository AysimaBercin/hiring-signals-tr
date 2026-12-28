"""data/raw içindeki ilan metinlerinden yapılandırılmış bilgi çıkarır.

Çalıştırma (proje klasöründeyken):
    python src/cikar.py            # bütün ilanlar
    python src/cikar.py --limit 3  # önce küçük bir deneme

Sonuçlar:
    data/processed/ilanlar.jsonl  -> her satır bir ilan (ham çıktı)
    data/processed/ilanlar.csv    -> analiz için tablo

Daha önce işlenmiş ilanları atlar; yarıda kalırsa tekrar çalıştırman yeterli.
"""

import argparse
import json
import sys
from pathlib import Path

import anthropic
import pandas as pd

from sema import IlanBilgisi

KOK = Path(__file__).resolve().parent.parent
HAM_KLASOR = KOK / "data" / "raw"
CIKTI_JSONL = KOK / "data" / "processed" / "ilanlar.jsonl"
CIKTI_CSV = KOK / "data" / "processed" / "ilanlar.csv"

MODEL = "claude-opus-5-5"

SISTEM = """Sen Türkçe iş ilanlarından bilgi çıkaran dikkatli bir veri analistisin.

Kurallar:
- Sadece ilanda açıkça yazan bilgiyi çıkar. Tahmin yürütme, ilanda olmayan bir şey ekleme.
- Bilgi ilanda yoksa sayı ve metin alanlarına null, seçenekli alanlara "belirtilmemis" yaz.
- Becerileri kısa ve standart adlarla yaz ("Python", "SQL", "Power BI", "Apache Spark").
  Aynı beceriyi iki kez yazma. Yazılım dışı genel ifadeleri ("analitik düşünme") beceri listesine koyma.

Bu tablo, Türkiye'deki veri ve yapay zekâ ilanlarında hangi becerilerin istendiğini
analiz etmek için kullanılacak. Uydurulmuş tek bir değer bile analizi bozar; emin
olmadığın her yerde boş bırakmak, tahmin etmekten daha iyidir."""


def ilani_oku(yol: Path) -> tuple[dict, str]:
    """Üst bilgiyi (Kaynak, Tarih) ve ilan metnini ayırır."""
    metin = yol.read_text(encoding="utf-8")
    ust, ayrac, govde = metin.partition("\n---\n")
    if not ayrac:  # üst bilgi yoksa bütün dosya ilan metnidir
        return {}, metin.strip()
    bilgi = {}
    for satir in ust.splitlines():
        if ":" in satir:
            anahtar, deger = satir.split(":", 1)
            bilgi[anahtar.strip().lower()] = deger.strip()
    return bilgi, govde.strip()


def islenmis_idler() -> set[str]:
    if not CIKTI_JSONL.exists():
        return set()
    satirlar = CIKTI_JSONL.read_text(encoding="utf-8").splitlines()
    return {json.loads(s)["ilan_id"] for s in satirlar if s.strip()}


def bilgi_cikar(client: anthropic.Anthropic, ilan_metni: str):
    return client.beta.messages.parse(
        model=MODEL,
        max_tokens=8000,
        # Model güvenlik nedeniyle bir isteği reddederse, sunucu isteği
        # otomatik olarak uygun bir yedek modele yönlendirir.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        output_config={"effort": "medium"},
        system=SISTEM,
        messages=[{"role": "user", "content": f"<ilan>\n{ilan_metni}\n</ilan>"}],
        output_format=IlanBilgisi,
    )


def csv_olustur() -> None:
    satirlar = [
        json.loads(s)
        for s in CIKTI_JSONL.read_text(encoding="utf-8").splitlines()
        if s.strip()
    ]
    tablo = pd.DataFrame(satirlar)
    for sutun in ("zorunlu_beceriler", "tercih_sebebi_beceriler"):
        tablo[sutun] = tablo[sutun].apply(lambda liste: "; ".join(liste))
    tablo.to_csv(CIKTI_CSV, index=False, encoding="utf-8-sig")  # Excel'de Türkçe karakterler bozulmasın
    print(f"Tablo kaydedildi: {CIKTI_CSV} ({len(tablo)} ilan)")


def main() -> None:
    ayristirici = argparse.ArgumentParser(description="İlanlardan yapılandırılmış bilgi çıkarır.")
    ayristirici.add_argument("--limit", type=int, help="en fazla kaç yeni ilan işlensin")
    secenekler = ayristirici.parse_args()

    dosyalar = sorted(HAM_KLASOR.glob("*.txt"))
    if not dosyalar:
        sys.exit(f"{HAM_KLASOR} içinde .txt dosyası yok. Önce ilanları topla (docs/veri_toplama.md).")

    bitenler = islenmis_idler()
    yapilacaklar = [d for d in dosyalar if d.stem not in bitenler]
    if secenekler.limit is not None:
        yapilacaklar = yapilacaklar[: secenekler.limit]
    print(f"Toplam {len(dosyalar)} ilan, {len(yapilacaklar)} tanesi işlenecek.")

    client = anthropic.Anthropic()  # ANTHROPIC_API_KEY ortam değişkenini okur
    CIKTI_JSONL.parent.mkdir(parents=True, exist_ok=True)
    toplam_girdi = toplam_cikti = 0

    for sira, yol in enumerate(yapilacaklar, start=1):
        ust_bilgi, ilan_metni = ilani_oku(yol)
        if not ilan_metni:
            print(f"[{sira}] {yol.name}: boş dosya, atlandı")
            continue

        try:
            yanit = bilgi_cikar(client, ilan_metni)
        except anthropic.AuthenticationError:
            sys.exit("API anahtarı geçersiz ya da tanımlı değil. ANTHROPIC_API_KEY değişkenini kontrol et.")
        except anthropic.BadRequestError as hata:
            print(f"[{sira}] {yol.name}: istek hatalı, atlandı ({hata.message})")
            continue
        except anthropic.APIStatusError as hata:
            print(f"[{sira}] {yol.name}: API hatası {hata.status_code}, atlandı")
            continue
        except anthropic.APIConnectionError:
            sys.exit("İnternet bağlantısı yok ya da API'ye ulaşılamıyor. Sonra tekrar çalıştır.")

        toplam_girdi += yanit.usage.input_tokens
        toplam_cikti += yanit.usage.output_tokens

        if yanit.stop_reason != "end_turn" or yanit.parsed_output is None:
            print(f"[{sira}] {yol.name}: çıktı alınamadı (stop_reason={yanit.stop_reason}), atlandı")
            continue

        kayit = {
            "ilan_id": yol.stem,
            "kaynak": ust_bilgi.get("kaynak"),
            "tarih": ust_bilgi.get("tarih"),
            "model": yanit.model,
            **yanit.parsed_output.model_dump(),
        }
        with CIKTI_JSONL.open("a", encoding="utf-8") as f:
            f.write(json.dumps(kayit, ensure_ascii=False) + "\n")
        print(f"[{sira}] {yol.name}: {kayit['baslik']} ({kayit['seviye']})")

    print(f"Kullanılan token: {toplam_girdi:,} girdi, {toplam_cikti:,} çıktı")
    if CIKTI_JSONL.exists():
        csv_olustur()


if __name__ == "__main__":
    main()
