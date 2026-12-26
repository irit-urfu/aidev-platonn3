import os
import re
import unittest
from datetime import timedelta
from html.parser import HTMLParser
from unittest.mock import patch
from urllib.parse import urlsplit

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "backend.web.settings")
django.setup()

from django.db import OperationalError, connection
from django.test import Client
from django.test.utils import (
    CaptureQueriesContext,
    setup_databases,
    teardown_databases,
)
from django.utils import timezone

from backend.web.models import Account, Idea


CATALOG_URL = "/ideas/"
EMPTY_MESSAGE = "Идей пока нет. Измените фильтры или загляните позже."
COUNT_PATTERN = re.compile(r"Найдено\s*:\s*([0-9]+)")


class CatalogHTML(HTMLParser):
    def __init__(self, response):
        super().__init__()
        self.text = ""
        self.get_form_ends = []
        self.article_starts = []
        self.articles = []
        self.links = []
        self._get_form = False
        self._article_start = None
        self._link = None
        self._ignored_tag = None
        self.feed(response.content.decode(response.charset))
        self.close()

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag in {"script", "style", "template"}:
            self._ignored_tag = tag
        if self._ignored_tag:
            return

        if tag == "form":
            self._get_form = attributes.get("method", "get").lower() == "get"
        elif tag == "article":
            self._article_start = len(self.text)
            self.article_starts.append(self._article_start)
        elif tag == "a" and "href" in attributes:
            self._link = (attributes["href"], len(self.text))

    def handle_endtag(self, tag):
        if self._ignored_tag:
            if tag == self._ignored_tag:
                self._ignored_tag = None
            return

        if tag == "form" and self._get_form:
            self.get_form_ends.append(len(self.text))
            self._get_form = False
        elif tag == "article" and self._article_start is not None:
            self.articles.append(self.text[self._article_start:])
            self._article_start = None
        elif tag == "a" and self._link is not None:
            href, start = self._link
            self.links.append((href, self.text[start:].strip()))
            self._link = None

    def handle_data(self, data):
        if not self._ignored_tag:
            self.text += data


class IdeaCountTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        databases = setup_databases(verbosity=0, interactive=False)
        cls.addClassCleanup(teardown_databases, databases, verbosity=0)

        author = Account.objects.create(
            email="author@example.test",
            is_active=False,
        )
        now = timezone.now()

        def create_idea(slug, title, age, status=Idea.Status.PUBLISHED, **overrides):
            fields = {
                "author": author,
                "author_name": "Анна",
                "title": title,
                "description": "Маршрут для путешествия",
                "slug": slug,
                "destination": "Казань",
                "season": "Лето",
                "duration_days": 3,
                "theme": "История",
                "itinerary": ["Прогулка по городу"],
                "budget_minor": 1500000,
                "currency": "RUB",
                "search_parameters": {},
                "updated_at": now - timedelta(days=age),
                "status": status,
            }
            fields.update(overrides)
            return Idea.objects.create(**fields)

        cls.first = create_idea("old-town", "Прогулка по Старому городу", 1)
        cls.second = create_idea(
            "city-walls", "Вдоль стен старого города", 2, duration_days=2
        )
        cls.other_title = create_idea(
            "river", "По берегу реки", 3, description="По следам старого города"
        )
        cls.other_destination = create_idea(
            "other-city", "Музеи старого города", 4, destination="Псков"
        )
        cls.other_season = create_idea(
            "winter", "Зима в старом городе", 5, season="Зима"
        )
        cls.longer = create_idea(
            "long-trip", "Улицы старого города", 6, duration_days=4
        )
        cls.other_theme = create_idea(
            "food", "Кухня старого города", 7, theme="Гастрономия"
        )
        cls.published = [
            cls.first,
            cls.second,
            cls.other_title,
            cls.other_destination,
            cls.other_season,
            cls.longer,
            cls.other_theme,
        ]
        cls.closed = [
            create_idea("draft", "Черновик старого города", 0, Idea.Status.DRAFT),
            create_idea(
                "withdrawn", "Снятый маршрут старого города", 0, Idea.Status.WITHDRAWN
            ),
            create_idea(
                "blocked", "Закрытый маршрут старого города", 0, Idea.Status.BLOCKED
            ),
        ]
        cls.filters = {
            "q": "СТАР",
            "destination": "Казань",
            "season": "Лето",
            "max_days": "3",
            "theme": "История",
        }

    def setUp(self):
        self.client = Client()

    def get_catalog(self, filters=None):
        with CaptureQueriesContext(connection) as queries:
            response = self.client.get(CATALOG_URL, filters or {})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(queries), 1, queries.captured_queries)
        return CatalogHTML(response)

    def assert_catalog(self, page, expected):
        self.assertEqual(len(page.articles), len(expected))
        counts = list(COUNT_PATTERN.finditer(page.text))
        self.assertEqual(len(counts), 1, page.text)
        count = counts[0]
        self.assertEqual(count.group(), f"Найдено: {len(page.articles)}")
        self.assertTrue(page.get_form_ends)
        self.assertLessEqual(page.get_form_ends[0], count.start())
        if page.article_starts:
            self.assertLessEqual(count.end(), page.article_starts[0])

        for article, idea in zip(page.articles, expected):
            self.assertIn(idea.title, article)
        for idea in self.closed:
            self.assertNotIn(idea.title, page.text)
            self.assertFalse(
                any(idea.slug in urlsplit(href).path.split("/") for href, _ in page.links)
            )

    def test_guest_sees_all_published_ideas_in_catalog_order(self):
        self.assert_catalog(self.get_catalog(), self.published)

    def test_all_filters_intersect_and_search_matches_title_ignoring_case(self):
        page = self.get_catalog(self.filters)
        self.assert_catalog(page, [self.first, self.second])

    def test_each_filter_excludes_its_own_nonmatching_idea(self):
        excluded_by_filter = {
            "q": self.other_title,
            "destination": self.other_destination,
            "season": self.other_season,
            "max_days": self.longer,
            "theme": self.other_theme,
        }
        for name, excluded in excluded_by_filter.items():
            with self.subTest(omitted_filter=name):
                filters = self.filters.copy()
                del filters[name]
                self.assert_catalog(
                    self.get_catalog(filters), [self.first, self.second, excluded]
                )

    def test_empty_result_shows_zero_before_existing_message(self):
        page = self.get_catalog({"q": "Несуществующий маршрут"})
        self.assert_catalog(page, [])
        self.assertEqual(page.text.count(EMPTY_MESSAGE), 1)
        self.assertLessEqual(
            COUNT_PATTERN.search(page.text).end(), page.text.index(EMPTY_MESSAGE)
        )

    def test_search_matching_only_closed_ideas_shows_zero(self):
        for idea in self.closed:
            with self.subTest(status=idea.status):
                page = self.get_catalog({"q": idea.title})
                self.assert_catalog(page, [])
                self.assertIn(EMPTY_MESSAGE, page.text)

    def test_reset_link_restores_all_published_ideas(self):
        page = self.get_catalog(self.filters)
        self.assert_catalog(page, [self.first, self.second])
        reset_links = [
            href
            for href, label in page.links
            if href == CATALOG_URL and "сброс" in label.casefold()
        ]
        self.assertTrue(reset_links, page.links)
        self.assert_catalog(self.get_catalog(), self.published)

    def test_invalid_max_days_returns_400_without_count(self):
        response = self.client.get(CATALOG_URL, {"max_days": "0"})
        self.assertEqual(response.status_code, 400)
        self.assertNotIn("Найдено", CatalogHTML(response).text)

    def test_read_error_returns_503_without_count(self):
        with patch.object(
            Idea.objects, "get_queryset", side_effect=OperationalError("test")
        ):
            response = self.client.get(CATALOG_URL)
        self.assertEqual(response.status_code, 503)
        self.assertNotIn("Найдено", CatalogHTML(response).text)

    def test_json_preserves_catalog_keys_and_filtered_idea_order(self):
        cases = [
            ({}, self.published),
            (self.filters, [self.first, self.second]),
            ({"q": "Несуществующий маршрут"}, []),
        ]
        for filters, expected in cases:
            with self.subTest(filters=filters):
                response = self.client.get(
                    CATALOG_URL, filters, headers={"Accept": "application/json"}
                )
                self.assertEqual(response.status_code, 200)
                payload = response.json()
                self.assertEqual(set(payload), {"state", "filters", "ideas"})
                self.assertEqual(
                    [idea["title"] for idea in payload["ideas"]],
                    [idea.title for idea in expected],
                )
                self.assertNotIn("Найдено", response.content.decode(response.charset))