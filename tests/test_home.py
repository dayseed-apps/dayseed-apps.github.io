"""Home page: the four released apps, their stores and every local destination."""
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAY = 'https://play.google.com/store/apps/details?id=com.dayseed.'
STORES = {
    'ddoddo': {'https://apps.apple.com/kr/app/id6792637949', PLAY + 'ddoddo'},
    'martlog': {'https://apps.apple.com/kr/app/id6778012377', PLAY + 'martlog'},
    'widgetcal': {'https://apps.apple.com/kr/app/id1078875308', PLAY + 'widgetcalendar'},
    'jellyguard': {'https://apps.apple.com/kr/app/id6847208105', PLAY + 'jellyguard'},
}


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.elements, self.cards, self.card = [], {}, None
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.elements.append((tag, attrs))
        if tag == 'article':
            self.card = self.cards.setdefault(attrs['id'], set())
        elif tag == 'a' and self.card is not None and '//' in attrs['href']:
            self.card.add(attrs['href'])

    def handle_endtag(self, tag):
        if tag == 'article':
            self.card = None


class HomeTest(unittest.TestCase):
    def setUp(self):
        self.html = (ROOT / 'index.html').read_text(encoding='utf-8')
        self.page = Page(self.html)

    def test_each_app_links_to_its_own_stores(self):
        self.assertEqual(self.page.cards, STORES)

    def test_local_links_and_assets_exist(self):
        ids = {a['id'] for _, a in self.page.elements if 'id' in a}
        for _, attrs in self.page.elements:
            for key in ('href', 'data-href-en', 'src'):
                url = attrs.get(key, '')
                if url.startswith('#'):
                    self.assertIn(url[1:], ids)
                elif url.startswith('/'):
                    target = ROOT / url.split('?')[0].lstrip('/')
                    self.assertTrue(target.is_file() or (target / 'index.html').is_file(), url)

    def test_both_languages_and_public_metadata(self):
        self.assertEqual(len(re.findall(r'<span data-ko>', self.html)),
                         len(re.findall(r'<span data-en ', self.html)))
        self.assertIn('<link rel="canonical" href="https://dayseed.net/">', self.html)
        self.assertNotIn('noindex', self.html)
        for tag, attrs in self.page.elements:
            if tag == 'img':
                self.assertIn('alt', attrs)
            if tag == 'script':
                self.assertTrue(attrs['src'].startswith('/assets/home/'))


class WidgetCalendarStoresTest(unittest.TestCase):
    def test_android_is_linked_not_announced(self):
        html = (ROOT / 'widget-calendar' / 'index.html').read_text(encoding='utf-8')
        self.assertIn(PLAY + 'widgetcalendar', html)
        for old in ('출시 예정', '곧 만나요', 'oming soon'):
            self.assertNotIn(old, html)

    def test_korean_opens_the_korean_app_store(self):
        for page, count in (('index.html', 1), ('widget-calendar/index.html', 2)):
            html = (ROOT / page).read_text(encoding='utf-8')
            self.assertEqual(html.count('href="https://apps.apple.com/kr/app/id1078875308" '
                                        'data-href-en="https://apps.apple.com/app/id1078875308"'), count)
            self.assertEqual(html.count('id1078875308'), count * 2)


if __name__ == '__main__':
    unittest.main()
