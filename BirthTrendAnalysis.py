"""KOSIS 출생 지표를 정제하고 분석합니다.

실행: python BirthTrendAnalysis.py
필요 패키지: pandas, openpyxl, matplotlib
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.font_manager as font_manager
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "출생아수__합계출산율__자연증가_등.xlsx"
METRICS = [
    "출생아수(명)",
    "자연증가건수(명)",
    "조출생률(천명당)",
    "자연증가율(천명당)",
    "합계출산율(명)",
    "출생성비(명)",
]


def clean_data(source):
    raw = pd.read_excel(source, sheet_name="데이터", dtype=object)
    raw.columns = [str(column).strip() for column in raw.columns]
    if raw.columns[0] != "기본항목별" or raw.columns.duplicated().any():
        raise ValueError("항목 열 또는 연도 열 이름이 올바르지 않습니다.")
    if not all(column.isdigit() for column in raw.columns[1:]):
        raise ValueError("연도가 아닌 열이 있습니다.")

    raw["기본항목별"] = raw["기본항목별"].astype("string").str.strip()
    if raw["기본항목별"].isna().any() or raw["기본항목별"].duplicated().any():
        raise ValueError("항목 이름이 비어 있거나 중복됩니다.")
    missing_metrics = set(METRICS) - set(raw["기본항목별"])
    if missing_metrics:
        raise ValueError(f"필수 지표가 없습니다: {sorted(missing_metrics)}")

    data = raw.set_index("기본항목별").loc[METRICS].transpose()
    data.index = pd.Index(data.index.astype(int), name="연도")
    data = data.sort_index()
    if data.index.has_duplicates:
        raise ValueError("중복된 연도가 있습니다.")
    expected_years = pd.Index(range(data.index.min(), data.index.max() + 1))
    if not data.index.equals(expected_years.rename("연도")):
        raise ValueError("중간에 빠진 연도가 있습니다.")

    invalid_counts = {}
    for column in METRICS:
        original = data[column].astype("string").str.strip().str.replace(",", "", regex=False)
        original = original.replace({"": pd.NA, "-": pd.NA, "..": pd.NA})
        numeric = pd.to_numeric(original, errors="coerce")
        invalid = original.notna() & numeric.isna()
        invalid_counts[column] = int(invalid.sum())
        data[column] = numeric

    nonnegative = ["출생아수(명)", "조출생률(천명당)", "합계출산율(명)", "출생성비(명)"]
    for column in nonnegative:
        invalid = data[column] < 0
        invalid_counts[column] += int(invalid.sum())
        data.loc[invalid, column] = float("nan")

    return data, invalid_counts


def make_report(data, invalid_counts):
    births = data["출생아수(명)"]
    fertility = data["합계출산율(명)"]
    natural = data["자연증가건수(명)"]
    valid_births = births.dropna()
    valid_fertility = fertility.dropna()
    if valid_births.empty or valid_fertility.empty:
        raise ValueError("출생아수 또는 합계출산율에 유효한 값이 없습니다.")

    changes = births.diff()
    change_rates = births.pct_change(fill_method=None) * 100
    decade = data.assign(시대=(data.index // 10) * 10).groupby("시대").agg(
        연도수=("출생아수(명)", "size"),
        출생아수_유효연도수=("출생아수(명)", "count"),
        출생아수_평균=("출생아수(명)", "mean"),
        합계출산율_유효연도수=("합계출산율(명)", "count"),
        합계출산율_평균=("합계출산율(명)", "mean"),
    )
    decade["출생아수_평균"] = decade["출생아수_평균"].round(0)
    decade["합계출산율_평균"] = decade["합계출산율_평균"].round(3)

    first, last = data.index[0], data.index[-1]
    report = [
        "대한민국 출생 지표 분석",
        "출처: 국가데이터처 인구동향조사, KOSIS 통계표 INH_1B8000F_01",
        "원본 다운로드: 2026-12-04 15:21; 대상 기간: {}~{}년".format(first, last),
        "",
        "[정제 결과]",
        f"연도별 {len(data)}행, 지표 {len(METRICS)}개. 중복 연도와 누락 연도 없음.",
        "숫자 변환 불가 및 지표별 음수 오류는 결측 처리; 자연증가 음수는 유지.",
        "결측값은 대체하지 않으며 통계 계산 시 제외. 전년 비교는 연속된 원본 연도만 사용.",
        "유효하지 않은 값의 수:\n" + pd.Series(invalid_counts).to_string(),
        "정제 후 결측값의 수:\n" + data.isna().sum().to_string(),
        "",
        "[전체 추세]",
        f"출생아수 최대: {valid_births.idxmax()}년 {valid_births.max():,.0f}명",
        f"출생아수 최소: {valid_births.idxmin()}년 {valid_births.min():,.0f}명",
        f"합계출산율 최대: {valid_fertility.idxmax()}년 {valid_fertility.max():.3f}명",
        f"합계출산율 최소: {valid_fertility.idxmin()}년 {valid_fertility.min():.3f}명",
    ]
    if pd.notna(births.loc[first]) and pd.notna(births.loc[last]) and births.loc[first] != 0:
        report.append(
            f"{first}년 대비 {last}년 출생아수 변화: "
            f"{births.loc[last] - births.loc[first]:+,.0f}명 "
            f"({(births.loc[last] / births.loc[first] - 1) * 100:+.2f}%)"
        )
    if changes.notna().any():
        year = changes.idxmin()
        report.append(f"전년 대비 최대 감소: {year}년 {changes.loc[year]:+,.0f}명")
    if change_rates.notna().any():
        year = change_rates.idxmin()
        report.append(f"전년 대비 최대 감소율: {year}년 {change_rates.loc[year]:+.2f}%")
    below_one = fertility[fertility < 1]
    if not below_one.empty:
        report.append(f"합계출산율 1명 미만 최초: {below_one.index[0]}년")
    negative = natural[natural < 0]
    if not negative.empty:
        report.append(f"자연증가건수 음수 최초: {negative.index[0]}년 {negative.iloc[0]:,.0f}명")
    pair = data[["출생아수(명)", "합계출산율(명)"]].dropna()
    report.extend([
        f"출생아수와 합계출산율의 연도별 피어슨 상관계수: {pair.corr().iloc[0, 1]:.3f} (유효 연도 {len(pair)}개)",
        "상관관계는 인과관계를 뜻하지 않으며 두 지표의 공통적인 장기 추세 영향을 받을 수 있음.",
        "",
        "[연대별 평균] 마지막 연대는 관측된 연도만 포함",
        decade.to_string(),
        "",
        "[최근 10년] 전년 대비 변화는 명, 변화율은 %",
    ])
    recent = data[["출생아수(명)", "합계출산율(명)", "자연증가건수(명)"]].copy()
    recent["전년대비(명)"] = changes
    recent["전년대비(%)"] = change_rates.round(2)
    report.append(recent.tail(10).to_string())
    return "\n".join(report) + "\n"


def save_chart(data, output):
    fonts = {font.name for font in font_manager.fontManager.ttflist}
    for name in ("Malgun Gothic", "AppleGothic", "NanumGothic"):
        if name in fonts:
            plt.rcParams["font.family"] = name
            break
    else:
        raise RuntimeError("한글 그래프를 표시할 글꼴이 없습니다.")
    plt.rcParams["axes.unicode_minus"] = False
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(data.index, data["출생아수(명)"], color="#1769aa", linewidth=2)
    ax.set_title("대한민국 연도별 출생아 수")
    ax.set_xlabel("연도")
    ax.set_ylabel("출생아 수 (명)")
    ax.ticklabel_format(style="plain", axis="y")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(output, dpi=180)
    plt.close(fig)


def main():
    data, invalid_counts = clean_data(SOURCE)
    report = make_report(data, invalid_counts)
    data.to_csv(ROOT / "birth_data_cleaned.csv", encoding="utf-8-sig")
    (ROOT / "birth_analysis.txt").write_text(report, encoding="utf-8-sig")
    save_chart(data, ROOT / "births_by_year.png")
    print(report)
    print("저장 완료: birth_data_cleaned.csv, birth_analysis.txt, births_by_year.png")


if __name__ == "__main__":
    main()
