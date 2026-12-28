import csv
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import analiz
import degerlendir as d
from beceriler import beceri_kumesi, standart_ad
from cikar import ilani_oku


def test_ilan_ust_bilgisi_ayrilir(tmp_path):
    yol = tmp_path / "ilan.txt"
    yol.write_text("Kaynak: https://a.com/1\nTarih: 2026-12-25\n---\nVeri Analisti\n", encoding="utf-8")
    assert ilani_oku(yol) == ({"kaynak": "https://a.com/1", "tarih": "2026-12-25"}, "Veri Analisti")


def test_beceri_adlari_birlesir():
    assert standart_ad(" PowerBI ") == "Power BI"
    assert beceri_kumesi(["PySpark", "Apache Spark", "SQL", "sql", ""]) == {"apache spark", "sql"}


def test_beceri_olcumu():
    s = d.beceri_olc([(["Python", "SQL"], ["python", "Tableau"])])
    assert (s["kesinlik"], s["duyarlilik"], s["f1"]) == (0.5, 0.5, 0.5)
    assert (s["fazla"], s["eksik"]) == (1, 1)
    assert d.beceri_olc([([], [])])["f1"] is None


def test_guven_araligi():
    alt, ust = d.guven_araligi(18, 20)
    assert alt == pytest.approx(0.699, abs=0.002) and ust == pytest.approx(0.972, abs=0.002)


def test_sehir_karsilastirmasi():
    assert d.ayni_mi("sehir", "İstanbul", "istanbul")
    assert not d.ayni_mi("sehir", None, "İstanbul")


def _tablo_yaz(yol, satir):
    alanlar = ["ilan_id", *d.TEK_DEGERLI, *d.BECERI_ALANLARI]
    with yol.open("w", encoding="utf-8-sig", newline="") as f:
        y = csv.DictWriter(f, alanlar, delimiter=";", restval="")
        y.writeheader()
        y.writerow(satir)
        y.writerow({"ilan_id": "ilan_099"})


DOLU = dict(ilan_id="ilan_001", rol_kategorisi="veri_analisti", seviye="junior", min_deneyim_yil="",
            calisma_sekli="hibrit", sehir="İstanbul", egitim="lisans", zorunlu_beceriler="SQL, Python",
            llm_genai_geciyor_mu="Hayır", ingilizce_isteniyor_mu="evet")


def test_etiket_tablosu_ve_rapor(tmp_path):
    yol = tmp_path / "e.csv"
    _tablo_yaz(yol, DOLU)
    etiketler = d.etiketleri_oku(yol)
    assert list(etiketler) == ["ilan_001"]  # boş satır atlandı
    tahmin = {**etiketler["ilan_001"], "min_deneyim_yil": 2}
    rapor = d.rapor_yaz(etiketler, {"ilan_001": tahmin})
    assert "| ilan_001 | min_deneyim_yil | (boş) | 2 | uydurma |" in rapor


def test_hatali_etiket_aciklanir(tmp_path):
    yol = tmp_path / "e.csv"
    _tablo_yaz(yol, {**DOLU, "seviye": "cırak"})
    with pytest.raises(SystemExit, match="cırak"):
        d.etiketleri_oku(yol)


def test_beceri_ilan_basina_bir_sayilir():
    tablo = pd.DataFrame({"zorunlu_beceriler": [["SQL", "sql"], ["SQL"]],
                          "tercih_sebebi_beceriler": [["SQL"], ["PowerBI"]]})
    assert analiz.beceri_say(tablo).to_dict() == {"SQL": 2, "Power BI": 1}


def test_terminalden_etiket_girilir(tmp_path, monkeypatch):
    import etiket_gir

    yol = tmp_path / "e.csv"
    yol.write_text("ilan_id;" + ";".join(etiket_gir.ALANLAR) + "\nilan_005" + ";" * 10 + "\nilan_009" + ";" * 10 + "\n",
                   encoding="utf-8-sig")
    monkeypatch.setattr(etiket_gir, "ETIKET_CSV", yol)
    monkeypatch.setattr(etiket_gir, "HAM_KLASOR", tmp_path)
    monkeypatch.setattr(etiket_gir.shutil, "which", lambda _: None)
    # 9 ve "iki" geçersiz, yeniden sorulmalı; ikinci ilanda çıkılıyor
    cevaplar = iter(["9", "1", "2", "iki", "", "1", "İstanbul", "3", "SQL, Python", "", "2", "1", "", "q"])
    monkeypatch.setattr("builtins.input", lambda _="": next(cevaplar))
    etiket_gir.main()

    etiketler = d.etiketleri_oku(yol)
    assert list(etiketler) == ["ilan_005"]
    e = etiketler["ilan_005"]
    assert (e["rol_kategorisi"], e["seviye"], e["min_deneyim_yil"]) == ("veri_analisti", "junior", None)
    assert e["zorunlu_beceriler"] == ["SQL", "Python"] and e["llm_genai_geciyor_mu"] is False


def test_ctrl_c_kapatmaz_geri_donulur_yazim_hatasi_yakalanir(monkeypatch):
    import etiket_gir

    adimlar = iter(["1", "g", "2", KeyboardInterrupt, "2", "3", "1", "", "1", "Python, PyTorh", "d",
                    "Python, pytorch", "", "1", "2"])

    def sahte_input(_=""):
        adim = next(adimlar)
        if adim is KeyboardInterrupt:
            raise adim
        return adim

    monkeypatch.setattr("builtins.input", sahte_input)
    c = etiket_gir.ilani_sor("Strong Python and PyTorch, 3+ years")
    assert (c["rol_kategorisi"], c["seviye"], c["min_deneyim_yil"]) == ("veri_bilimci", "junior", "3")
    assert c["zorunlu_beceriler"] == "Python, pytorch"


def test_dil_bulunur():
    from etiketle import dil_bul

    assert dil_bul("Python ve SQL bilen, veri analizi için ekip arkadaşı") == "tr"
    assert dil_bul("Experience with Python and SQL in the cloud") == "en"


def test_diller_sirayla_dizilir():
    from etiketle import sirayla_karistir

    assert sirayla_karistir(["t1", "t2"], ["e1", "e2"]) == ["t1", "e1", "t2", "e2"]


def test_liste_yenilenince_etiketler_korunur(tmp_path, monkeypatch):
    import etiketle

    for i in range(4, 8):
        (tmp_path / f"ilan_{i:03}.txt").write_text("Python ve SQL için bir ekip" if i < 6 else "Python and SQL for the team",
                                                   encoding="utf-8")
    yol = tmp_path / "e.csv"
    _tablo_yaz(yol, {**DOLU, "ilan_id": "ilan_005"})
    monkeypatch.setattr(etiketle, "HAM_KLASOR", tmp_path)
    monkeypatch.setattr(etiketle, "ETIKET_CSV", yol)
    monkeypatch.setattr(sys, "argv", ["etiketle.py", "--dil", "karisik", "--adet", "4"])
    etiketle.main()

    with yol.open(encoding="utf-8-sig", newline="") as f:
        satirlar = list(csv.DictReader(f, delimiter=";"))
    assert satirlar[0]["ilan_id"] == "ilan_005" and satirlar[0]["zorunlu_beceriler"] == "SQL, Python"
    assert sorted(s["ilan_id"] for s in satirlar) == ["ilan_004", "ilan_005", "ilan_006", "ilan_007"]
