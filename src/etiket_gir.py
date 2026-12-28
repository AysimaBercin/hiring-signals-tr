"""Etiketleri terminalde soru soru doldurur, Excel gerekmez.

Çalıştırma:
    python src/etiket_gir.py

Her ilan bitince kaydeder. "q" yazıp çıkabilir, sonra kaldığın yerden devam edebilirsin.
"""

import csv
import shutil
import subprocess
import sys

from degerlendir import ETIKET_CSV, MANTIK_ALANLARI, etiketi_cevir
from etiketle import ALANLAR, HAM_KLASOR
from sema import IlanBilgisi

SORULAR = {
    "rol_kategorisi": "Hangi role en yakın?",
    "seviye": "Seviye ilanda AÇIKÇA yazıyor mu? (yıldan tahmin etme)",
    "min_deneyim_yil": "En az kaç yıl deneyim? (sadece sayı, yoksa Enter)",
    "calisma_sekli": "Çalışma şekli?",
    "sehir": "Hangi şehir? (yoksa Enter)",
    "egitim": "Kabul edilen en düşük eğitim?",
    "zorunlu_beceriler": "Zorunlu teknik beceriler? (virgülle ayır, yoksa Enter)",
    "tercih_sebebi_beceriler": "Tercih sebebi / plus / preferred beceriler? (virgülle ayır, yoksa Enter)",
    "llm_genai_geciyor_mu": "LLM, RAG, üretken yapay zekâ geçiyor mu?",
    "ingilizce_isteniyor_mu": "İngilizce açıkça isteniyor mu?",
}


class Cikis(Exception):
    pass


def secenekler(alan: str) -> list[str]:
    if alan in MANTIK_ALANLARI:
        return ["evet", "hayır"]
    return IlanBilgisi.model_json_schema()["properties"][alan].get("enum", [])


def sor(alan: str) -> str:
    """Geçerli bir cevap alana kadar sorar."""
    liste = secenekler(alan)
    print(f"\n{SORULAR[alan]}")
    if liste:
        print("  " + "   ".join(f"{i}={s}" for i, s in enumerate(liste, start=1)))
    while True:
        cevap = input("> ").strip()
        if cevap.lower() == "q":
            raise Cikis
        if liste and cevap.isdigit() and 1 <= int(cevap) <= len(liste):
            cevap = liste[int(cevap) - 1]
        try:
            etiketi_cevir(alan, cevap)
            return cevap
        except ValueError:
            print("  Geçersiz cevap." + (f" 1-{len(liste)} arası bir numara yaz." if liste else " Sadece sayı yaz."))


def kaydet(satirlar: list[dict]) -> None:
    gecici = ETIKET_CSV.with_suffix(".tmp")
    with gecici.open("w", encoding="utf-8-sig", newline="") as f:
        yazici = csv.DictWriter(f, ["ilan_id", *ALANLAR], delimiter=";")
        yazici.writeheader()
        yazici.writerows(satirlar)
    gecici.replace(ETIKET_CSV)


def main() -> None:
    if not ETIKET_CSV.exists():
        sys.exit("Etiket tablosu yok. Önce: python src/etiketle.py")
    with ETIKET_CSV.open(encoding="utf-8-sig", newline="") as f:
        satirlar = list(csv.DictReader(f, delimiter=";"))

    kalan = [s for s in satirlar if not any((s[a] or "").strip() for a in ALANLAR)]
    print(f"{len(satirlar)} ilandan {len(satirlar) - len(kalan)} tanesi bitti. Çıkmak için q yaz.")
    vscode = shutil.which("code")
    try:
        for satir in kalan:
            yol = HAM_KLASOR / f"{satir['ilan_id']}.txt"
            print(f"\n{'=' * 60}\n{satir['ilan_id']}  ->  {yol}")
            if vscode:
                subprocess.run([vscode, str(yol)], check=False)
            while True:
                cevaplar = {alan: sor(alan) for alan in ALANLAR}
                print("\nCevapların:")
                for alan, cevap in cevaplar.items():
                    print(f"  {alan}: {cevap or '(boş)'}")
                onay = input("Kaydetmek için Enter, bu ilana baştan başlamak için b: ").strip().lower()
                if onay == "q":
                    raise Cikis
                if onay != "b":
                    break
            satir.update(cevaplar)
            kaydet(satirlar)
            print("Kaydedildi.")
    except (Cikis, KeyboardInterrupt, EOFError):
        print("\nÇıkıldı. Kaydedilen ilanlar duruyor, aynı komutla devam edebilirsin.")
        return
    print("\nBütün ilanlar etiketlendi. Şimdi: python src/degerlendir.py")


if __name__ == "__main__":
    main()
