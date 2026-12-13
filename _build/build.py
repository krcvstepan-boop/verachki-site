"""Rebuild ready-to-serve pages with Python 3.10+ and its standard library."""
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import json
import re
from catalog import NAME, SITE, CHAT, NEWS, nav, docs, stories, photos, intro, rules, ranks
from icons import mark, icon, favicon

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
<div class="foot-grid"><div>{brand}<p>Официальный портал независимого сообщества «Верочкина Империя».</p></div>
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
add('index', NAME, 'Официальный портал Верочкиной Империи. История сообщества, положения Уложения, архив постановлений, герб и флаг.', f"""
<section class="hero" id="priyomnaya">
<img class="landscape" fetchpriority="high" src="{art}standard-1536.webp" srcset="{art}standard-780.webp 780w, {art}standard-1536.webp 1536w" sizes="(max-width: 700px) 100vw, 61vw" width="1536" height="1024" alt="Флаг Верочкиной Империи на флагштоке">
<div class="wrap"><div class="eyebrow">Императорская канцелярия</div>
<h1>Верочкина<br>Империя</h1>
<p>Официальный портал сообщества</p>
<div class="actions">{link('about','Об Империи','btn')}<a class="btn outline" href="documents.html">{icon('archive')}Архив документов</a></div></div>
</section>
<nav class="quick" aria-label="Быстрые переходы"><div class="wrap">{quick}</div></nav>
<section class="wrap section" id="hronika">
<div class="line"><h2>Хроника</h2>{link('chronicle','Вся хроника')}</div>
<div class="featured">{story_row('history',True)}<div>{story_row('places')}{story_row('incidents')}</div></div>
</section>
<section class="about-band" id="manifest-h"><div class="wrap">
<div class="state-identity"><a href="symbols.html" aria-label="Герб и флаг Верочкиной Империи"><img src="{art}arms.svg" loading="lazy" width="200" height="228" alt="Герб Верочкиной Империи"></a></div>
<div><h2>Об Империи</h2><p>{intro}</p><div class="state-links"><a class="more" href="about.html#manifest">Манифест Империи{arrow}</a>{link('symbols','Герб и флаг')}</div></div></div></section>
<section class="wrap section" id="st-4"><div class="line"><h2>Документы</h2>{link('documents','Весь архив')}</div>{doc_list(False)}</section>
<section class="explore"><div class="wrap">
<div id="st-2">{icon('pin')}<h2>История и места</h2><p>Воспоминания участников о первых встречах в Цоколе НБВ и об истории Святилища Б.</p>{link('places','Сакральная география')}</div>
<div id="st-5">{icon('people')}<h2>Устройство сообщества</h2><p>В Круге приняты три ступени участия. От положения участника зависит его роль в обсуждении общих дел.</p>{link('structure','Ступени участия')}<a id="st-3" class="more" href="entropy.html">Энтропия{arrow}</a></div>
</div></section>
<section class="wrap section contact-band" id="colophon"><h2>Империя в Telegram</h2>{telegram()}</section>
""")

def paragraphs(items):
    return ''.join(f'<p>{p}</p>' for p in items)


def items(names, texts):
    return ''.join(f'<h2>{name}</h2><p>{text}</p>' for name,text in zip(names,texts))


add('about', nav['about'], intro, f"""
<div class="reading"><h2>История и традиции Круга</h2>
<p>Кругом участники Империи называют своё объединение. Его история началась со школьных знакомств. Встречи проходили в нескольких местах, которые получили собственные названия. В Цоколе НБВ участники дали друг другу первые клятвы.</p>
<p>В манифесте Империи особое место занимает понятие тишины. В традиции Круга оно означает право человека выбирать собеседников, распоряжаться своим временем и сохранять личную переписку в тайне. В хронике встречается и второе название сообщества — «Империя Тишины».</p>
<h2>Императорская канцелярия</h2>
<p>На портале канцелярии опубликованы <a href="chronicle.html">летопись и фотографии</a>, <a href="documents.html">архивные документы</a> и описание <a href="symbols.html">символики Империи</a>. Постановления и названия должностей относятся к внутренней жизни объединения. Сведения об участии в Круге приведены в разделе <a href="structure.html">«Устройство»</a>.</p>
<section class="manifest" id="manifest"><div class="eyebrow">Титульная грамота</div>
<h2>Манифест Верочкиной Империи</h2>{paragraphs(src['manifest'])}</section>
<blockquote>{src['motto']}<cite>Из колофона Империи</cite></blockquote></div>""", related=[('history','Хроники разлома'),('places','Сакральная география'),('structure','Устройство сообщества'),('contacts','Каналы связи')])

