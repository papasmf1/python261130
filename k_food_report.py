import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from xml.etree import ElementTree

from docx import Document


OUTPUT_DIR = Path(__file__).resolve().parent
DOCX_FILE = OUTPUT_DIR / "k-food.docx"
DOC_FILE = OUTPUT_DIR / "k-food.doc"
NEWS_URL = "https://news.google.com/rss/search?" + urlencode(
    {"q": "K-food OR K-푸드", "hl": "ko", "gl": "KR", "ceid": "KR:ko"}
)


def collect_news():
    request = Request(NEWS_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=15) as response:
        root = ElementTree.fromstring(response.read())

    articles = []
    for item in root.findall("./channel/item")[:10]:
        link = item.findtext("link")
        if link:
            articles.append(
                (item.findtext("source", default="출처 미상"),
                 item.findtext("pubDate", default="날짜 미상"), link)
            )
    if not articles:
        raise ValueError("검색 결과에서 뉴스 링크를 찾지 못했습니다.")
    return articles


def save_docx(articles):
    document = Document()
    document.add_heading("K-푸드 자료", 0)
    document.add_paragraph(f"수집 시각: {datetime.now().astimezone():%Y-%m-%d %H:%M %Z}")
    document.add_heading("K-푸드란?", level=1)
    document.add_paragraph(
        "K-푸드는 한국 음식과 한국식 식품을 뜻합니다. "
        "김치, 비빔밥, 불고기, 떡볶이, 라면 등이 대표적인 예입니다."
    )
    document.add_paragraph(
        "아래 목록은 최근 K-푸드 관련 검색 결과입니다. "
        "검색 결과만으로 실제 인기나 시장 규모를 판단할 수는 없습니다."
    )
    document.add_heading("관련 뉴스 출처", level=1)
    for index, (source, published, link) in enumerate(articles, 1):
        document.add_paragraph(f"{index}. {source} | {published}\n{link}")
    document.add_paragraph(f"검색 출처: {NEWS_URL}")
    document.save(DOCX_FILE)


def convert_to_doc():
    script = r"""
$ErrorActionPreference = 'Stop'
$word = $null
$document = $null
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $document = $word.Documents.Open($env:KFOOD_INPUT)
    $document.SaveAs2($env:KFOOD_OUTPUT, 0)
} finally {
    if ($null -ne $document) { $document.Close(0) }
    if ($null -ne $word) { $word.Quit() }
}
"""
    environment = os.environ.copy()
    environment["KFOOD_INPUT"] = str(DOCX_FILE)
    environment["KFOOD_OUTPUT"] = str(DOC_FILE)
    subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
        env=environment,
        check=True,
    )


def main():
    if DOCX_FILE.exists() or DOC_FILE.exists():
        raise FileExistsError("k-food.doc 또는 k-food.docx가 이미 있습니다. 이동하거나 이름을 바꿔 주세요.")
    articles = collect_news()
    save_docx(articles)
    convert_to_doc()
    print(f"{len(articles)}건의 출처를 저장했습니다: {DOC_FILE}")
    print(f"원본 파일: {DOCX_FILE}")


if __name__ == "__main__":
    try:
        main()
    except (URLError, TimeoutError, ElementTree.ParseError, OSError, ValueError,
            subprocess.CalledProcessError) as error:
        print(f"문서 생성 실패: {error}", file=sys.stderr)
        sys.exit(1)
