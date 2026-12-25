import os
from pathlib import Path

import psycopg2
from dotenv import load_dotenv

# Загружаем настройки подключения
load_dotenv(Path(__file__).resolve().parents[1] / ".env")

# Подключаемся к PostgreSQL
connection = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)

# Проверяем подключение
cursor = connection.cursor()
cursor.execute("SELECT current_database();")

print("Подключение успешно!")
print("База данных:", cursor.fetchone()[0])

cursor.close()
connection.close()