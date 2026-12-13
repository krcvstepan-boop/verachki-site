"""Rebuild ready-to-serve pages with Python 3.10+ and its standard library."""
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import json
import re
from catalog import NAME, SITE, CHAT, NEWS, nav, docs, stories, photos, intro, rules, ranks
from icons import mark, icon, seal, favicon

root = Path(__file__).resolve().parents[1]
src = json.loads((root / '_build/texts.json').read_text(encoding='utf-8'))
pages = {}
art = 'assets/portal/'
arrow = icon('arrow')
brand = f'<a class="brand" href="index.html">{mark}<span>{NAME}<small>Императорская канцелярия</small></span></a>'
channels = [('Новости Империи', NEWS), ('Публичный чат', CHAT)]


def link(key, label, cls='more'):
    return f'<a class="{cls}" href="{key}.html">{label}{arrow}</a>'


def menu(active=None):
    return ''.join(f'<a href="{key}.html"' + (' aria-current="page"' if key == active else '') +
                   f'>{name}</a>' for key, name in nav.items())


def header(active):
    return f"""<a class="skip" href="#content">Перейти к содержимому</a>
<header><div class="wrap bar">
{brand}
<nav aria-label="Основные разделы" id="primary">{menu(active)}</nav>
<div class="tools"><a class="find" href="search.html" aria-label="Поиск по сайту">{icon('search')}<span>Поиск</span></a>
<button id="menu-open" aria-haspopup="dialog" hidden>{icon('menu')}Меню</button></div>
</div></header>
<dialog id="menu-dialog" aria-label="Меню"><div class="toolbar"><strong>Меню</strong><button data-close autofocus>{icon('close')}Закрыть</button></div>
<nav aria-label="Разделы сайта">{menu(active)}<a href="search.html">{icon('search')} Поиск по сайту</a></nav></dialog>"""


footer = f"""<footer><div class="wrap">
<div class="foot-grid"><div>{brand}<p>Независимое сообщество со своей историей и символикой.</p></div>
<nav aria-label="Разделы в подвале">{menu()}</nav>
<div class="foot-links">{''.join(f'<a href="{url}">{name} в Telegram{icon("out")}</a>' for name,url in channels)}</div></div>
<div class="baseline"><span>© {NAME}</span><a href="map.html">Карта сайта</a><a href="#top">Наверх {icon('arrow')}</a></div>
</div></footer>"""

viewer = f"""<dialog id="viewer" aria-label="Просмотр изображения">
<div class="toolbar"><button data-step="-1" aria-label="Уменьшить">{icon('minus')}</button>
<output aria-live="polite"></output><button data-step="1" aria-label="Увеличить">{icon('plus')}</button>
<button data-close autofocus>{icon('close')}Закрыть</button></div>
<div class="canvas" tabindex="0" role="region" aria-label="Изображение, прокрутка стрелками"></div></dialog>"""


def add(key, title, description, body, parent='', label='', related=()):
    if key != 'index':
        crumbs = '<a href="index.html">Главная</a>'
        if parent:
            crumbs += f'<a href="{parent}.html">{nav[parent]}</a>'
        crumbs += f'<span aria-current="page">{title}</span>'
        heading = f'<div class="eyebrow">{label}</div>' if label else ''
        extra = ''
        if related:
            extra = f"""<aside><h2>Читайте также</h2>{''.join(link(k,t) for k,t in related)}</aside>"""
        back = f'<a class="more back" href="{parent}.html">{icon("back")}В раздел «{nav[parent]}»</a>' if parent else ''
        body = f"""<div class="wrap inner"><nav class="crumbs" aria-label="Хлебные крошки">{crumbs}</nav>
<div class="layout"><article>{heading}<h1>{title}</h1><p class="lead">{description}</p>{body}{back}</article>{extra}</div></div>"""
    pages[key] = (title, description, body, parent)


