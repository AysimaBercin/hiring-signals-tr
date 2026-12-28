"""Çıkarılan tablodan araştırma sorularını cevaplar, grafikleri çizer.

Çalıştırma:
    python src/analiz.py

Girdi:  data/processed/ilanlar.jsonl
Çıktı:  reports/analiz.md, reports/grafikler/*.png
"""

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from beceriler import standart_ad, kucuk_harf

KOK = Path(__file__).resolve().parent.parent
CIKTI_JSONL = KOK / "data" / "processed" / "ilanlar.jsonl"
RAPOR = KOK / "reports" / "analiz.md"
GRAFIKLER = KOK / "reports" / "grafikler"

MAVI, ZEMIN, YAZI, SOLUK = "#257de0", "#ffffff", "#191919", "#666666"
ADLAR = {
    "veri_analisti": "Veri analisti", "veri_bilimci": "Veri bilimci", "veri_muhendisi": "Veri mühendisi",
    "ml_ai_muhendisi": "ML / AI mühendisi", "is_zekasi": "İş zekâsı", "diger": "Diğer",
    "uzaktan": "Uzaktan", "hibrit": "Hibrit", "ofis": "Ofis", "belirtilmemis": "Belirtilmemiş",
    "stajyer": "Stajyer", "junior": "Junior", "mid": "Mid", "senior": "Senior", "lead": "Lead",
}


def tabloyu_oku(yol: Path) -> pd.DataFrame:
    return pd.DataFrame([json.loads(s) for s in yol.read_text(encoding="utf-8").splitlines() if s.strip()])


def beceri_say(tablo: pd.DataFrame) -> pd.Series:
    """Her beceri kaç ilanda geçiyor. Bir ilanda iki kez geçse de bir sayılır."""
    gorunen_ad, sayim = {}, {}
    for zorunlu, tercih in zip(tablo["zorunlu_beceriler"], tablo["tercih_sebebi_beceriler"]):
        adlar = {}
        for beceri in [*zorunlu, *tercih]:
            ad = standart_ad(beceri)
            adlar.setdefault(kucuk_harf(ad), ad)
        for anahtar, ad in adlar.items():
            gorunen_ad.setdefault(anahtar, ad)
            sayim[anahtar] = sayim.get(anahtar, 0) + 1
    seri = pd.Series({gorunen_ad[k]: v for k, v in sayim.items()}, dtype="int64")
    # Eşitlikte ada göre sırala ki her çalıştırmada aynı sonuç çıksın
    return seri.sort_index().sort_values(ascending=False, kind="stable")


def cubuk_ciz(seri: pd.Series, toplam: int, baslik: str, dosya: Path) -> None:
    seri = seri.iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 1.3 + 0.36 * len(seri)), dpi=150, facecolor=ZEMIN)
    ax.set_facecolor(ZEMIN)
    ax.barh([str(a) for a in seri.index], seri.values, color=MAVI, height=0.62)
    for y, deger in enumerate(seri.values):
        ax.text(deger + seri.max() * 0.012, y, f"{deger}  (%{100 * deger / toplam:.0f})",
                va="center", fontsize=9, color=SOLUK)
    ax.set_xlim(0, seri.max() * 1.16)
    ax.set_xticks([])
    ax.tick_params(axis="y", length=0, labelsize=10, labelcolor=YAZI)
    for kenar in ax.spines.values():
        kenar.set_visible(False)
    fig.suptitle(baslik, x=0.02, ha="left", fontsize=13, fontweight="bold", color=YAZI)
    fig.text(0.02, 0.015, f"{toplam} ilan üzerinden", fontsize=8.5, color=SOLUK)
    fig.tight_layout(rect=(0, 0.03, 1, 0.98))
    fig.savefig(dosya, facecolor=ZEMIN)
    plt.close(fig)


