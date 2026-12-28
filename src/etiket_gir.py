"""Etiketleri terminalde soru soru doldurur, Excel gerekmez.

Çalıştırma:
    python src/etiket_gir.py

Her ilan bitince kaydeder. "q" yazıp çıkabilir, sonra kaldığın yerden devam edebilirsin.
"g" bir önceki soruya döner. Ctrl+C programı kapatmaz, çünkü kopyalarken yanlışlıkla basılıyor.
"""

import csv
import shutil
import subprocess
import sys

from beceriler import kucuk_harf
from degerlendir import BECERI_ALANLARI, ETIKET_CSV, MANTIK_ALANLARI, etiketi_cevir
from etiketle import ALANLAR, HAM_KLASOR
from sema import IlanBilgisi

SORULAR = {
    "rol_kategorisi": (
        "Hangi role en yakın?\n"
        "  analist: veriyi inceler, raporlar | bilimci: model kurar | mühendis: veri hattı, veri ambarı kurar\n"
        "  ml_ai: yapay zekâ ürünü geliştirir | iş zekâsı: BI raporu ve paneli geliştirir"
    ),
    "seviye": "Seviye ilanda AÇIKÇA yazıyor mu? (yalnız 'uzman' yazıyorsa belirtilmemis)",
    "min_deneyim_yil": "En az kaç yıl deneyim? (sadece sayı, yoksa Enter)",
    "calisma_sekli": "Çalışma şekli?",
    "sehir": "Hangi şehir? (ilçe değil il: Ataşehir yerine İstanbul. Yoksa Enter)",
    "egitim": "Kabul edilen en düşük eğitim?",
    "zorunlu_beceriler": "Zorunlu teknik beceriler? (virgülle ayır, yoksa Enter)",
    "tercih_sebebi_beceriler": "Tercih sebebi / plus / preferred beceriler? (virgülle ayır, yoksa Enter)",
    "llm_genai_geciyor_mu": "LLM, RAG, prompt, üretken yapay zekâ gibi kavramlar geçiyor mu?",
    "ingilizce_isteniyor_mu": "İngilizce açıkça isteniyor mu?",
}


class Cikis(Exception):
    pass


class Geri(Exception):
    pass


def oku(istem: str) -> str:
    while True:
        try:
            cevap = input(istem).strip()
        except KeyboardInterrupt:
            print("\n  (Ctrl+C burada kopyalamaz. Program açık, devam et. Çıkmak için q)")
            continue
        if cevap.lower() == "q":
            raise Cikis
        return cevap


def ilanda_gecmeyenler(cevap: str, ilan_metni: str) -> list[str]:
    """Yazım hatalarını yakalar: ilanda aynen geçmeyen becerileri döndürür."""
    metin = kucuk_harf(ilan_metni)
    return [b.strip() for b in cevap.split(",") if b.strip() and kucuk_harf(b.strip()) not in metin]


def secenekler(alan: str) -> list[str]:
    if alan in MANTIK_ALANLARI:
        return ["evet", "hayır"]
    return IlanBilgisi.model_json_schema()["properties"][alan].get("enum", [])


def sor(alan: str, ilan_metni: str = "") -> str:
    """Geçerli bir cevap alana kadar sorar."""
    liste = secenekler(alan)
    print(f"\n{SORULAR[alan]}")
    if liste:
        print("  " + "   ".join(f"{i}={s}" for i, s in enumerate(liste, start=1)))
    while True:
        cevap = oku("> ")
        if cevap.lower() == "g":
            raise Geri
        if liste and cevap.isdigit() and 1 <= int(cevap) <= len(liste):
            cevap = liste[int(cevap) - 1]
        try:
            etiketi_cevir(alan, cevap)
        except ValueError:
            print("  Geçersiz cevap." + (f" 1-{len(liste)} arası bir numara yaz." if liste else " Sadece sayı yaz."))
            continue
        supheli = ilanda_gecmeyenler(cevap, ilan_metni) if ilan_metni and alan in BECERI_ALANLARI else []
        if supheli:
            print(f"  İlanda aynen geçmiyor: {', '.join(supheli)}")
            if oku("  Böyle kalsın mı? Enter = kalsın, d = yeniden yazacağım: ").lower() == "d":
                continue
        return cevap


def ilani_sor(ilan_metni: str) -> dict[str, str]:
    cevaplar, sira = {}, 0
    while sira < len(ALANLAR):
        try:
            cevaplar[ALANLAR[sira]] = sor(ALANLAR[sira], ilan_metni)
            sira += 1
        except Geri:
            sira = max(0, sira - 1)
    return cevaplar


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
    print(f"{len(satirlar)} ilandan {len(satirlar) - len(kalan)} tanesi bitti. q = çık, g = önceki soru.")
    vscode = shutil.which("code")
    try:
        for satir in kalan:
            yol = HAM_KLASOR / f"{satir['ilan_id']}.txt"
            print(f"\n{'=' * 60}\n{satir['ilan_id']}  ->  {yol}")
            ilan_metni = yol.read_text(encoding="utf-8") if yol.exists() else ""
            if vscode:
                subprocess.run([vscode, str(yol)], check=False)
            while True:
                cevaplar = ilani_sor(ilan_metni)
                print("\nCevapların:")
                for alan, cevap in cevaplar.items():
                    print(f"  {alan}: {cevap or '(boş)'}")
                onay = oku("Kaydetmek için Enter, bu ilana baştan başlamak için b: ").lower()
                if onay != "b":
                    break
            satir.update(cevaplar)
            kaydet(satirlar)
            print("Kaydedildi.")
    except (Cikis, EOFError):
        print("\nÇıkıldı. Kaydedilen ilanlar duruyor, aynı komutla devam edebilirsin.")
        return
    print("\nBütün ilanlar etiketlendi. Şimdi: python src/degerlendir.py")


if __name__ == "__main__":
    main()