def photo(key):
    alt, cap, width = photos[key]
    return f"""<figure class="photo">
<a href="assets/{key}.jpg" data-zoom aria-label="Увеличить фото. {alt}">
<img src="{art}{key}-800.webp" srcset="{art}{key}-400.webp 400w, {art}{key}-800.webp 800w" sizes="(max-width: 550px) 94vw, 520px" alt="{alt}" width="{width}" height="1280" loading="lazy">
<span>{icon('zoom')}</span></a><figcaption>{cap}</figcaption></figure>"""


def journal():
    return f'<img src="{art}journal-1250.webp" srcset="{art}journal-640.webp 640w, {art}journal-1250.webp 1250w" sizes="(max-width: 700px) 95vw, 650px" width="1250" height="703" alt="Гравюра с двумя ключами и пером на раскрытой тетради" loading="lazy">'


def story_row(key, primary=False):
    title, tag, desc, img = stories[key]
    if img == 'journal':
        picture = journal()
    elif img:
        picture = f'<img src="{art}{img}-400.webp" width="400" height="533" alt="{photos[img][0]}" loading="lazy">'
    else:
        picture = f'<div class="plate">{mark}</div>'
    return f"""<a class="story {'primary' if primary else ''}" {'id="st-1"' if primary else ''} href="{key}.html">{picture}
<div><span class="tag">{tag}</span><h3>{title}</h3><p>{desc}</p></div>{arrow}</a>"""


def doc_list(full=True):
    rows = []
    for key,d in docs.items():
        meta = ' · '.join(filter(None,[d['kind'],d.get('date'),d.get('code'),'JPG']))
        detail = f'<p>{d["desc"]}</p>' if full else ''
        head = 'h2' if full else 'h3'
        w,h = d['size']
        pic = f'<img src="{art}doc-{key}-176.webp" width="{w}" height="{h}" alt="" loading="lazy">' if full else icon('paper')
        rows.append(f"""<div class="record" data-kind="{d['kind']}">{pic}<div><span class="meta">{meta}</span>
<{head}>{d['title']}</{head}>{detail}</div><a class="more" href="{key}.html" aria-label="Открыть документ «{d['title']}»">Открыть документ{arrow}</a></div>""")
    return '<div class="records">' + ''.join(rows) + '</div>'


def telegram():
    return '<div class="channels">' + ''.join(f'<a href="{url}">{icon("plane")}<span>{label}<small>@{url.split("/")[-1]}</small></span>{icon("out")}</a>' for label, url in channels) + '</div>'


shortcuts = [('book','history','История Империи'),('archive','documents','Документы и правила'),
             ('crown','symbols','Символика'),('mail','contacts','Каналы связи')]
quick = ''.join(f'<a href="{key}.html">{icon(pic)}<span>{name}</span>{arrow}</a>' for pic,key,name in shortcuts)
add('index', NAME, 'История, документы и жизнь сообщества. Манифест, хроника, архив и каналы связи Верочкиной Империи.', f"""
<section class="hero" id="priyomnaya">
<img class="landscape" fetchpriority="high" src="{art}river-1680.webp" srcset="{art}river-800.webp 800w, {art}river-1680.webp 1680w" sizes="(max-width: 700px) 115vw, 72vw" width="1680" height="840" alt="">
<div class="wrap"><div class="eyebrow">Императорская канцелярия</div>
<h1>Верочкина<br>Империя</h1>
<p>История, документы и жизнь сообщества</p>
<div class="actions">{link('about','Об Империи','btn')}<a class="btn outline" href="documents.html">{icon('archive')}Архив документов</a></div></div>
</section>
<nav class="quick" aria-label="Быстрые переходы"><div class="wrap">{quick}</div></nav>
<section class="wrap section" id="hronika">
<div class="line"><h2>Из хроники</h2>{link('chronicle','Вся хроника')}</div>
<div class="featured">{story_row('history',True)}<div>{story_row('places')}{story_row('incidents')}</div></div>
</section>
<section class="about-band" id="manifest-h"><div class="wrap">
<div><div class="eyebrow">Об Империи</div><h2>Империя Тишины</h2></div>
<div><p>{intro} В манифесте её участники рассказывают, почему для них так важны тишина и живое общение.</p>{link('about','Читать манифест')}</div></div></section>
<section class="wrap section" id="st-4"><div class="line"><h2>Документы</h2>{link('documents','Весь архив')}</div>{doc_list(False)}</section>
<section class="explore"><div class="wrap">
<div id="st-2">{icon('pin')}<h2>История и места</h2><p>Где прозвучали первые клятвы и как заброшенный прицеп стал Святилищем Б.</p>{link('places','Сакральная география')}</div>
<div id="st-5">{icon('people')}<h2>Устройство сообщества</h2><p>От Наблюдателя до Элиты. Кто участвует в тихих совещаниях и кому доверяют ключи.</p>{link('structure','Иерархия Империи')}<a id="st-3" class="more" href="entropy.html">Энтропия{arrow}</a></div>
</div></section>
<section class="wrap section contact-band" id="colophon"><h2>Империя в Telegram</h2>{telegram()}</section>
""")

