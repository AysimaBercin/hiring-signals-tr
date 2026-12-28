"""Modelin çıkardığı bilgileri elle etiketlenmiş ilanlarla karşılaştırır.

Çalıştırma:
    python src/degerlendir.py

Girdi:  data/etiketler/etiketler.csv         -> elle yazılan etiketler
        data/etiketler/etiketler_claude.csv  -> Claude Opus 5.6'nın yazdığı etiketler (varsa)
        data/processed/ilanlar.jsonl
Çıktı:  reports/dogruluk.md
"""

import csv
import json
import math
import sys
from pathlib import Path

from beceriler import beceri_kumesi, kucuk_harf
from sema import IlanBilgisi

KOK = Path(__file__).resolve().parent.parent
ETIKET_CSV = KOK / "data" / "etiketler" / "etiketler.csv"
CLAUDE_CSV = KOK / "data" / "etiketler" / "etiketler_claude.csv"
CIKTI_JSONL = KOK / "data" / "processed" / "ilanlar.jsonl"
RAPOR = KOK / "reports" / "dogruluk.md"

BECERI_ALANLARI = ("zorunlu_beceriler", "tercih_sebebi_beceriler")
MANTIK_ALANLARI = ("llm_genai_geciyor_mu", "ingilizce_isteniyor_mu")
BOS_OLABILIR = ("min_deneyim_yil", "sehir")
TEK_DEGERLI = [a for a in IlanBilgisi.model_fields if a not in BECERI_ALANLARI and a != "baslik"]


def etiketi_cevir(alan: str, hucre: str):
    """Tablodaki yazıyı modelin çıktısıyla aynı türe çevirir."""
    hucre = (hucre or "").strip()
    if alan in BECERI_ALANLARI:
        return [b.strip() for b in hucre.split(",") if b.strip()]
    if not hucre:
        if alan in BOS_OLABILIR:
            return None
        raise ValueError(f"{alan} boş bırakılmış")
    if alan in MANTIK_ALANLARI:
        cevaplar = {"evet": True, "hayır": False, "hayir": False}
        cevap = cevaplar.get(kucuk_harf(hucre))
        if cevap is None:
            raise ValueError(f"{alan}: 'evet' ya da 'hayır' olmalı, '{hucre}' yazılmış")
        return cevap
    if alan == "min_deneyim_yil":
        if not hucre.isdigit():
            raise ValueError(f"{alan}: tam sayı olmalı, '{hucre}' yazılmış")
        return int(hucre)
    if alan == "sehir":
        return hucre
    secenekler = IlanBilgisi.model_json_schema()["properties"][alan]["enum"]
    if hucre not in secenekler:
        raise ValueError(f"{alan}: '{hucre}' geçerli değil. Seçenekler: {', '.join(secenekler)}")
    return hucre


def etiketleri_oku(yol: Path) -> dict[str, dict]:
    """Doldurulmuş satırları okur. Tamamen boş satırlar henüz etiketlenmemiş sayılır."""
    etiketler, hatalar = {}, []
    with yol.open(encoding="utf-8-sig", newline="") as f:
        for satir in csv.DictReader(f, delimiter=";"):
            ilan_id = satir.pop("ilan_id")
            if not any((h or "").strip() for h in satir.values()):
                continue
            kayit = {}
            for alan in (*TEK_DEGERLI, *BECERI_ALANLARI):
                try:
                    kayit[alan] = etiketi_cevir(alan, satir[alan])
                except ValueError as hata:
                    hatalar.append(f"{ilan_id} -> {hata}")
            etiketler[ilan_id] = kayit
    if hatalar:
        sys.exit("Etiket tablosunda düzeltilmesi gerekenler:\n  " + "\n  ".join(hatalar))
    return etiketler


def ayni_mi(alan: str, dogru, tahmin) -> bool:
    if alan == "sehir" and dogru and tahmin:
        return kucuk_harf(dogru).strip() == kucuk_harf(tahmin).strip()
    return dogru == tahmin


