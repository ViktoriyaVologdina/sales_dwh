
from pathlib import Path
import pandas as pd
import numpy as np

# Загрузка исходных данных
file_path = Path(__file__).resolve().parents[1] / "data" / "sales.csv"
df = pd.read_csv(file_path)

# 1. Проверка пропущенных значений
print("\n=== ПРОПУЩЕННЫЕ ЗНАЧЕНИЯ ===")
print(df.isna().sum())

# 2. Проверка пустых строк
print("\n=== ПУСТЫЕ СТРОКОВЫЕ ЗНАЧЕНИЯ ===")
for column in df.columns:
    if pd.api.types.is_string_dtype(df[column]):
        count = df[column].str.strip().eq("").sum()
        print(f"{column}: {count}")

# 3. Проверка дубликатов
print("\n=== ДУБЛИКАТЫ ===")
print("Полные дубликаты:", df.duplicated().sum())
print("Повторяющиеся Invoice ID:", df["Invoice ID"].duplicated().sum())

# 4. Проверка числовых значений
print("\n=== НЕКОРРЕКТНЫЕ ЧИСЛОВЫЕ ЗНАЧЕНИЯ ===")
print("Цена <= 0:", (df["Unit price"] <= 0).sum())
print("Количество <= 0:", (df["Quantity"] <= 0).sum())
print("Отрицательная себестоимость:", (df["cogs"] < 0).sum())
print("Отрицательный налог:", (df["Tax 5%"] < 0).sum())
print("Сумма покупки <= 0:", (df["Total"] <= 0).sum())
print("Рейтинг вне диапазона 0-10:",
      (~df["Rating"].between(0, 10)).sum())

# 5. Проверка дат и времени
print("\n=== ДАТЫ И ВРЕМЯ ===")
dates = pd.to_datetime(
    df["Date"], format="%m/%d/%Y", errors="coerce"
)
times = pd.to_datetime(
    df["Time"], format="%H:%M", errors="coerce"
)

print("Некорректные даты:", dates.isna().sum())
print("Некорректное время:", times.isna().sum())
print("Начало периода:", dates.min())
print("Конец периода:", dates.max())

# 6. Проверка финансовых расчётов
print("\n=== ФИНАНСОВЫЕ РАСЧЁТЫ ===")

expected_cogs = df["Unit price"] * df["Quantity"]
expected_tax = df["cogs"] * 0.05
expected_total = df["cogs"] + df["Tax 5%"]
expected_income = df["Total"] - df["cogs"]
expected_margin = df["gross income"] / df["Total"] * 100

print("Ошибки расчёта cogs:",
      (~np.isclose(df["cogs"], expected_cogs,
                   rtol=0, atol=0.000001)).sum())

print("Ошибки расчёта налога:",
      (~np.isclose(df["Tax 5%"], expected_tax,
                   rtol=0, atol=0.000001)).sum())

print("Ошибки расчёта Total:",
      (~np.isclose(df["Total"], expected_total,
                   rtol=0, atol=0.000001)).sum())

print("Расхождения gross income:",
      (~np.isclose(df["gross income"], expected_income,
                   rtol=0, atol=0.000001)).sum())

print("Расхождения gross margin percentage:",
      (~np.isclose(df["gross margin percentage"],
                   expected_margin,
                   rtol=0, atol=0.000001)).sum())

# 7. Проверка связи филиалов и городов
print("\n=== СВЯЗЬ ФИЛИАЛОВ И ГОРОДОВ ===")
print(df[["Branch", "City"]]
      .drop_duplicates()
      .sort_values("Branch")
      .to_string(index=False))

print("\nКоличество городов для каждого филиала:")
print(df.groupby("Branch")["City"].nunique())

# 8. Исследование категориальных значений
print("\n=== КАТЕГОРИАЛЬНЫЕ ЗНАЧЕНИЯ ===")

columns = [
    "Branch",
    "City",
    "Customer type",
    "Gender",
    "Product line",
    "Payment"
]

for column in columns:
    print(f"\n{column}:")
    print(df[column].value_counts())