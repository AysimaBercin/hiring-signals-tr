"""Elle etiketleme için boş bir tablo hazırlar.

Çalıştırma:
    python src/etiketle.py            # rastgele 20 ilan
    python src/etiketle.py --adet 15

Çıktı: data/etiketler/etiketler.csv (Excel'de açılır, ayırıcı noktalı virgül)

Tabloyu MODELİN CEVABINA BAKMADAN, ilanın kendisini okuyarak doldur. Önce modele
bakarsan onun hatalarını doğru sanabilirsin ve ölçüm anlamını yitirir.
"""

import argparse
import csv
import random
import sys
from pathlib import Path

from sema import IlanBilgisi

KOK = Path(__file__).resolve().parent.parent
HAM_KLASOR = KOK / "data" / "raw"
ETIKET_CSV = KOK / "data" / "etiketler" / "etiketler.csv"

# Kurallar bu ilanların sonuçlarına bakılarak düzeltildi, ölçüme girerlerse sonuç iyimser çıkar
DENEME_ILANLARI = {"ilan_001", "ilan_002", "ilan_003"}

# Başlık ilandan aynen kopyalandığı için ölçülmez
ALANLAR = [a for a in IlanBilgisi.model_fields if a != "baslik"]


def main() -> None:
    ayristirici = argparse.ArgumentParser(description="Boş etiketleme tablosu hazırlar.")
    ayristirici.add_argument("--adet", type=int, default=20)
    ayristirici.add_argument("--tohum", type=int, default=42, help="aynı tohum aynı ilanları seçer")
    secenekler = ayristirici.parse_args()

    if ETIKET_CSV.exists():
        sys.exit(f"{ETIKET_CSV} zaten var. Emeğin silinmesin diye üzerine yazılmadı.")

    idler = sorted(d.stem for d in HAM_KLASOR.glob("*.txt") if d.stem not in DENEME_ILANLARI)
    if not idler:
        sys.exit(f"{HAM_KLASOR} içinde ilan yok.")
    secilen = sorted(random.Random(secenekler.tohum).sample(idler, min(secenekler.adet, len(idler))))

    ETIKET_CSV.parent.mkdir(parents=True, exist_ok=True)
    with ETIKET_CSV.open("w", encoding="utf-8-sig", newline="") as f:
        yazici = csv.writer(f, delimiter=";")
        yazici.writerow(["ilan_id", *ALANLAR])
        yazici.writerows([ilan_id] + [""] * len(ALANLAR) for ilan_id in secilen)
    print(f"{len(secilen)} ilanlık tablo hazır: {ETIKET_CSV}")
    print("Nasıl doldurulacağı: docs/etiketleme.md")


if __name__ == "__main__":
    main()