add('chronicle', nav['chronicle'], 'В летописи собраны воспоминания о создании Круга, сведения о местах встреч и фотографии из архива Верочкиной Империи.',
    '<section class="listing"><h2 class="sr">Материалы хроники</h2>' + ''.join(story_row(k) for k in stories) + '</section>')
story_copy = {
    'history': f"""<figure>{journal()}<figcaption>Иллюстрация к «Хроникам разлома».</figcaption></figure>
<h2>Первые встречи</h2>{paragraphs(src['history'][:2])}
<h2>Великий Разлом</h2>{paragraphs(src['history'][2:])}
<p>Сохранению единства Круга посвящён отдельный раздел <a href="rules.html">Уложения о наказаниях</a>.</p>""",
    'places': f"""<h2>Цоколь НБВ</h2><p>{src['places'][0]}</p>
    <h2>Святилище Б</h2><p>{src['places'][1]}</p>{photo('svyatilishe')}""",
    'incidents': f"""<h2>Санитарный манёвр</h2><p>{src['incidents'][0]}</p>
    {photo('skoraya')}<h2>Малый гражданин</h2><p>{src['incidents'][1]}</p>{photo('golub')}""",
    'entropy': f"""{paragraphs(src['entropy'])}
    <h2>Нарушение порядка беседы</h2><p>{src['types'][0]}</p>
    <h2>Разногласия внутри Круга</h2><p>{src['types'][1]}</p>
    <p>Положения о защите достоинства участников и сохранении единства Круга изложены в <a href="rules.html">Уложении о наказаниях</a>.</p>"""
}
for key, (title,tag,desc,_) in stories.items():
    label = tag + (' · 2023 год' if key == 'history' else '')
    add(key,title,desc, f'<div class="reading">{story_copy[key]}</div>',
        'chronicle',label,[(k,v[0]) for k,v in stories.items() if k != key][:2] + [('about','Манифест')])

add('documents','Архив документов','В архиве представлены постановления и кодекс ЧВК Вер в виде сканов. Уложение о наказаниях опубликовано в текстовой редакции.', f"""
<div class="filters" role="group" aria-label="Тип документа" hidden>
<button aria-pressed="true" data-filter="">Все</button><button aria-pressed="false" data-filter="Постановление">Постановления</button>
<button aria-pressed="false" data-filter="Кодекс">Кодекс</button><button aria-pressed="false" data-filter="Уложение">Уложение</button></div>
<div class="sr" role="status" id="count"></div>
{doc_list()}
<div class="record" data-kind="Уложение">{icon('book')}<div><span class="meta">Уложение · HTML</span>
<h2>Уложение о наказаниях</h2><p>Положения о защите чести, недопустимости насилия, единстве Круга и запрете вымогательства.</p></div>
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
<div class="reading"><h2>Содержание документа</h2><p>{d['note']}</p></div>
<section class="scan"><div class="line"><h2>Скан документа</h2>
<a class="more" href="{path}">Оригинал JPG{icon('out')}</a></div>
<a class="page" data-zoom href="{path}" aria-label="Увеличить скан документа">
<span>{icon('zoom')}Увеличить</span>
<img src="{path}" alt="{d['alt']}" width="{w}" height="{h}"></a></section>""",'documents',d['kind'],
        [(k,v['title']) for k,v in docs.items() if k!=key]+[('rules','Уложение о наказаниях')])

