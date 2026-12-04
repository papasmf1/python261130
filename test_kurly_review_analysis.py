import unittest
from unittest.mock import patch

import pandas as pd

from kurly_review_analysis import analyze_reviews, classify_review, collect_reviews


class FakeResponse:
    def __init__(self, data=None, content=b""):
        self.data = data
        self.content = content

    def raise_for_status(self):
        pass

    def json(self):
        return self.data


class FakeSession:
    def __init__(self, pages):
        self.pages = iter(pages)
        self.calls = []

    def get(self, url, **kwargs):
        self.calls.append(kwargs)
        if len(self.calls) == 1:
            return FakeResponse(content=b'<meta property="og:title" content="Product">')
        return FakeResponse(next(self.pages))


def page(reviews, after):
    return {"success": True, "data": {"reviews": reviews, "nextCursor": {"after": after} if after else None}}


class ReviewTests(unittest.TestCase):
    def test_sentiment_and_stats_include_ambiguous_categories(self):
        texts = ["맛있어요", "별로예요", "맛있지만 아쉬워요", "구매했어요"]
        analyzed, stats = analyze_reviews(pd.DataFrame({"후기": texts}))
        self.assertEqual(analyzed["분류"].tolist(), ["긍정", "부정", "혼합", "판단불가"])
        self.assertEqual(stats["건수"].tolist(), [1, 1, 1, 1])
        self.assertEqual(stats["비율(%)"].tolist(), [25.0] * 4)
        self.assertEqual(classify_review("안 좋아요"), "부정")

    @patch("kurly_review_analysis.time.sleep")
    def test_cursor_pagination_deduplicates_and_extracts_html(self, _sleep):
        session = FakeSession([
            page([{"no": 1, "contents": "<b>맛있어요</b>", "registeredAt": "2026-01-01"}], "cursor"),
            page([{"no": 1, "contents": "duplicate"}, {"no": 2, "contents": "별로"}], None),
        ])
        title, reviews = collect_reviews(session, limit=3)
        self.assertEqual(title, "Product")
        self.assertEqual(reviews["후기"].tolist(), ["맛있어요", "별로"])
        self.assertEqual(session.calls[2]["params"]["after"], "cursor")

    @patch("kurly_review_analysis.time.sleep")
    def test_repeated_cursor_is_an_error(self, _sleep):
        session = FakeSession([
            page([{"no": 1, "contents": "좋아요"}], "same"),
            page([{"no": 1, "contents": "좋아요"}], "same"),
        ])
        with self.assertRaisesRegex(ValueError, "커서가 반복"):
            collect_reviews(session, limit=3)

    def test_api_failure_is_not_reported_as_empty_results(self):
        session = FakeSession([{"success": False, "data": {}}])
        with self.assertRaisesRegex(ValueError, "성공 응답"):
            collect_reviews(session)


if __name__ == "__main__":
    unittest.main()
