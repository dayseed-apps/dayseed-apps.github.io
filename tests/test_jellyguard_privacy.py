"""Run with: python3 -m unittest discover -s tests -v."""
from html.parser import HTMLParser
from pathlib import Path
import unittest

POLICY = Path(__file__).resolve().parents[1] / 'jellyguard' / 'privacy-policy'
LANGS = {'ko': '', 'en': 'en', 'ja': 'ja', 'zh-Hans': 'zh-Hans', 'zh-Hant': 'zh-Hant',
         'es': 'es', 'pt-BR': 'pt-BR'}


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lang, self.canonical, self.alternates, self.links = None, None, set(), []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'html':
            self.lang = a.get('lang')
        if tag == 'link' and a.get('rel') == 'canonical':
            self.canonical = a.get('href')
        if tag == 'link' and a.get('rel') == 'alternate':
            self.alternates.add(a.get('hreflang'))
        if tag == 'a':
            self.links.append(a.get('href'))


class JellyGuardPrivacyTest(unittest.TestCase):
    def pages(self):
        for code, d in LANGS.items():
            path = POLICY / d / 'index.html' if d else POLICY / 'index.html'
            text = path.read_text(encoding='utf-8')
            page = Page()
            page.feed(text)
            yield code, d, path, text, page

    def test_every_language_page_exists_with_lang_canonical_and_alternates(self):
        for code, d, path, text, page in self.pages():
            with self.subTest(code):
                self.assertEqual(page.lang, code)
                self.assertEqual(page.canonical,
                                 'https://dayseed.net/jellyguard/privacy-policy/' + (d + '/' if d else ''))
                self.assertEqual(page.alternates, set(LANGS) | {'x-default'})

    def test_discloses_admob_and_firebase_with_effective_date(self):
        for code, d, path, text, page in self.pages():
            with self.subTest(code):
                for word in ('AdMob', 'Firebase', 'Google LLC', 'IDFA', '2026-12-19',
                             'dayseed.help@gmail.com'):
                    self.assertIn(word, text)
                self.assertNotIn('<script', text)

    def test_no_longer_claims_no_ads_or_analytics(self):
        ko = (POLICY / 'index.html').read_text(encoding='utf-8')
        self.assertNotIn('광고, 이용 분석, 사용자 추적 서비스를 사용하지 않습니다', ko)
        self.assertNotIn('외부로 전송하지 않습니다', ko)

    def test_describes_ios_tracking_request_not_absence(self):
        tracking = {'ko': '&gt; 추적', 'en': '&gt; Tracking', 'ja': '&gt;「トラッキング',
                    'zh-Hans': '&gt;“跟踪', 'zh-Hant': '&gt;「追蹤', 'es': '&gt; Rastreo',
                    'pt-BR': '&gt; Rastreamento'}
        for code, d, path, text, page in self.pages():
            with self.subTest(code):
                self.assertIn(tracking[code], text)
        ko = (POLICY / 'index.html').read_text(encoding='utf-8')
        self.assertNotIn('앱 추적 권한을 요청하지 않으므로', ko)
        self.assertIn('허용하지 않아도 광고를 똑같이 볼 수 있고 하트 보상도 같습니다', ko)
        self.assertIn('광고 ID 제한 상태와 그 변경', ko)
        self.assertIn('광고 ID 값은 보내지 않습니다', ko)
        self.assertIn('Google 동의 모드', ko)
        self.assertIn('광고용 저장·광고 개인화 항목은 항상 꺼 둡니다', ko)
        self.assertNotIn('2026-12-18', ko)

    def test_local_links_resolve(self):
        for code, d, path, text, page in self.pages():
            for href in page.links:
                if href.startswith(('http', 'mailto:', '/')):
                    continue
                with self.subTest(code=code, href=href):
                    self.assertTrue((path.parent / href / 'index.html').resolve().is_file())


if __name__ == '__main__':
    unittest.main()
