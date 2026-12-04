from pathlib import Path

import pandas as pd


def main():
    csv_path = Path(__file__).resolve().with_name("PandasSample.csv")
    data = pd.read_csv(csv_path, encoding="utf-8-sig", parse_dates=["판매날짜"])
    data["연도"] = data["판매날짜"].dt.year
    data["매출액"] = data["가격"] * data["수량"]

    annual = (
        data.groupby("연도")
        .agg(판매건수=("제품명", "size"), 판매수량=("수량", "sum"), 매출액=("매출액", "sum"))
        .reindex([2024, 2025, 2026], fill_value=0)
    )
    category_sales = data.groupby("카테고리")["매출액"].sum().sort_values(ascending=False)
    excel_path = csv_path.with_name("PandasCategorySales.xlsx")
    category_sales.to_excel(excel_path, sheet_name="카테고리별 판매금액")

    print("연도별 판매 집계")
    print(annual.to_string())
    print("\n카테고리별 판매금액")
    print(category_sales.to_string())
    print(f"\n엑셀 파일 저장: {excel_path}")


if __name__ == "__main__":
    main()
