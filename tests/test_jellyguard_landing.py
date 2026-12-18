"""Run with: python3 -m unittest discover -s tests -v."""
from html.parser import HTMLParser
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / 'jellyguard' / 'index.html'


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.stores, self.images, self.current = [], [], [], None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'a':
            self.links.append(attrs.get('href'))
            if 'store-button' in (attrs.get('class') or '').split():
                self.current = {'href': attrs.get('href'), 'text': ''}
        if tag == 'img':
            self.images.append(attrs.get('src'))

    def handle_data(self, data):
        if self.current is not None:
            self.current['text'] += data

    def handle_endtag(self, tag):
        if tag == 'a' and self.current is not None:
            self.current['text'] = self.current['text'].strip()
            self.stores.append(self.current)
            self.current = None


class JellyGuardLandingTest(unittest.TestCase):
    def setUp(self):
        self.html = PAGE.read_text(encoding='utf-8')
        self.parser = Links()
        self.parser.feed(self.html)

    def test_store_buttons_link_to_jellyguard(self):
        self.assertCountEqual(self.parser.stores, [
            {'href': 'https://apps.apple.com/kr/app/id6847208105', 'text': 'App Store'},
            {'href': 'https://play.google.com/store/apps/details?id=com.dayseed.jellyguard',
             'text': 'Google Play'},
        ])

    def test_support_and_privacy_links_resolve_locally(self):
        for href in ('support/', 'privacy-policy/'):
            self.assertIn(href, self.parser.links)
            self.assertTrue((PAGE.parent / href / 'index.html').is_file(), href)

    def test_canonical_and_local_assets(self):
        self.assertIn('<link rel="canonical" href="https://dayseed.net/jellyguard/">', self.html)
        for src in self.parser.images:
            self.assertTrue((PAGE.parent / src).is_file(), src)
        self.assertNotIn('<script', self.html)


if __name__ == '__main__':
    unittest.main()
