import re
import sys
import time
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlencode, urlsplit, urlunsplit
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup
from openpyxl import Workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE


SEARCH_URL = "https://search.naver.com/search.naver"
QUERY = "반도체"
HEADERS = {"User-Agent": "Mozilla/5.0"}
ARTICLE_PATH = re.compile(r"^/(?:mnews/)?article/\d+/\d+/?$")
OUTPUT_FILE = Path(__file__).resolve().with_name("naver_result.xlsx")


def get_soup(url):
    request = Request(url, headers=HEADERS)
    with urlopen(request, timeout=15) as response:
        return BeautifulSoup(response.read(), "html.parser")


def find_article_urls(soup):
    urls = []
    seen = set()
    for link in soup.select(
        '.fds-news-item-list-desk a[data-heatmap-target=".nav"]'
        '[href*="n.news.naver.com/"]'
    ):
        parts = urlsplit(link["href"])
        if parts.scheme != "https" or parts.netloc != "n.news.naver.com":
            continue
        if not ARTICLE_PATH.fullmatch(parts.path):
            continue
        url = urlunsplit((parts.scheme, parts.netloc, parts.path, "", ""))
        if url not in seen:
            seen.add(url)
            urls.append(url)
    return urls


def main():
    params = {"where": "nexearch", "query": QUERY}
    try:
        search_page = get_soup(f"{SEARCH_URL}?{urlencode(params)}")
    except (URLError, TimeoutError) as error:
        print(f"검색 페이지 요청 실패: {error}", file=sys.stderr)
        return 1

    urls = find_article_urls(search_page)
    if not urls:
        print("뉴스 목록에서 네이버 뉴스 기사 링크를 찾지 못했습니다. 검색 결과의 태그 구조가 변경되었을 수 있습니다.", file=sys.stderr)
        return 1

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "뉴스"
    sheet.append(["제목", "주소", "본문"])
    success_count = 0
    for index, url in enumerate(urls):
        if index:
            time.sleep(1)
        try:
            article = get_soup(url)
        except (URLError, TimeoutError) as error:
            print(f"기사 요청 실패: {url} ({error})", file=sys.stderr)
            continue

        title = article.select_one("#title_area")
        body = article.select_one("#dic_area")
        if title is None or body is None:
            print(f"기사 제목 또는 본문을 찾지 못했습니다: {url}", file=sys.stderr)
            continue

        for tag in body.select("script, style"):
            tag.decompose()

        title_text = title.get_text(" ", strip=True)
        body_text = body.get_text(" ", strip=True)
        values = (title_text, url, body_text)
        if any(len(value) > 32767 or ILLEGAL_CHARACTERS_RE.search(value) for value in values):
            print(f"엑셀에 저장할 수 없는 문자 또는 너무 긴 내용이 있어 기사를 건너뜁니다: {url}", file=sys.stderr)
            continue

        sheet.append(values)
        for cell in sheet[sheet.max_row]:
            cell.data_type = "s"

        print(f"\n제목: {title_text}")
        print(f"주소: {url}")
        print(f"본문:\n{body_text}")
        print("-" * 80)
        success_count += 1

    if not success_count:
        print("저장할 기사가 없습니다.", file=sys.stderr)
        return 1

    try:
        workbook.save(OUTPUT_FILE)
    except OSError as error:
        print(f"엑셀 파일 저장 실패: {error}", file=sys.stderr)
        return 1
    finally:
        workbook.close()
    print(f"\n{success_count}건을 저장했습니다: {OUTPUT_FILE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
