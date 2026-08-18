# Web Sitesi Sağlık ve Kırık Bağlantı Kontrol Sistemi

Staj kapsamında geliştirdiğim bu Python/Streamlit uygulaması, bir web
sayfasındaki bağlantıları bulur, HTTP durumlarını ve yanıt sürelerini kontrol
eder ve sonuçları anlaşılır bir panel ile CSV raporu olarak sunar.

> Bu depo örnek uygulama kodlarını içerir. Kuruma ait URL, kullanıcı bilgisi,
> ham veri veya başka bir gizli bilgi içermez.

## Özellikler

- Göreli ve tam web adreslerini bulma
- Tekrarlanan bağlantıları ayıklama
- HTTP durum kodu ve yanıt süresi ölçme
- Çalışan, şüpheli ve hatalı bağlantıları sınıflandırma
- Sonuçları filtreleme ve CSV olarak indirme

## Kurulum

Bilgisayarda Python 3.10 veya daha yeni bir sürüm kurulu olmalıdır.

```powershell
cd web-sitesi-saglik-kontrol-sistemi
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Çalıştırma

```powershell
streamlit run app.py
```

Komut çalışınca tarayıcıda açılan ekrana kontrol edilecek sayfanın adresini
yazıp **Bağlantıları tara** düğmesine basın.

## Testler

```powershell
pytest
```

## Önemli notlar

- Yalnızca kontrol etme izniniz bulunan genel veya kurum içi sayfaları tarayın.
- İlk sürüm yalnızca girilen sayfadaki bağlantıları kontrol eder; bütün siteyi
  dolaşmaz.
- `403`, `405` ve `429` yanıtları her zaman kırık bağlantı anlamına gelmez.
  Sunucu otomatik kontrollere izin vermiyor olabilir; bu nedenle bu sonuçlar
  "Manuel kontrol gerekli" olarak gösterilir.
- Büyük sayfalarda çok sayıda bağlantı olduğundan tarama zaman alabilir.
