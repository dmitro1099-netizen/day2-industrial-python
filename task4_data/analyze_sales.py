from pathlib import Path
import matplotlib
matplotlib.use("Agg")  # Сохраняем графики в файлы, не открывая окно.
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
DATA_DIR = Path(__file__).parent
INPUT_FILE = DATA_DIR / "sales.csv"
def main() -> None:
    sales = pd.read_csv(INPUT_FILE, parse_dates=["date"])
    # NumPy векторно вычисляет выручку для всех строк.
    units = sales["units"].to_numpy(dtype=np.int64)
    prices = sales["unit_price"].to_numpy(dtype=np.float64)
    sales["revenue"] = np.round(units * prices, 2)
    print("Первые строки с выручкой:")
    print(sales.head(), end="\n\n")
    large_orders = sales.loc[
        (sales["region"] == "North") & (sales["revenue"] >= 20)
    ]
    print("Заказы North с выручкой не менее 20:")
    print(large_orders[["order_id", "product", "revenue"]], end="\n\n")
    by_region = (
        sales.groupby("region", as_index=False)
        .agg(
            order_count=("order_id", "count"),
            units_sold=("units", "sum"),
            revenue=("revenue", "sum"),
        )
        .sort_values("revenue", ascending=False)
    )
    print("Итоги по регионам:")
    print(by_region, end="\n\n")
    pivot = pd.pivot_table(
        sales,
        index="region",
        columns="product",
        values="revenue",
        aggfunc="sum",
        fill_value=0,
    )
    print("Сводная таблица: выручка по региону и товару:")
    print(pivot)
    by_region.to_csv(DATA_DIR / "region_summary.csv", index=False)
    pivot.to_csv(DATA_DIR / "revenue_pivot.csv")
    by_region.plot(
        x="region",
        y="revenue",
        kind="bar",
        legend=False,
        title="Выручка по регионам",
        ylabel="Выручка",
        xlabel="Регион",
        color="#2878B5",
    )
    plt.tight_layout()
    plt.savefig(DATA_DIR / "revenue_by_region.png", dpi=150)
    plt.close()
    daily = sales.groupby("date", as_index=False)["revenue"].sum()
    plt.figure()
    plt.plot(daily["date"], daily["revenue"], marker="o", color="#E87500")
    plt.title("Выручка по дням")
    plt.xlabel("Дата")
    plt.ylabel("Выручка")
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.savefig(DATA_DIR / "daily_revenue.png", dpi=150)
    plt.close()
    print(f"\nСтрок в исходных данных: {len(sales)}")
    print(f"Общая выручка: {sales['revenue'].sum():.2f}")
    print("Созданы: region_summary.csv, revenue_pivot.csv и два PNG-графика.")
if __name__ == "__main__":
    main()