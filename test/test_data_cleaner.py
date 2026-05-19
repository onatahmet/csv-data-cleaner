import pytest
from src.data_cleaner import dataCleaner


def test_init():
    clean_data = dataCleaner("dirty.txt", "clean.txt")

    assert clean_data.dosya_adi == "dirty.txt"
    assert clean_data.temiz_dosya_adi == "clean.txt"


def test_dosya_oku_basarili(tmp_path):
    # Geçici CSV oluştur
    csv_dosya = tmp_path / "test.csv"
    csv_dosya.write_text(
        "ad,yas,maas,sehir,departman\nAhmet,25,5000,Adana,IT", encoding="UTF-8"
    )

    cleaner = dataCleaner(str(csv_dosya), "output.csv")
    satirlar = list(cleaner.dosya_oku())

    assert len(satirlar) == 1
    assert satirlar[0]["ad"] == "Ahmet"
    assert satirlar[0]["yas"] == "25"


def test_dosya_oku_dosya_yok():
    cleaner = dataCleaner("olmayan.csv", "output.csv")
    satirlar = list(cleaner.dosya_oku())  # exception fırlatmıyor, boş dönüyor
    assert satirlar == []


def test_veri_temizle_normal():
    cleaner = dataCleaner("a.csv", "b.csv")
    ham = iter(
        [
            {
                "ad": '"Ahmet"',
                "yas": "25",
                "maas": "5000",
                "sehir": "Adana",
                "departman": "IT",
            }
        ]
    )

    sonuc = list(cleaner.veri_temizle(ham))

    assert sonuc[0]["ad"] == "Ahmet"  # tırnak temizlendi
    assert sonuc[0]["yas"] == 25  # int'e çevrildi
    assert sonuc[0]["maas"] == 5000.0  # float'a çevrildi


def test_veri_temizle_bos_alanlar():
    cleaner = dataCleaner("a.csv", "b.csv")
    ham = iter([{"ad": "Veli", "yas": "", "maas": "", "sehir": "", "departman": "HR"}])

    sonuc = list(cleaner.veri_temizle(ham))

    assert sonuc[0]["yas"] == "NULL"  # boş → NULL
    assert sonuc[0]["maas"] == "NULL"  # boş → NULL
    assert sonuc[0]["sehir"] == "Bilinmiyor"  # boş → Bilinmiyor


def test_veri_temizle_bos_generator():
    cleaner = dataCleaner("a.csv", "b.csv")
    sonuc = list(cleaner.veri_temizle(iter([])))
    assert sonuc == []


def test_temiz_veri_yaz(tmp_path):
    cikti = tmp_path / "processed" / "temiz.csv"
    cleaner = dataCleaner("a.csv", str(cikti))

    satirlar = iter(
        [
            {
                "ad": "Ahmet",
                "yas": 25,
                "maas": 5000.0,
                "sehir": "Adana",
                "departman": "IT",
            }
        ]
    )
    cleaner.temiz_veri_yaz(satirlar)

    icerik = cikti.read_text(encoding="UTF-8")
    assert "Ahmet" in icerik
    assert "25" in icerik


def test_temiz_veri_yaz_header_bir_kez(tmp_path):
    cikti = tmp_path / "processed" / "temiz.csv"
    cleaner = dataCleaner("a.csv", str(cikti))

    satir = {
        "ad": "Ahmet",
        "yas": 25,
        "maas": 5000.0,
        "sehir": "Adana",
        "departman": "IT",
    }
    cleaner.temiz_veri_yaz(iter([satir]))
    cleaner.temiz_veri_yaz(iter([satir]))  # ikinci kez yaz

    icerik = cikti.read_text(encoding="UTF-8")
    # header sadece bir kez olmalı
    assert icerik.count("ad,yas,maas") == 1
