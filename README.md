# Üniversite Kulüp ve Etkinlik Yönetim Sistemi

## Proje Hakkında

Bu proje, üniversite bünyesindeki öğrenci kulüplerinin yönetimini, kulüp üyeliklerini ve etkinlik süreçlerini dijital ortamda gerçekleştirmek amacıyla geliştirilmiş bir masaüstü uygulamasıdır.

Uygulama sayesinde öğrenciler kulüpleri görüntüleyebilir, kulüplere üye olabilir, etkinlikleri inceleyebilir ve etkinliklere kayıt yaptırabilir. Kulüp yöneticileri ise kulüplerine ait bilgileri, üyeleri ve etkinlikleri yönetebilir.

Proje, Python programlama dili kullanılarak geliştirilmiş olup Microsoft SQL Server ilişkisel veritabanı ile entegre çalışmaktadır.

## Özellikler

### Öğrenci / Üye İşlemleri
- Öğrenci e-posta adresi üzerinden giriş yapabilme.
- Üyesi olunan kulüpleri görüntüleyebilme.
- Sistemdeki diğer kulüpleri keşfedebilme ve kulüplere üyelik başvurusu yerine doğrudan üyelik kaydı oluşturabilme.
- Yaklaşan etkinlikleri ve geçmiş etkinlikleri görüntüleyebilme.
- Etkinliklere kayıt yaptırabilme.
- Etkinlik duyurularını görüntüleyebilme.
- Etkinlik kayıt ve katılım durumlarını takip edebilme.

### Kulüp Yönetici İşlemleri
- Kulüp bilgilerini görüntüleme ve düzenleme.
- Kulüp üyelerini listeleme ve üyelik durumlarını yönetme.
- Yeni etkinlik oluşturma.
- Mevcut etkinlik bilgilerini güncelleme.
- Etkinlikleri iptal etme veya silme.
- Etkinlik kontenjanlarını ve kayıt sayılarını takip etme.
- Etkinlik katılım durumlarını ve yoklamaları yönetme.

### Veritabanı Yönetimi
Proje Microsoft SQL Server kullanılarak oluşturulmuş ilişkisel bir veritabanı üzerinde çalışmaktadır.

Veritabanı aşağıdaki temel tablolardan oluşmaktadır:

- **OGRENCI:** Öğrenci bilgilerini tutar.
- **BOLUM:** Üniversite bölümlerini tutar.
- **DANISMAN:** Kulüp danışmanlarının bilgilerini tutar.
- **KULUP:** Kulüp bilgilerini ve yönetici ilişkilerini tutar.
- **UYELIK:** Öğrencilerin kulüplerle olan üyelik ilişkilerini tutar.
- **ETKINLIK:** Kulüpler tarafından düzenlenen etkinlikleri tutar.
- **ETKINLIK_KAYIT:** Öğrencilerin etkinlik kayıtlarını ve katılım durumlarını tutar.

Tablolar arasındaki ilişkiler birincil anahtarlar ve yabancı anahtarlar aracılığıyla kurulmuştur. Ayrıca veri bütünlüğünü sağlamak amacıyla UNIQUE, CHECK kısıtları ve trigger kullanılmıştır.

## Kullanılan Teknolojiler

- **Python:** Uygulamanın temel programlama dili.
- **CustomTkinter:** Kullanıcı arayüzünün geliştirilmesi.
- **Microsoft SQL Server:** İlişkisel veritabanı yönetimi.
- **pyodbc:** Python ile SQL Server arasındaki bağlantı.
- **ODBC Driver 18 for SQL Server:** Veritabanı bağlantı sürücüsü.
- **python-dotenv:** Veritabanı bağlantı bilgilerinin ortam değişkenleri üzerinden yönetilmesi.
- **Docker:** SQL Server ortamının oluşturulması ve çalıştırılması.

## Proje Yapısı

- `config/`: Veritabanı bağlantı ayarları.
- `db/`: Kimlik doğrulama ve giriş işlemleri.
- `repositories/`: Veritabanı sorguları ve veri erişim işlemleri.
- `services/`: Uygulama iş mantığı ve servis katmanı.
- `ui/`: Kullanıcı arayüzü bileşenleri ve sayfaları.
- `sql/`: Veritabanı oluşturma, güncelleme ve örnek veri SQL dosyaları.
- `main.py`: Uygulamanın başlangıç noktası.

## Kurulum ve Çalıştırma

Gerekli kurulum adımları ve veritabanı yapılandırması için aşağıdaki talimatları takip edebilirsiniz:

1. Docker Desktop kurulur ve SQL Server container'ı başlatılır.
2. Microsoft ODBC Driver 18 for SQL Server yüklenir.
3. `sql/` klasöründeki SQL dosyaları sırasıyla çalıştırılarak veritabanı oluşturulur ve örnek veriler eklenir: `create_tables.sql`, `create_views.sql`, `sample_data.sql`, `past_events_data.sql`.
4. `.env.example` dosyası `.env` olarak kopyalanır ve veritabanı bağlantı bilgileri düzenlenir.
5. Gerekli Python paketleri yüklenir:

```bash
pip install -r requirements.txt
```

6. Uygulama başlatılır:

```bash
python main.py
```
