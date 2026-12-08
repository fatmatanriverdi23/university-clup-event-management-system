# university-clup-event-management-system

## Kurulum

### 1. Docker Desktop Kurulumu
- Docker Desktop for Mac uygulamasını indirip kurun.
- Docker Desktop'ı açın.

### 2. SQL Server Kurulumu
- Docker üzerinden SQL Server 2022 container'ı oluşturun.
- Container oluştururken 1433 portunu eşleyin.
- Bir SA şifresi belirleyin ve not edin.

Örnek terminal komutu:

```bash
docker run -e "ACCEPT_EULA=Y" \
-e "MSSQL_SA_PASSWORD=YourStrongPassword123!" \
-p 1433:1433 \
--name sqlserver2022 \
-d mcr.microsoft.com/mssql/server:2022-latest
```

### 3. Microsoft ODBC Driver 18 Kurulumu

SQL Server bağlantısı için Microsoft ODBC Driver 18 kurulmalıdır.

Terminalde sırasıyla çalıştırın:

```bash
brew update
brew install unixodbc
```

Ardından Microsoft ODBC Driver 18'i kurun:

```bash
brew tap microsoft/mssql-release https://github.com/Microsoft/homebrew-mssql-release
brew update
brew install msodbcsql18
```

### 4. SQL Server'a Bağlanma
- SQL Server'a bağlanmak için kullandığınız SQL istemcisini açın.
- Server: `localhost,1433`
- Authentication: SQL Server Authentication
- Username: `sa`
- Password: Docker container oluştururken belirlediğiniz şifre.

### 5. Veritabanını Oluşturma

Projede bulunan `sql` klasöründeki dosyaları aşağıdaki sırayla çalıştırın:

1. `create_tables.sql`
2. `sample_data.sql`

İlk dosya veritabanını ve tabloları oluşturur.
İkinci dosya örnek verileri ekler.

### 6. Python Bağlantı Ayarları
- Proje ana klasöründeki `.env.example` dosyasını kopyalayın.
- Kopyanın adını `.env` olarak değiştirin.
- `DB_PASSWORD` alanına kendi SA şifrenizi yazın.

### 7. Projeyi Çalıştırma

Terminalde proje klasöründeyken:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```