def paragraphs(items):
    return ''.join(f'<p>{p}</p>' for p in items)


def items(names, texts):
    return ''.join(f'<h2>{name}</h2><p>{text}</p>' for name,text in zip(names,texts))


add('about', nav['about'], intro, f"""
<div class="reading"><p>Участники называют своё сообщество Империей Тишины. В школьных коридорах началась его история, а в Цоколе НБВ, как гласит хроника, прозвучали первые клятвы.</p>
<p>На портале канцелярии собраны рассказы от первого лица, фотографии и документы. Названия должностей, указы и кодекс относятся к внутренней жизни сообщества.</p>
<section class="manifest" id="manifest"><div class="eyebrow">Манифест · Титульная грамота</div>
<h2>Мы строимъ Храмъ посреди цифрового шума</h2>{paragraphs(src['manifest'])}</section>
<blockquote>{src['motto']}</blockquote></div>""", related=[('history','Хроники разлома'),('places','Сакральная география'),('structure','Устройство сообщества'),('contacts','Каналы связи')])

add('chronicle', nav['chronicle'], 'История Империи в рассказах участников, заметках и фотографиях.',
    '<section class="listing"><h2 class="sr">Материалы хроники</h2>' + ''.join(story_row(k) for k in stories) + '</section>')
story_copy = {
    'history': f"""<figure>{journal()}<figcaption>Ключи и тетрадь. Иллюстрация к «Хроникам разлома».</figcaption></figure>
<h2>Тень Архитектора и Великий Холод</h2>{paragraphs(src['history'])}""",
    'places': f"""<h2>Места силы и забытые руины</h2><h3>Цоколь НБВ</h3><p>{src['places'][0]}</p>
    <h3>Святилище Б</h3><p>{src['places'][1]}</p>{photo('svyatilishe')}""",
    'incidents': f"""<h2>Свидетельства по делу</h2><p>Не всё в летописи — победы. Иные листы — о хрупкости.</p>
    {photo('skoraya')}{photo('golub')}""",
    'entropy': f"""<h2>Феномен «Галя»</h2>{paragraphs(src['entropy'])}
    <h3>Тип А: Шумная</h3><p>{src['types'][0]}</p><h3>Тип Б: Латентная</h3><p>{src['types'][1]}</p>"""
}
for key, (title,tag,desc,_) in stories.items():
    label = tag + (' · 2023 год' if key == 'history' else '')
    add(key,title,desc, f'<div class="reading"><p class="byline">Авторская хроника сообщества</p>{story_copy[key]}</div>',
        'chronicle',label,[(k,v[0]) for k,v in stories.items() if k != key][:2] + [('about','Манифест')])

add('documents','Архив документов','Постановления, кодекс и правила Верочкиной Империи.', f"""
<div class="filters" role="group" aria-label="Тип документа" hidden>
<button aria-pressed="true" data-filter="">Все</button><button aria-pressed="false" data-filter="Постановление">Постановления</button>
<button aria-pressed="false" data-filter="Кодекс">Кодекс</button><button aria-pressed="false" data-filter="Уложение">Уложение</button></div>
<div class="sr" role="status" id="count"></div>
{doc_list()}
<div class="record" data-kind="Уложение">{icon('book')}<div><span class="meta">Уложение · HTML</span>
<h2>Уложение о наказаниях</h2><p>Четыре правила Круга, от защиты чести до запрета вымогательства.</p></div>
{link('rules','Открыть документ')}</div>""")

