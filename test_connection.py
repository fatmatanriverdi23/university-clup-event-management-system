
from config.db_config import get_connection

try:
    connection = get_connection()
    print("Veritabanı bağlantısı başarılı!")

    cursor = connection.cursor()
    cursor.execute("SELECT DB_NAME()")
    print("Bağlanılan veritabanı:", cursor.fetchone()[0])

    connection.close()

except Exception as error:
    print("Bağlantı hatası:", error)
