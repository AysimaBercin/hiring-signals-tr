"""Beceri adlarını tek biçime getirir: "PowerBI", "Power BI" ve "MS Power BI" aynı beceridir.

Yeni bir yazım farkı görürsen ESANLAMLILAR sözlüğüne ekle (anahtarlar küçük harfle).
"""

import re

ESANLAMLILAR = {
    "powerbi": "Power BI",
    "ms power bi": "Power BI",
    "microsoft power bi": "Power BI",
    "spark": "Apache Spark",
    "pyspark": "Apache Spark",
    "kafka": "Apache Kafka",
    "airflow": "Apache Airflow",
    "k8s": "Kubernetes",
    "postgres": "PostgreSQL",
    "ms sql server": "SQL Server",
    "mssql": "SQL Server",
    "microsoft sql server": "SQL Server",
    "microsoft azure": "Azure",
    "amazon web services": "AWS",
    "google cloud": "GCP",
    "google cloud platform": "GCP",
    "scikit learn": "scikit-learn",
    "sklearn": "scikit-learn",
    "llms": "LLM",
    "large language models": "LLM",
    "büyük dil modelleri": "LLM",
    "retrieval-augmented generation": "RAG",
    "retrieval augmented generation": "RAG",
    "prompt": "Prompt Engineering",
    "prompting": "Prompt Engineering",
    "prompt yazma": "Prompt Engineering",
    "prompt oluşturma": "Prompt Engineering",
    "prompt geliştirme": "Prompt Engineering",
    "makine öğrenmesi": "Machine Learning",
    "makine öğrenimi": "Machine Learning",
    "derin öğrenme": "Deep Learning",
    "vector database": "Vector Databases",
    "vektör veritabanları": "Vector Databases",
    "embedding": "Embeddings",
    "etl": "ETL/ELT",
    "veri ambarı": "Data Warehouse",
    "veri modelleme": "Data Modeling",
    "azure synapse analytics": "Azure Synapse",
    "azure databricks": "Databricks",
    "doğal dil işleme": "NLP",
    "statistics": "İstatistik",
    "zaman serisi": "Zaman Serisi Analizi",
    "zaman serisi tahminleme": "Zaman Serisi Analizi",
    "google cloud storage": "Cloud Storage",
    "sap business data cloud": "SAP BDC",
    "sap cds views": "CDS",
    "sap odp": "ODP",
    "fabric data factory": "Microsoft Fabric Data Factory",
    "qliksense": "Qlik Sense",
    "sap businessobjects": "SAP Business Objects",
    "sap powerdesigner": "SAP Power Designer",
    "ms excel": "Excel",
    "microsoft excel": "Excel",
}


def kucuk_harf(metin: str) -> str:
    """Karşılaştırma için küçük harf. "İ" harfinin görünmez nokta bırakmasını önler."""
    return metin.replace("İ", "i").lower()


def standart_ad(beceri: str) -> str:
    temiz = re.sub(r"\s+", " ", beceri).strip()
    return ESANLAMLILAR.get(kucuk_harf(temiz), temiz)


def beceri_kumesi(beceriler) -> set[str]:
    """Karşılaştırmaya hazır, küçük harfli ve tekrarsız beceri kümesi."""
    return {kucuk_harf(standart_ad(b)) for b in beceriler if b and b.strip()}
