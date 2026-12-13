"""Shared line icons and the one-colour ВИ mark."""
paths = {
    'arrow': 'M3 12h17m-6-6 6 6-6 6',
    'back': 'M21 12H4m6-6-6 6 6 6',
    'out': 'M5 19 19 5M6 5h13v13',
    'search': 'M17.5 10.5a7 7 0 1 1-14 0 7 7 0 0 1 14 0ZM16 16l5 5',
    'menu': 'M2 5h20M2 12h20M2 19h20',
    'close': 'M5 5l14 14M19 5 5 19',
    'plus': 'M4 12h16M12 4v16',
    'minus': 'M4 12h16',
    'zoom': 'M17.5 10.5a7 7 0 1 1-14 0 7 7 0 0 1 14 0ZM16 16l5 5M7.5 10.5h6M10.5 7.5v6',
    'book': 'M2 4q6-1.6 10 1.5Q16 2.4 22 4v15q-6-1.6-10 1.5Q8 17.4 2 19ZM12 5.5v15M5 7q2-.3 4 .6m-4 3q2-.3 4 .6M15 7.6q2-.9 4-.6m-4 4.2q2-.9 4-.6',
    'archive': 'M2 3h20v5H2zM4 8v13h16V8m-11 4h6v3H9z',
    'paper': 'M5 2h10l4 4v16H5zM14 2v5h5M8 11h8m-8 4h8m-8 4h4',
    'crown': 'M3 7l2 10h14l2-10-5.3 5L12 4l-3.7 8zM5 20h14M11 14h2M2 4.2h.2M21.8 4.2h.2M12 1.4h.1',
    'mail': 'M2 4.5h20v15H2zM2.4 5l9.6 8 9.6-8M2.5 19l7-7.5m12 7.5-7-7.5',
    'plane': 'M2 11 22 3l-4 18-7-5-3 3v-5l10-8-12 7z',
    'pin': 'M20 10c0 5-8 12-8 12s-8-7-8-12a8 8 0 0 1 16 0ZM15 10a3 3 0 1 1-6 0 3 3 0 1 1 6 0Z',
    'people': 'M16 7a4 4 0 1 1-8 0 4 4 0 1 1 8 0ZM5 21c0-9 14-9 14 0M3 6a3 3 0 0 1 0 6M21 6a3 3 0 0 0 0 6M1 19q0-4 4-4M23 19q0-4-4-4',
}
def icon(key):
    return f'<svg aria-hidden="true" class="icon {key}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="{paths[key]}"/></svg>'

letters = """<path fill-rule="evenodd" d="M22 29h14c11 0 14 11 3 14 13 1 12 16-3 16H22v-1.6l3.5-.7V31.3l-3.5-.7zM31 31v11h3c8 0 8-11 .2-11zM31 44v13h4c9 0 9-13-.5-13z"/>
<path d="M45 29h12v1.6l-3 .7v21l13-21-3-.7V29h12v1.6l-3.5.7v25.4l3.5.7V59H64v-1.6l3-.7V36L54 57l3 .5V59H45v-1.6l3.5-.7V31.3l-3.5-.7z"/>"""
branch = """<path fill="none" stroke="currentColor" stroke-width="1.6" d="M56 82Q2 72 14 26"/>
<path d="M13 34Q8 25 19 15q1 10-6 19M12 46Q3 41 3 29q9 7 9 17M13 45q0-10 9-15-1 10-9 15M16 57Q5 53 3 43q10 3 13 14M17 56q-5-8 3-17 2 11-3 17M23 66Q9 64 6 55q12 2 17 11M24 65q-8-9-2-17 5 10 2 17M34 73q-15 2-21-6 11-1 21 6M35 72Q24 68 26 58q10 7 9 14M45 78Q35 84 23 76q12-2 22 2M46 77q-12-3-12-11 10 3 12 11"/>"""
mark = f"""<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true" class="mark" viewBox="0 0 98 88" fill="currentColor">
{letters}{branch}<g transform="translate(98 0) scale(-1 1)">{branch}</g>
<path d="M34 9l9 7 6-11 6 11 9-7-4 12H38zm4 14h22v2H38zM47 3l2-3 2 3-2 2zM32 7l2-2 2 2-2 2zM62 7l2-2 2 2-2 2zM46 69l3-4 3 4-3 4z"/></svg>"""
favicon = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="8" fill="#102a43"/><g transform="translate(-17 -12)" fill="white">{letters}</g></svg>'
seal = f"""<svg role="img" aria-label="Графическая печать Верочкиной Империи" viewBox="0 0 240 240" class="seal" fill="currentColor">
<defs><path id="ring" d="M120 120m-94 0a94 94 0 1 1 188 0a94 94 0 1 1-188 0"/></defs>
<g fill="none" stroke="currentColor"><circle cx="120" cy="120" r="115" stroke-width="3"/><circle cx="120" cy="120" r="110"/><circle cx="120" cy="120" r="85" stroke-width="2"/></g>
<text font-size="12" letter-spacing="1.5"><textPath href="#ring" textLength="583">ВЕРОЧКИНА ИМПЕРІЯ · ИМПЕРАТОРСКАЯ КАНЦЕЛЯРІЯ · ХРАНИТЬ ВѢЧНО ·</textPath></text>
<g transform="translate(42 50) scale(1.6)">{mark.replace('class="mark"', 'width="98" height="88"')}</g></svg>"""