for key,d in docs.items():
    w,h = d['size']
    path = f'assets/doc-{key}.jpg'
    meta = [('Вид документа',d['kind']),('Дата',d.get('date','На скане не указана'))]
    if 'code' in d:
        meta.append(('Код документа',d['code']))
    meta.append(('Формат',f'JPG, {w} × {h} пикселей'))
    details = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k,v in meta)
    add(key,d['title'],d['desc'],f"""
<dl>{details}</dl>
<section class="scan"><div class="line"><h2>Скан документа</h2>
<a class="more" href="{path}">Оригинал JPG{icon('out')}</a></div>
<a class="page" data-zoom href="{path}" aria-label="Увеличить скан документа">
<span>{icon('zoom')}Увеличить</span>
<img src="{path}" alt="{d['alt']}" width="{w}" height="{h}"></a></section>""",'documents',d['kind'],
        [(k,v['title']) for k,v in docs.items() if k!=key]+[('rules','Уложение о наказаниях')])

add('rules', 'Уложение о наказаниях', 'Кодекс Империи. Четыре правила внутреннего Круга.',
    f'<div class="reading">{items(rules,src["rules"])}</div>', 'documents','Уложение', [('kodeks',docs['kodeks']['title']),('structure','Иерархия')])
add('structure','Устройство сообщества','В авторской «Лестнице власти» три ступени. У каждой своё название и свой круг доверия.',
    '<ol class="ranks">' + ''.join(f'<li><h2>{name} <small lang="en">{en}</small></h2><p>{p}</p></li>' for (name,en),p in zip(ranks,src['ranks'])) + '</ol>',
    label='Иерархия', related=[('rules','Уложение о наказаниях'),('entropy','Энтропия'),('symbols','Королевские регалии')])
add('symbols',nav['symbols'],'Монограмма «ВИ», печать Верочек и гимн сообщества.', f"""
<div class="emblem"><div>{mark}</div><div><h2>Монограмма «ВИ»</h2><p>Первые буквы названия «Верочкина Империя» образуют знак канцелярии. На сайте его обрамляют две ветви и венец.</p></div></div>
<div class="emblem"><div>{seal}</div><div><h2>Печать Верочек</h2><p>Так в хронике описаны королевские регалии Империи.</p><p>«{src['places'][3]}»</p><p class="meta">На иллюстрации — графическая версия печати портала.</p></div></div>
<div class="reading"><h2>Гимн Империи</h2><p>Гимном сообщества стала песня «Mama ŠČ!» группы Let 3.</p><blockquote>«{src['places'][2].split('). ')[1]}»</blockquote></div>""", related=[('about','Манифест'),('structure','Устройство сообщества')])
add('contacts','Контакты','Читайте новости Империи или заходите в открытый чат для гостей сообщества.',f"""
{telegram()}<div class="reading"><h2>Другие проекты</h2><p>VeHistory, InstaVER и V massage находятся в разработке.</p></div>""",
    related=[('about','Об Империи'),('chronicle','Из хроники')])
add('search','Поиск по сайту','Поиск по заголовкам, текстам страниц и описаниям документов. Текст внутри сканов не учитывается.',f"""
<form action="search.html" role="search" hidden>
<label for="query">Что найти</label><div class="searchbar"><input id="query" name="q" type="search" maxlength="160" placeholder="Например, Чехов" aria-describedby="message">
<button type="reset" aria-label="Очистить запрос" hidden>{icon('close')}</button><button class="btn" type="submit">{icon('search')}Найти</button></div>
</form>
<noscript><p>Для поиска нужен JavaScript. Все разделы перечислены на <a href="map.html">карте сайта</a>.</p></noscript>
<p id="message" role="status"></p><div id="results"></div>
<div class="hints"><h2>Перейти к разделу</h2>{link('documents','Архив документов')}{link('history','Хроники разлома')}{link('contacts','Каналы связи')}</div>""")
groups = []
for k,t in nav.items():
    children = ''.join(f'<li><a href="{j}.html">{p[0]}</a></li>' for j,p in pages.items() if p[3]==k)
    groups.append(f'<section><h2><a href="{k}.html">{t}</a></h2>' + (f'<ul>{children}</ul>' if children else '')+'</section>')
