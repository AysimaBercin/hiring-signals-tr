"""Bir iş ilanından çıkarılacak bilgilerin şeması.

Model bu şemaya uymak zorunda (structured outputs). Bilgi ilanda yoksa:
- sayı ve metin alanları -> None (boş)
- seçenekli alanlar      -> "belirtilmemis"
"""

from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class IlanBilgisi(BaseModel):
    baslik: str = Field(description="İlanın pozisyon başlığı, ilanda yazdığı gibi")

    rol_kategorisi: Literal[
        "veri_analisti",
        "veri_bilimci",
        "veri_muhendisi",
        "ml_ai_muhendisi",
        "is_zekasi",
        "diger",
    ] = Field(description="Pozisyonun en yakın olduğu rol")

    seviye: Literal["stajyer", "junior", "mid", "senior", "lead", "belirtilmemis"] = Field(
        description=(
            "Yalnızca ilanda açıkça yazan seviye; deneyim yılından tahmin etme. "
            "stajyer: stajyer, intern. junior: junior, yeni mezun, new graduate, uzman yardımcısı, assistant specialist. "
            "mid: mid-level, orta seviye. senior: senior, kıdemli. "
            "lead: lead, lider, yönetici, ya da ekip yönetimi görevi. "
            "Sadece 'uzman', 'specialist' ya da 'mühendis' yazıyorsa belirtilmemis"
        )
    )

    min_deneyim_yil: Optional[int] = Field(
        description="İstenen en az deneyim yılı. İlanda sayı yoksa null"
    )

    calisma_sekli: Literal["uzaktan", "hibrit", "ofis", "belirtilmemis"]

    sehir: Optional[str] = Field(description="Çalışma şehri. Yazmıyorsa null")

    egitim: Literal[
        "lise", "onlisans", "lisans", "yuksek_lisans", "doktora", "belirtilmemis"
    ] = Field(description="İstenen en düşük eğitim seviyesi")

    zorunlu_beceriler: List[str] = Field(
        description=(
            "Zorunlu teknik beceriler, kısa ve standart adlarla: Python, SQL, Power BI... "
            "'Şunlardan en az biri' denen listelerde sayılanların hepsini yaz"
        )
    )

    tercih_sebebi_beceriler: List[str] = Field(
        description="'Tercih sebebi', 'artı' gibi ifadelerle geçen teknik beceriler"
    )

    llm_genai_geciyor_mu: bool = Field(
        description="İlanda LLM, üretken yapay zekâ, RAG, prompt gibi kavramlar geçiyor mu"
    )

    ingilizce_isteniyor_mu: bool
