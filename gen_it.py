#!/usr/bin/env python3
"""Builds the Italian pages (it/index.html, it/partners.html) from the English ones.

Every element with data-it="..." gets its Italian text as content; head tags point to the Italian URLs.
Run after every change to index.html or partners.html:  python3 gen_it.py
"""
import re
from bs4 import BeautifulSoup

B = 'https://www.yusup.co.uk'
PAGES = {
    'index.html': ('/it/', "YÜ SUP (YU SUP) – noleggio SUP self-service in spiaggia: trovi la postazione, prenoti e paghi dall'app, sblocchi la tavola e parti. Per lidi e stabilimenti balneari in Italia."),
    'partners.html': ('/it/partners.html', "Partnership YÜ SUP (YU SUP) per lidi, stabilimenti balneari e noleggi SUP: postazioni SUP self-service e app di prenotazione, senza costi fissi, solo una commissione sulle vendite."),
}

for src, (url, desc) in PAGES.items():
    soup = BeautifulSoup(open(src, encoding='utf-8').read(), 'html.parser')
    soup.html['lang'] = 'it'
    for el in soup.select('[data-it]'):
        it = el['data-it']
        el['data-en'] = el.decode_contents()
        el.clear()
        el.append(BeautifulSoup(it, 'html.parser'))
    soup.find('meta', attrs={'name': 'description'})['content'] = desc
    soup.find('link', rel='canonical')['href'] = B + url
    lang = soup.find(id='lang')
    lang.clear(); lang.append(BeautifulSoup('IT <span>/ EN</span>', 'html.parser')); lang['aria-label'] = 'Switch to English'
    # paths: the Italian pages live in /it/
    for tag, attr in (('link', 'href'), ('script', 'src'), ('img', 'src'), ('source', 'src'), ('video', 'poster'), ('video', 'src')):
        for el in soup.find_all(tag):
            v = el.get(attr)
            if v and not re.match(r'^(https?:|mailto:|tel:|#|/|data:)', v):
                el[attr] = '../' + v[2:] if v.startswith('./') else '../' + v
    for el in soup.find_all(style=True):
        el['style'] = re.sub(r"url\((['\"]?)\./", r"url(\1../", el['style'])
    out = str(soup)
    import os; os.makedirs('it', exist_ok=True)
    open('it/' + src, 'w', encoding='utf-8').write(out)
    print('it/' + src, len(out))
