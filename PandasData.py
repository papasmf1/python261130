import csv
import random
from datetime import date, timedelta
from pathlib import Path


def main():
    products = [
        ("스마트폰", "스마트폰", 990000),
        ("컴퓨터", "노트북", 1350000),
        ("컴퓨터", "태블릿", 680000),
        ("영상가전", "TV", 1200000),
        ("음향가전", "블루투스 이어폰", 150000),
        ("음향가전", "블루투스 스피커", 89000),
        ("생활가전", "냉장고", 1800000),
        ("생활가전", "세탁기", 950000),
        ("생활가전", "청소기", 320000),
        ("주방가전", "전자레인지", 180000),
    ]
    start_date = date(2024, 1, 1)
    end_date = date(2026, 12, 31)
    rng = random.Random(42)
    output_path = Path(__file__).resolve().with_name("PandasSample.csv")

    with output_path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["판매날짜", "카테고리", "제품명", "가격", "수량"])
        for _ in range(100):
            sale_date = start_date + timedelta(days=rng.randint(0, (end_date - start_date).days))
            category, product, price = rng.choice(products)
            writer.writerow([sale_date.isoformat(), category, product, price, rng.randint(1, 10)])

    print(f"판매 데이터 100건을 저장했습니다: {output_path}")


if __name__ == "__main__":
    main()