def guven_araligi(basari: int, toplam: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson %95 güven aralığı. Az sayıda örnekte ne kadar emin olabileceğimizi gösterir."""
    if toplam == 0:
        return 0.0, 0.0
    p = basari / toplam
    payda = 1 + z**2 / toplam
    orta = (p + z**2 / (2 * toplam)) / payda
    pay = z * math.sqrt(p * (1 - p) / toplam + z**2 / (4 * toplam**2)) / payda
    return max(0.0, orta - pay), min(1.0, orta + pay)


def beceri_olc(ciftler) -> dict:
    """ciftler: (elle yazılan beceriler, modelin becerileri) listesi."""
    ortak = fazla = eksik = 0
    for dogru, tahmin in ciftler:
        d, t = beceri_kumesi(dogru), beceri_kumesi(tahmin)
        ortak += len(d & t)
        fazla += len(t - d)
        eksik += len(d - t)
    kesinlik = ortak / (ortak + fazla) if ortak + fazla else None
    duyarlilik = ortak / (ortak + eksik) if ortak + eksik else None
    toplam = 2 * ortak + fazla + eksik
    return {"kesinlik": kesinlik, "duyarlilik": duyarlilik,
            "f1": 2 * ortak / toplam if toplam else None, "fazla": fazla, "eksik": eksik}


def yuzde(x) -> str:
    return "-" if x is None else f"%{100 * x:.0f}"


def goster(deger) -> str:
    if deger is None:
        return "(boş)"
    if isinstance(deger, bool):
        return "evet" if deger else "hayır"
    return str(deger)


def rapor_yaz(etiketler: dict, tahminler: dict, claude_idler: frozenset = frozenset()) -> str:
    idler = sorted(etiketler.keys() & tahminler.keys())
    satirlar = ["# Doğruluk ölçümü", "",
                f"Etiketlenmiş {len(idler)} ilan, modelin çıktısıyla alan alan karşılaştırıldı.", "",
                f"- İnsanın etiketlediği ilan: {len(set(idler) - claude_idler)}",
                f"- Claude Opus 5.6'nın etiketlediği ilan: {len(set(idler) & claude_idler)}", "",
                "## Tek değerli alanlar", "",
                "| Alan | Doğru | Doğruluk | %95 güven aralığı |", "|---|---|---|---|"]
    yanlislar = []
    for alan in TEK_DEGERLI:
        dogru_sayisi = 0
        for i in idler:
            d, t = etiketler[i][alan], tahminler[i][alan]
            if ayni_mi(alan, d, t):
                dogru_sayisi += 1
            else:
                bos = d is None or d == "belirtilmemis"
                kacirdi = t is None or t == "belirtilmemis"
                tur = "ekleme" if bos else "kaçırma" if kacirdi else "karıştırma"
                yanlislar.append((i, alan, goster(d), goster(t), tur))
        alt, ust = guven_araligi(dogru_sayisi, len(idler))
        satirlar.append(f"| `{alan}` | {dogru_sayisi}/{len(idler)} | {yuzde(dogru_sayisi / len(idler))} "
                        f"| {yuzde(alt)} - {yuzde(ust)} |")

    satirlar += ["", "## Beceriler", "",
                 "| Alan | Kesinlik | Duyarlılık | F1 | Modelin eklediği | Modelin kaçırdığı |",
                 "|---|---|---|---|---|---|"]
    for alan in BECERI_ALANLARI:
        s = beceri_olc([(etiketler[i][alan], tahminler[i][alan]) for i in idler])
        satirlar.append(f"| `{alan}` | {yuzde(s['kesinlik'])} | {yuzde(s['duyarlilik'])} | {yuzde(s['f1'])} "
                        f"| {s['fazla']} | {s['eksik']} |")
    satirlar += ["", "Kesinlik: modelin yazdığı becerilerin kaçı doğru. "
                 "Duyarlılık: ilandaki becerilerin kaçını buldu.",
                 "", "## Farklar", ""]
    if yanlislar:
        satirlar += ["| İlan | Alan | Etiket | Model | Fark türü |", "|---|---|---|---|---|"]
        satirlar += [f"| {' | '.join(y)} |" for y in yanlislar]
        satirlar += ["", "Ekleme: etikette yok, model yazmış. Kaçırma: etikette var, model boş bırakmış. "
                     "Karıştırma: ikisi de dolu ama farklı."]
    else:
        satirlar.append("Tek değerli alanlarda fark yok.")
    return "\n".join(satirlar) + "\n"


def main() -> None:
    if not ETIKET_CSV.exists():
        sys.exit("Etiket tablosu yok. Önce: python src/etiketle.py")
    if not CIKTI_JSONL.exists():
        sys.exit("Model çıktısı yok. Önce: python src/cikar.py")
    elle = etiketleri_oku(ETIKET_CSV)
    claude = etiketleri_oku(CLAUDE_CSV) if CLAUDE_CSV.exists() else {}
    claude = {i: e for i, e in claude.items() if i not in elle}
    etiketler = {**claude, **elle}
    tahminler = {}
    for satir in CIKTI_JSONL.read_text(encoding="utf-8").splitlines():
        if satir.strip():
            kayit = json.loads(satir)
            tahminler[kayit["ilan_id"]] = kayit

    eksikler = sorted(etiketler.keys() - tahminler.keys())
    if eksikler:
        print(f"Uyarı: model çıktısı olmayan ilanlar ölçüme girmedi: {', '.join(eksikler)}")
    if not etiketler.keys() & tahminler.keys():
        sys.exit("Karşılaştırılacak ilan yok: tablo henüz doldurulmamış.")

    rapor = rapor_yaz(etiketler, tahminler, frozenset(claude))
    RAPOR.parent.mkdir(exist_ok=True)
    RAPOR.write_text(rapor, encoding="utf-8")
    print(rapor)


if __name__ == "__main__":
    main()