def iki_grup_tablosu(tablo: pd.DataFrame) -> list[str]:
    ai = tablo[tablo["rol_kategorisi"] == "ml_ai_muhendisi"]
    veri = tablo[tablo["rol_kategorisi"] != "ml_ai_muhendisi"]
    sol, sag = beceri_say(ai).head(5), beceri_say(veri).head(5)
    satirlar = [f"| ML / AI mühendisi ({len(ai)} ilan) | Diğer veri rolleri ({len(veri)} ilan) |", "|---|---|"]
    for i in range(max(len(sol), len(sag))):
        hucreler = [f"{s.index[i]}: {s.iloc[i]}" if i < len(s) else "" for s in (sol, sag)]
        satirlar.append(f"| {' | '.join(hucreler)} |")
    return satirlar


def oran(sayi: int, toplam: int) -> str:
    return f"{sayi}/{toplam} (%{100 * sayi / toplam:.0f})" if toplam else "veri yok"


def main() -> None:
    if not CIKTI_JSONL.exists():
        sys.exit("Model çıktısı yok. Önce: python src/cikar.py")
    tablo = tabloyu_oku(CIKTI_JSONL)
    n = len(tablo)
    if n == 0:
        sys.exit("Model çıktısı boş.")
    GRAFIKLER.mkdir(parents=True, exist_ok=True)

    beceriler = beceri_say(tablo)
    roller = tablo["rol_kategorisi"].map(ADLAR).value_counts()
    calisma = tablo["calisma_sekli"].map(ADLAR).value_counts()
    if len(beceriler):
        cubuk_ciz(beceriler.head(15), n, "En çok istenen beceriler", GRAFIKLER / "beceriler.png")
    cubuk_ciz(roller, n, "İlanların rollere dağılımı", GRAFIKLER / "roller.png")
    cubuk_ciz(calisma, n, "Çalışma şekli", GRAFIKLER / "calisma_sekli.png")

    junior = tablo[tablo["seviye"].isin(["stajyer", "junior"])]
    junior_yil = junior["min_deneyim_yil"].dropna()
    llm = int(tablo["llm_genai_geciyor_mu"].sum())
    ingilizce = int(tablo["ingilizce_isteniyor_mu"].sum())

    satirlar = [
        "# Analiz", "",
        f"{n} ilan. Bu, piyasanın tamamı değil küçük bir örneklem; oranlar kesin sonuç değil, işarettir.", "",
        "## 1. En çok istenen beceriler", "", "![En çok istenen beceriler](grafikler/beceriler.png)", "",
        "Yapay zekâ ilanları ve diğer veri ilanları farklı beceriler istiyor:", "",
        *iki_grup_tablosu(tablo),
        "", "## 2. Junior ilanları kaç yıl deneyim istiyor?", "",
        f"- Stajyer ya da junior ilan sayısı: {len(junior)}",
        f"- Yıl belirtenler: {oran(len(junior_yil), len(junior))}",
    ]
    if len(junior_yil):
        satirlar.append(f"- Yıl belirtenlerde ortanca: {junior_yil.median():g} yıl, "
                        f"en yüksek: {junior_yil.max():g} yıl")
    satirlar += [
        "", "## 3. LLM ve üretken yapay zekâ", "", f"- Geçtiği ilanlar: {oran(llm, n)}", "",
        "| Rol | LLM geçen ilan |", "|---|---|",
    ]
    for rol, grup in tablo.groupby("rol_kategorisi"):
        satirlar.append(f"| {ADLAR[rol]} | {oran(int(grup['llm_genai_geciyor_mu'].sum()), len(grup))} |")
    satirlar += [
        "", "## 4. Çalışma şekli", "", "![Çalışma şekli](grafikler/calisma_sekli.png)", "",
        "## Örneklem", "", "![Roller](grafikler/roller.png)", "",
        f"- İngilizce isteyen ilanlar: {oran(ingilizce, n)}",
        "- LLM sonucu örneklemden etkilenir: AI ilanları fazla toplandıysa oran da yükselir. "
        "Bu yüzden rollere göre bakmak daha doğrudur.",
    ]
    RAPOR.write_text("\n".join(satirlar) + "\n", encoding="utf-8")
    print(f"{n} ilan analiz edildi: {RAPOR}")


if __name__ == "__main__":
    main()
