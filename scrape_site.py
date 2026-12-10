#!/usr/bin/env python3
"""Collect publicly accessible page content and media references from a site."""
from __future__ import annotations
import argparse, json, re, time, xml.etree.ElementTree as ET
from collections import deque
from pathlib import Path
from urllib.parse import urljoin, urlparse, urldefrag
import requests
from bs4 import BeautifulSoup

BASE = 'https://rccghigherground.org/'
UA = 'Mozilla/5.0 (compatible; PublicSiteContentResearch/1.0; +https://example.org/bot)'
SKIP_EXT = re.compile(r'\.(?:zip|mp4|mp3|mov|avi|webm|woff2?|ttf|eot|css|js|ico)(?:$|\?)', re.I)

def clean_url(url):
    url, _ = urldefrag(url)
    p = urlparse(url)
    return p._replace(query='', fragment='').geturl().rstrip('/') or BASE

def same_site(url, host):
    return urlparse(url).netloc.lower().removeprefix('www.') == host.lower().removeprefix('www.')

def text_of(node):
    return re.sub(r'\s+', ' ', node.get_text(' ', strip=True)) if node else ''

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='rccg_site_data')
    ap.add_argument('--max-pages', type=int, default=500)
    ap.add_argument('--delay', type=float, default=0.5)
    args = ap.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    session = requests.Session(); session.headers.update({'User-Agent': UA})
    host = urlparse(BASE).netloc
    pages, errors, media = [], [], set()
    queue = deque([BASE]); queued = {clean_url(BASE)}

    # Public sitemap discovery, including sitemap index files.
    sitemap_q = deque([urljoin(BASE, 'sitemap.xml')]); seen_maps = set()
    while sitemap_q:
        sm = sitemap_q.popleft()
        if sm in seen_maps: continue
        seen_maps.add(sm)
        try:
            r = session.get(sm, timeout=20); r.raise_for_status()
            root = ET.fromstring(r.content)
            for loc in root.iter():
                if loc.tag.rsplit('}', 1)[-1] != 'loc' or not loc.text: continue
                loc = loc.text.strip()
                if loc.lower().endswith('.xml') and 'sitemap' in loc.lower(): sitemap_q.append(loc)
                elif same_site(loc, host):
                    u = clean_url(loc)
                    if u not in queued: queue.append(u); queued.add(u)
        except Exception as e:
            errors.append({'url': sm, 'error': str(e)})

    while queue and len(pages) < args.max_pages:
        url = queue.popleft()
        try:
            r = session.get(url, timeout=25); r.raise_for_status()
            ctype = r.headers.get('content-type', '').lower()
            if 'html' not in ctype: continue
            soup = BeautifulSoup(r.text, 'html.parser')
            for tag in soup(['script', 'style', 'noscript', 'template', 'svg']): tag.decompose()
            title = text_of(soup.title)
            meta = {m.get('name') or m.get('property'): m.get('content') for m in soup.select('meta[name],meta[property]') if m.get('content')}
            canonical = soup.select_one('link[rel="canonical"]')
            headings = [{'level': h.name, 'text': text_of(h)} for h in soup.select('h1,h2,h3,h4,h5,h6') if text_of(h)]
            main_node = soup.select_one('main,article,[role="main"]') or soup.body or soup
            paragraphs = [text_of(x) for x in main_node.select('p,li,blockquote,figcaption') if text_of(x)]
            body_text = text_of(main_node)
            links = []
            for a in soup.select('a[href]'):
                href = urljoin(r.url, a['href']); label = text_of(a)
                links.append({'text': label, 'url': href, 'internal': same_site(href, host)})
                p = urlparse(href)
                if same_site(href, host) and not SKIP_EXT.search(p.path) and p.scheme in ('http','https'):
                    u = clean_url(href)
                    if u not in queued: queue.append(u); queued.add(u)
                elif p.scheme in ('http','https') and re.search(r'\.(?:pdf|docx?|xlsx?|pptx?|mp3|mp4|jpg|jpeg|png|webp)(?:$|\?)', href, re.I): media.add(href)
            images = []
            for im in soup.select('img'):
                src = im.get('src') or im.get('data-src') or im.get('data-lazy-src')
                srcset = im.get('srcset') or im.get('data-srcset')
                item = {'url': urljoin(r.url, src) if src else '', 'alt': im.get('alt',''), 'title': im.get('title',''), 'srcset': srcset or ''}
                if item['url']: media.add(item['url'])
                images.append(item)
            for tag, attr in [('video','src'),('audio','src'),('iframe','src'),('source','src')]:
                for el in soup.select(f'{tag}[{attr}]'):
                    v = urljoin(r.url, el[attr]); media.add(v)
            pages.append({'url':r.url,'canonical':canonical.get('href') if canonical else None,'status':r.status_code,'title':title,'meta':meta,'headings':headings,'paragraphs':paragraphs,'text':body_text,'links':links,'images':images})
            time.sleep(args.delay)
        except Exception as e:
            errors.append({'url':url,'error':str(e)})

    (out/'pages.json').write_text(json.dumps(pages, ensure_ascii=False, indent=2), encoding='utf-8')
    (out/'media_urls.txt').write_text('\n'.join(sorted(media)), encoding='utf-8')
    (out/'errors.json').write_text(json.dumps(errors, ensure_ascii=False, indent=2), encoding='utf-8')
    with (out/'pages.md').open('w',encoding='utf-8') as f:
        f.write('# RCCG Higher Ground — website content inventory\n\n')
        f.write(f'Scraped {len(pages)} HTML pages. Media URLs: {len(media)}. Errors: {len(errors)}.\n')
        for page in pages:
            f.write(f"\n---\n\n## {page['title'] or page['url']}\n\nURL: {page['url']}\n\n")
            for h in page['headings']: f.write(f"{'#' * (int(h['level'][1])+1)} {h['text']}\n\n")
            for p in page['paragraphs']: f.write(p+'\n\n')
            if page['images']:
                f.write('### Images\n')
                for im in page['images']: f.write(f"- {im['alt'] or '(no alt text)'} — {im['url']}\n")
                f.write('\n')
            if page['links']:
                f.write('### Links\n')
                for a in page['links']: f.write(f"- [{a['text'] or a['url']}]({a['url']})\n")
                f.write('\n')
    print(f'Pages: {len(pages)} | Media references: {len(media)} | Errors: {len(errors)} | Output: {out.resolve()}')
    if errors: print('First error:', errors[0])

if __name__ == '__main__': main()
