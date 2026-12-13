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

mark = '<img class="mark" src="assets/portal/arms.svg" alt="" width="200" height="228">'
favicon = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 228" role="img" aria-labelledby="arms-title">
  <title id="arms-title">Герб Верочкиной Империи</title>
  <defs>
    <clipPath id="shield">
      <path d="M5 4H195V95C195 156 162 198 100 224C38 198 5 156 5 95Z"/>
    </clipPath>
  </defs>
  <g clip-path="url(#shield)">
    <path fill="#ae83ff" d="M0 0H200V118H0Z"/>
    <path fill="#fe83bf" d="M0 117H200V173H0Z"/>
    <path fill="#e7b3f9" d="M0 172H200V228H0Z"/>
    <path fill="#fff" fill-rule="evenodd" transform="translate(30 24) scale(.305)" d="M11 45C29 20 57 33 53 66C49 104 67 135 80 178L113 79C119 57 131 48 155 59C185 73 207 67 234 51C261 8 301-10 331 8C380 39 322 121 263 153C277 184 337 167 377 136L441 80C459 65 468 79 453 102C430 138 386 179 341 202C282 230 211 205 216 133L219 109C197 117 174 114 154 106L99 222C92 237 84 240 66 239C48 239 45 226 39 201L7 106C-1 80-3 62 11 45ZM266 110C289 95 330 51 310 41C296 35 270 74 266 110Z"/>
  </g>
</svg>"""
