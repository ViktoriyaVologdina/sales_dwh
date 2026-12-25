
from pathlib import Path
import pandas as pd

# Путь к исходному файлу
file_path = Path(__file__).resolve().parents[1] / "data" / "sales.csv"

# Чтение исходных данных
df = pd.read_csv(file_path)

# 1. Размер датасета
print("\n=== РАЗМЕР ДАТАСЕТА ===")
print(f"Количество строк: {df.shape[0]}")
print(f"Количество столбцов: {df.shape[1]}")

# 2. Первые пять записей
print("\n=== ПЕРВЫЕ 5 ЗАПИСЕЙ ===")
print(df.head().to_string(index=False))

# 3. Названия и типы столбцов
print("\n=== ТИПЫ ДАННЫХ ===")
print(df.dtypes)

# 4. Общая информация
print("\n=== ОБЩАЯ ИНФОРМАЦИЯ ===")
df.info()

# 5. Количество уникальных значений
print("\n=== УНИКАЛЬНЫЕ ЗНАЧЕНИЯ ===")
print(df.nunique())

# 6. Описательная статистика
print("\n=== ОПИСАТЕЛЬНАЯ СТАТИСТИКА ===")
print(df.describe(include="all").to_string())
