# Gerçek Zamanlı Alan Kullanım ve Yoğunluk Takibi

## Proje Amacı
Bu proje, bir alanda kamera görüntüsünden gerçek zamanlı olarak kişi tespiti, takibi ve bölgesel yoğunluk analizi yapar. Kullanıcı, alan üzerinde istediği bölgeleri (ROI) tanımlar ve sistem, hem bu bölgelerde hem de genel alanda kişi sayısını, giriş/çıkışları ve yoğunluk değişimini analiz eder. Sonuçlar canlı bir dashboard üzerinden izlenebilir ve raporlar CSV ile alınabilir.

## Özellikler
- **Gerçek zamanlı insan tespiti ve takibi (YOLOv8 + DeepSORT)**
- **Kullanıcı tanımlı çokgen ROI (bölge) ile bölgesel analiz**
- **Her frame ve bölge için kişi yoğunluğu ve giriş/çıkış analizi**
- **SQLite veritabanında video bazlı veri saklama**
- **Streamlit tabanlı modern dashboard**
- **CSV rapor üretimi ve matplotlib ile otomatik görselleştirme**
- **Çoklu video desteği, video bazında analiz ve karşılaştırma**

## Modüller
- `main.py` : Tüm pipeline (video input, detection, tracking, analytics, db)
- `detection.py` : YOLOv8 ile insan tespiti
- `tracking.py` : DeepSORT ile kişi takibi
- `analytics.py` : ROI ve bölge analizi
- `db.py` : SQLite veritabanı yönetimi
- `dashboard.py` : Streamlit ile canlı ve geçmiş veri görselleştirme
- `reporting.py` : CSV rapor üretimi ve matplotlib ile grafik

## Kurulum
1. Gerekli Python paketlerini yükleyin:
   ```bash
   pip install -r requirements.txt
   ```
2. `data/` klasörüne video dosyalarınızı ekleyin (örn. `data/test1.mp4`).
3. Proje kökünde `reports/` klasörü oluşturulmuş olmalı (otomatik de oluşur).

## Kullanım
### 1. Video İşleme ve Veri Toplama
```bash
python src/main.py
```
- İlk frame'de, video üzerinde istediğiniz kadar çokgen ROI çizin (sol tık: nokta, Enter: tamamla, n: yeni ROI, q: bitir).
- Video işlendikçe, kişi tespiti, takibi ve bölge analizi yapılır, veriler veritabanına kaydedilir.

### 2. Dashboard ile Analiz
```bash
streamlit run src/dashboard.py
```
- Sol menüden video seçin, farklı analiz sayfalarını inceleyin.
- Tüm istatistikler ve grafikler seçilen videoya göre güncellenir.

### 3. Raporlama ve Görselleştirme
```bash
python src/reporting.py
```
- `reports/` klasöründe CSV raporlar ve matplotlib ile otomatik grafikler oluşur.

## Örnek Akış
1. Video işlenir, ROI'ler çizilir.
2. Dashboard'da bölge bazında kişi sayısı, yoğunluk, kişi takibi ve zaman serisi analizleri izlenir.
3. Raporlar alınır, grafikler dışa aktarılır.

## Ekran Görüntüsü Önerileri
- ROI çizimi yapılan video frame'i
- Dashboard genel bakış ve bölge analizi sayfaları
- Matplotlib ile üretilen örnek grafikler

## Kullanılan Teknolojiler
- Python 3.8+
- OpenCV, Ultralytics YOLOv8, deep-sort-realtime
- Streamlit, Plotly, Matplotlib, Pandas
- SQLite
