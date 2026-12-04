"""타이타닉 승객 데이터를 정제하고 생존율을 분석합니다.

실행: python TitanicAnalysis.py
필요 패키지: pandas, matplotlib
데이터: https://github.com/mwaskom/seaborn-data/blob/master/titanic.csv
"""

import matplotlib.pyplot as plt
import pandas as pd


DATA_URL = "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/titanic.csv"


def clean_data(raw):
    data = raw.copy()
    print("원본 데이터:", len(data), "건")
    print("\n주요 컬럼의 결측치:")
    columns = ["survived", "pclass", "sex", "age", "fare", "embarked"]
    print(data[columns].isna().sum().to_string())

    data["sex"] = data["sex"].astype("string").str.strip().str.lower()
    data["embarked"] = data["embarked"].astype("string").str.strip().str.upper()
    for column in ["survived", "pclass", "age", "fare"]:
        data[column] = pd.to_numeric(data[column], errors="coerce")

    # 식별자가 없으므로 값이 같은 행도 서로 다른 승객일 수 있습니다.
    valid = (
        data["survived"].isin([0, 1])
        & data["pclass"].isin([1, 2, 3])
        & data["sex"].isin(["male", "female"])
    )
    print("\n필수 값이 없거나 유효하지 않아 제외한 행:", int((~valid).sum()), "건")
    data = data.loc[valid].copy()
    if data.empty:
        raise ValueError("정제 후 분석할 승객 데이터가 없습니다.")

    data.loc[~data["age"].between(0, 100), "age"] = float("nan")
    data.loc[data["fare"] < 0, "fare"] = float("nan")
    data["embarked"] = data["embarked"].where(
        data["embarked"].isin(["C", "Q", "S"]), "Unknown"
    )
    data["age_group"] = pd.cut(
        data["age"],
        bins=[0, 13, 20, 40, 60, 101],
        labels=["0-12", "13-19", "20-39", "40-59", "60-100"],
        right=False,
    )
    print("정제 후 데이터:", len(data), "건")
    print("나이 미상:", data["age"].isna().sum(), "건")
    return data


def survival_summary(data, groups):
    summary = data.groupby(groups, observed=True, dropna=False)["survived"].agg(
        passengers="size", survivors="sum", survival_rate="mean"
    )
    summary["survival_rate"] = (summary["survival_rate"] * 100).round(2)
    return summary


def main():
    data = clean_data(pd.read_csv(DATA_URL))
    print("\n전체 생존율: {:.2f}%".format(data["survived"].mean() * 100))

    for title, groups in [
        ("성별", "sex"),
        ("객실 등급별", "pclass"),
        ("성별과 객실 등급별", ["sex", "pclass"]),
        ("연령대별 (나이 미상 포함)", "age_group"),
        ("탑승 항구별 (C=셰르부르, Q=퀸스타운, S=사우샘프턴)", "embarked"),
    ]:
        print(f"\n{title} 승객 수, 생존자 수, 생존율(%):")
        print(survival_summary(data, groups).to_string())

    print("\n생존 여부별 나이 및 운임 중앙값 (결측치 제외):")
    print(data.groupby("survived")[["age", "fare"]].median().to_string())

    rates = data.groupby("sex")["survived"].mean().reindex(["male", "female"]) * 100
    print("\n성별 생존율(%):")
    print(rates.round(2).to_string())

    ax = rates.plot.bar(color=["steelblue", "coral"], rot=0)
    ax.set_title("Titanic survival rate by sex")
    ax.set_xlabel("Sex")
    ax.set_ylabel("Survival rate (%)")
    ax.set_ylim(0, 100)
    for bar, rate in zip(ax.patches, rates):
        if pd.notna(rate):
            ax.annotate(
                f"{rate:.1f}%",
                (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                ha="center",
                va="bottom",
            )
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