add('rules', 'Уложение о наказаниях', 'Уложение определяет нормы поведения в Круге и меры, предусмотренные за их нарушение. Ниже приводится изложение четырёх основных положений.',
    f'<div class="reading">{items(rules,src["rules"])}</div>', 'documents','Уложение', [('kodeks',docs['kodeks']['title']),('structure','Иерархия')])
add('structure','Устройство сообщества','В Верочкиной Империи различают три ступени участия в делах Круга. В летописи этот порядок получил название «Лестница власти».',
    '<ol class="ranks">' + ''.join(f'<li><h2>{name} <small lang="en">{en}</small></h2><p>{p}</p></li>' for (name,en),p in zip(ranks,src['ranks'])) + '</ol>',
    label='Иерархия', related=[('rules','Уложение о наказаниях'),('entropy','Энтропия'),('symbols','Герб и флаг')])
def insignia(file, width, height, alt, label):
    return f"""<a class="insignia" data-zoom href="{art}{file}" aria-label="Увеличить {label}">
    <img src="{art}{file}" alt="{alt}" width="{width}" height="{height}"><span>{icon('zoom')}</span></a>"""


add('symbols',nav['symbols'],'Символы Верочкиной Империи — герб, флаг и гимн. Герб и флаг объединяют три цвета и белый рукописный знак «ve».', f"""
<section class="emblem" id="arms">
{insignia('arms.svg',200,228,'Щит в цветах флага с белым рукописным знаком «ve»','герб')}
<div><h2>Герб Империи</h2><p>Герб имеет форму щита с прямой верхней кромкой и заострённым основанием. Поле щита разделено на фиолетовую, розовую и светло-сиреневую полосы.</p>
<p>Белый знак «ve» расположен по центру фиолетовой полосы. Его увеличенная форма позволяет различить знак при малом размере герба.</p>
<a class="more" href="{art}arms.svg" download>Скачать герб в SVG{icon('arrow')}</a></div></section>
<section class="emblem" id="flag">
{insignia('flag.webp',1536,1165,'Фиолетовая, розовая и светло-сиреневая полосы с белым знаком вверху справа','флаг')}
<div><h2>Флаг Империи</h2><p>Верхнюю половину полотнища занимает фиолетовая полоса. Под ней расположены розовая и светло-сиреневая полосы. Белый рукописный знак «ve» находится в верхнем правом углу, у свободного края флага.</p>
<a class="more" href="{art}flag.webp" download>Скачать флаг в WebP{icon('arrow')}</a></div></section>
<section class="reading"><h2>Гимн Империи</h2><p>В качестве гимна участники выбрали песню «Mama ŠČ!» группы Let 3. В хронике она упоминается в разделе «Королевские регалии». Завершают запись слова «Звук нашей свободы».</p></section>""", related=[('about','Об Империи'),('structure','Устройство сообщества'),('documents','Архив документов')])
add('contacts','Контакты','У Верочкиной Империи два открытых канала связи в Telegram. В новостном канале публикуются сообщения сообщества. Для вопросов и общения с участниками открыт публичный чат.',f"""
{telegram()}<div class="reading"><h2>Другие проекты</h2><p>Проекты VeHistory, InstaVER и V massage находятся в разработке. Сроки их открытия пока не объявлены.</p></div>""",
    related=[('about','Об Империи'),('chronicle','Из хроники')])
add('search','Поиск по сайту','Введите название, дату или фрагмент текста. Поиск охватывает публикации и описания документов. Содержание сканов в поиск не входит.',f"""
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
<meta property="og:locale" content="ru_RU"><meta property="og:image" content="{SITE}{art}flag-share.jpg">
<meta property="og:image:alt" content="Флаг Верочкиной Империи на флагштоке.">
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
save(art+'arms.svg',favicon)
save(art+'index.js', 'window.portalIndex = '+json.dumps(index, ensure_ascii=False, indent=2)+';')
save('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
     ''.join(f'  <url><loc>{u}</loc></url>\n' for u in urls) + '</urlset>')
save('robots.txt',f'User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml')
print(f'{len(pages)} HTML pages, {len(index)} searchable entries')
