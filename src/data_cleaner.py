import csv
import logging
import os
from typing import Generator
from . import logging_config

logla = logging.getLogger(__name__)


class dataCleaner:
    """
    CSV dosyalarını okuyup temizleyerek yeni bir dosyaya yazan sınıf.

    Attributes:
        dosya_adi (str): Okunacak ham CSV dosyasının yolu.
        temiz_dosya_adi (str): Temizlenmiş verinin yazılacağı CSV dosyasının yolu.
    """

    def __init__(self, dosya_adi: str, temiz_dosya_adi: str) -> None:
        """
        dataCleaner sınıfını başlatır.

        Args:
            dosya_adi (str): Okunacak ham CSV dosyasının yolu.
            temiz_dosya_adi (str): Temizlenmiş verinin yazılacağı CSV dosyasının yolu.

        Returns:
            None
        """
        self.dosya_adi = dosya_adi
        self.temiz_dosya_adi = temiz_dosya_adi

    def dosya_oku(self) -> Generator[dict, None, None]:
        """
        CSV dosyasını satır satır okuyup generator olarak döndürür.

        Her satırı dict formatında verir. Büyük dosyalarda bellek tasarrufu
        sağlamak için liste yerine generator kullanılmıştır.

        Returns:
            Generator[dict, None, None]: Her iterasyonda bir CSV satırını
                temsil eden sözlük döner. Dosya bulunamazsa hiçbir şey
                yield etmez, CRITICAL log yazarak sonlanır.

        Yields:
            dict: CSV'nin her satırını temsil eden sözlük.
                  Anahtarlar CSV'nin başlık satırından gelir.
                  Örnek: {'ad': 'Ahmet', 'yas': '25', 'maas': '5000', 'sehir': 'Adana'}

        Raises:
            FileNotFoundError: Belirtilen dosya bulunamazsa CRITICAL log
                               yazar ve fonksiyon sonlanır, exception
                               yukarı fırlatılmaz.

        Example:
            >>> cleaner = dataCleaner("data/raw/data.csv", "data/processed/temiz.csv")
            >>> for satir in cleaner.dosya_oku():
            ...     print(satir)
            {'ad': 'Ahmet', 'yas': '25', 'maas': '5000', 'sehir': 'Adana', 'departman': 'IT'}
        """
        try:
            with open(self.dosya_adi, "r", encoding="UTF-8") as f:
                logla.info("Dosya okunmaya basladi")
                reader = csv.DictReader(f)
                for line in reader:
                    yield line
            logla.info("Dosya okuma islemi tamamlandi")
        except FileNotFoundError:
            logla.critical("Dosya bulunamadi, islem basarisiz!")

    def veri_temizle(
        self, satirlar: Generator[dict, None, None]
    ) -> Generator[dict, None, None]:
        """
        Ham satırları alıp temizleyerek generator olarak döndürür.

        Uygulanan temizlik işlemleri:
            - ad    : Baştaki/sondaki tırnak ve boşluklar temizlenir.
            - yas   : Boşsa "NULL" (str), doluysa int'e çevrilir.
            - maas  : Boşsa "NULL" (str), doluysa float'a çevrilir.
            - sehir : Boşsa "Bilinmiyor", doluysa baştaki/sondaki boşluklar temizlenir.

        Args:
            satirlar (Generator[dict, None, None]): dosya_oku() fonksiyonundan
                gelen ham satır generator'ı.

        Returns:
            Generator[dict, None, None]: Her iterasyonda temizlenmiş bir satırı
                temsil eden sözlük döner. Gelen generator boşsa hiçbir şey
                yield etmez.

        Yields:
            dict: Temizlenmiş satırı temsil eden sözlük.
                  Örnek: {'ad': 'Ahmet', 'yas': 25, 'maas': 5000.0,
                          'sehir': 'Adana', 'departman': 'IT'}

        Example:
            >>> ham = cleaner.dosya_oku()
            >>> for satir in cleaner.veri_temizle(ham):
            ...     print(satir)
            {'ad': 'Ahmet', 'yas': 25, 'maas': 5000.0, 'sehir': 'Adana', 'departman': 'IT'}
        """
        logla.info("Veri temizleme islemi basladi")
        for satir in satirlar:

            satir["ad"] = satir["ad"].strip('"')
            satir["ad"] = satir["ad"].strip()

            if satir["yas"] == "":
                satir["yas"] = "NULL"
            else:
                satir["yas"] = int(satir["yas"])

            if satir["maas"] == "":
                satir["maas"] = "NULL"
            else:
                satir["maas"] = float(satir["maas"])

            if satir["sehir"] == "":
                satir["sehir"] = "Bilinmiyor"
            else:
                satir["sehir"] = satir["sehir"].strip()

            yield satir
        logla.info("Veri temizleme islemi bitti")

    def temiz_veri_yaz(self, satirlar: Generator[dict, None, None]) -> None:
        """
        Temizlenmiş satırları CSV dosyasına yazar.

        Hedef dosya yoksa başlık satırı (header) otomatik eklenir.
        Dosya varsa üzerine yazmak yerine sonuna ekler (append modu).

        Args:
            satirlar (Generator[dict, None, None]): veri_temizle() fonksiyonundan
                gelen temizlenmiş satır generator'ı.

        Returns:
            None: Fonksiyon geriye değer döndürmez, sonucu doğrudan
                  diske yazar.

        Note:
            Yazılan sütunlar sabit olarak şunlardır:
            ["ad", "yas", "maas", "sehir", "departman"]
            CSV'de bu sütunlar dışında veri varsa yazılmaz.
        """
        os.makedirs(os.path.dirname(self.temiz_dosya_adi), exist_ok=True)
        dosya_var_mi = os.path.exists(self.temiz_dosya_adi)
        with open(self.temiz_dosya_adi, "a", encoding="UTF-8", newline="") as file:
            alanlar = ["ad", "yas", "maas", "sehir", "departman"]
            writer = csv.DictWriter(file, fieldnames=alanlar)
            if not dosya_var_mi:
                writer.writeheader()
            for line in satirlar:
                writer.writerow(line)
            logla.info("Dosya yazma islemi tamamlandi")


if __name__ == "__main__":
    veri_isle = dataCleaner(
        dosya_adi="data/raw/data.csv",
        temiz_dosya_adi="data/processed/temiz.csv",
    )
    okunan_veriler = veri_isle.dosya_oku()
    temiz_veriler = veri_isle.veri_temizle(okunan_veriler)
    veri_isle.temiz_veri_yaz(temiz_veriler)
