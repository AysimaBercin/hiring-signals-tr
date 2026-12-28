"""Elle etiketleme için boş bir tablo hazırlar.

Çalıştırma:
    python src/etiketle.py            # rastgele 20 ilan
    python src/etiketle.py --adet 15
    python src/etiketle.py --dil tr   # yalnızca Türkçe ilanlar
    python src/etiketle.py --dil karisik --adet 10   # bir Türkçe, bir İngilizce

Çıktı: data/etiketler/etiketler.csv (Excel'de açılır, ayırıcı noktalı virgül)

Tabloyu MODELİN CEVABINA BAKMADAN, ilanın kendisini okuyarak doldur. Önce modele
bakarsan onun hatalarını doğru sanabilirsin ve ölçüm anlamını yitirir.
"""

import argparse
import csv
import random
import re
import sys
from pathlib import Path

from beceriler import kucuk_harf
from sema import IlanBilgisi

KOK = Path(__file__).resolve().parent.parent
HAM_KLASOR = KOK / "data" / "raw"
ETIKET_CSV = KOK / "data" / "etiketler" / "etiketler.csv"

# Kurallar bu ilanların sonuçlarına bakılarak düzeltildi, ölçüme girerlerse sonuç iyimser çıkar
DENEME_ILANLARI = {"ilan_001", "ilan_002", "ilan_003"}

# Başlık ilandan aynen kopyalandığı için ölçülmez
ALANLAR = [a for a in IlanBilgisi.model_fields if a != "baslik"]


TURKCE = {"ve", "ile", "için", "bir", "veya", "olan", "en", "olarak"}
INGILIZCE = {"and", "the", "with", "for", "of", "to", "in", "or"}


def dil_bul(metin: str) -> str:
    """Sık geçen bağlaçları sayarak ilanın Türkçe mi İngilizce mi olduğunu bulur."""
    kelimeler = re.findall(r"\w+", kucuk_harf(metin))
    tr = sum(k in TURKCE for k in kelimeler)
    en = sum(k in INGILIZCE for k in kelimeler)
    return "tr" if tr > en else "en"


def dolu_satirlar() -> list[dict]:
    """Önceden etiketlenmiş ilanlar. Liste yenilense de korunurlar."""
    if not ETIKET_CSV.exists():
        return []
    with ETIKET_CSV.open(encoding="utf-8-sig", newline="") as f:
        return [s for s in csv.DictReader(f, delimiter=";") if any((s.get(a) or "").strip() for a in ALANLAR)]


def eksigi_sec(idler: list[str], dolu: set[str], adet: int, rastgele: random.Random) -> list[str]:
    """Etiketlenmiş olanları korur, adet tamamlanana kadar rastgele yenilerini ekler."""
    eski = [i for i in idler if i in dolu]
    yeni = [i for i in idler if i not in dolu]
    return eski + sorted(rastgele.sample(yeni, min(max(0, adet - len(eski)), len(yeni))))


def sirayla_karistir(turkce: list[str], ingilizce: list[str]) -> list[str]:
    """Bir Türkçe, bir İngilizce dizer. İki dilden eşit sayıda alır."""
    return [i for cift in zip(turkce, ingilizce) for i in cift]


def main() -> None:
    ayristirici = argparse.ArgumentParser(description="Boş etiketleme tablosu hazırlar.")
    ayristirici.add_argument("--adet", type=int, default=20)
    ayristirici.add_argument("--tohum", type=int, default=42, help="aynı tohum aynı ilanları seçer")
    ayristirici.add_argument("--dil", choices=["tr", "en", "karisik"], help="ilan dili; karisik: yarı yarıya")
    secenekler = ayristirici.parse_args()

    dolu = dolu_satirlar()
    dolu_idler = {s["ilan_id"] for s in dolu}
    idler = sorted(d.stem for d in HAM_KLASOR.glob("*.txt") if d.stem not in DENEME_ILANLARI)
    diller = {i: dil_bul((HAM_KLASOR / f"{i}.txt").read_text(encoding="utf-8")) for i in idler}
    if secenekler.dil in ("tr", "en"):
        idler = [i for i in idler if diller[i] == secenekler.dil]
    if not idler:
        sys.exit(f"{HAM_KLASOR} içinde uygun ilan yok.")
    rastgele = random.Random(secenekler.tohum)
    if secenekler.dil == "karisik":
        gruplar = [[i for i in idler if diller[i] == dil] for dil in ("tr", "en")]
        yarisi = min(secenekler.adet // 2, *map(len, gruplar))
        secilen = sirayla_karistir(*(eksigi_sec(g, dolu_idler, yarisi, rastgele) for g in gruplar))
    else:
        secilen = eksigi_sec(idler, dolu_idler, secenekler.adet, rastgele)
    bos = [i for i in secilen if i not in dolu_idler]

    ETIKET_CSV.parent.mkdir(parents=True, exist_ok=True)
    with ETIKET_CSV.open("w", encoding="utf-8-sig", newline="") as f:
        yazici = csv.writer(f, delimiter=";")
        yazici.writerow(["ilan_id", *ALANLAR])
        yazici.writerows([s["ilan_id"], *(s[a] for a in ALANLAR)] for s in dolu)
        yazici.writerows([ilan_id] + [""] * len(ALANLAR) for ilan_id in bos)
    print(f"{len(dolu) + len(bos)} ilanlık tablo hazır ({len(dolu)} tanesi etiketli, korundu): {ETIKET_CSV}")
    print("Nasıl doldurulacağı: docs/etiketleme.md")


if __name__ == "__main__":
    main()