add('map','Карта сайта','Все разделы, публикации и документы Империи.', '<div class="map">'+''.join(groups)+'</div>'+link('search','Поиск по сайту'))
add('404','Страница не найдена','Возможно, адрес изменился. Найдите материал по названию или выберите раздел на карте сайта.',
    f'<div class="actions">{link("index","На главную","btn")}{link("search","Поиск","btn outline")}{link("map","Карта сайта")}</div>',label='Ошибка 404')


class IndexText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.ignored = 0

    def handle_starttag(self, tag, attrs):
        if tag in ('svg','aside','nav','button','a'):
            self.ignored += 1

    def handle_endtag(self, tag):
        if tag in ('svg','aside','nav','button','a'):
            self.ignored -= 1

    def handle_data(self, data):
        if not self.ignored:
            self.parts.append(data)


def save(path, data):
    (root / path).write_text(data + '\n', encoding='utf-8', newline='\n')


index = []
urls = []
for key,(title, description, body, parent) in pages.items():
    url = SITE + (key + '.html' if key!='index' else '')
    if key not in ('404','search'):
        urls.append(url)
        if key not in ('map','index','chronicle','documents'):
            parser = IndexText()
            parser.feed(body.split('</h1>')[1].split('</article>')[0])
            content = ' '.join(' '.join(parser.parts).split())
            if key == 'contacts':
                content += ' Новости @VerachkiNews. Публичный чат @VerochkiPublic.'
            index.append(dict(title=title, section=nav.get(parent or key,'Главная'),
                              url=key+'.html', summary=description, text=content))
        elif key != 'map':
            index.append(dict(title=title,section=nav.get(key,'Главная'), url=key+'.html',text=description))
    meta_title = title + (' — Императорская канцелярия' if key == 'index' else ' — ' + NAME)
    noindex = '<meta name="robots" content="noindex">' if key in ['404','search'] else ''
    search_script = '<script defer src="assets/portal/index.js"></script>' if key == 'search' else ''
    zoom = viewer if 'data-zoom' in body else ''
    canonical = f'<link rel="canonical" href="{url}"><meta property="og:url" content="{url}">' if key!='404' else ''
    document = f"""<!doctype html>
<html lang="ru"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(meta_title)}</title>
<meta name="description" content="{escape(description)}">{noindex}
{canonical}
<meta property="og:title" content="{escape(meta_title)}">
<meta property="og:description" content="{escape(description)}">
<meta property="og:site_name" content="{NAME}"><meta property="og:type" content="{'article' if parent else 'website'}">
<meta property="og:locale" content="ru_RU"><meta property="og:image" content="{SITE}{art}share.jpg">
<meta property="og:image:alt" content="Река и сосны на высоком берегу. Иллюстрация к теме тишины.">
<meta name="theme-color" content="#102a43"><link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="preload" href="assets/fonts/pt-serif-cyrillic-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{art}portal.css">
{search_script}<script defer src="{art}portal.js"></script>
</head><body id="top" data-page="{key}">
{header(parent or key)}
<main id="content" tabindex="-1">{body}</main>
{footer}{zoom}
</body></html>"""
    if key == '404':
        # This page may be served for missing paths at any directory depth.
        document = re.sub(r'(href|src)="(?!https:|#|/)', r'\1="/', document)
    save(key+'.html', document)

save('favicon.svg',favicon)
save(art+'index.js', 'window.portalIndex = '+json.dumps(index, ensure_ascii=False, indent=2)+';')
save('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
     ''.join(f'  <url><loc>{u}</loc></url>\n' for u in urls) + '</urlset>')
save('robots.txt',f'User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml')
print(f'{len(pages)} HTML pages, {len(index)} searchable entries')
