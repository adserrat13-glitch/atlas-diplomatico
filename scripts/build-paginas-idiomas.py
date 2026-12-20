"""Gera as páginas de idiomas avulsas do Atlas a partir dos HTML standalone do usuário.

Uso:
  python scripts/build-paginas-idiomas.py c2      <grammar_C2.html>
  python scripts/build-paginas-idiomas.py alemao  <Alemao A1-B1.html>
  python scripts/build-paginas-idiomas.py russo   <Russo A1.html>
  python scripts/build-paginas-idiomas.py espanhol <Espanhol.html>
  python scripts/build-paginas-idiomas.py hgrid   <pagina-ja-gerada.html>

Injeta a nav/sidebar do Atlas e troca o localStorage por ProgressSync
(progresso salvo na conta: simulado_checkpoints deck '__...__').
"""
import sys, re, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
kind, src = sys.argv[1], sys.argv[2]
h = open(src, encoding='utf-8').read()


def rep(a, b, cnt=1):
    global h
    assert h.count(a) == cnt, (a[:70], h.count(a))
    h = h.replace(a, b)


ATLAS_HEAD = ('<script src="icons.js"></script>\n'
              '<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2"></script>\n'
              '<script src="supabase.js"></script>\n'
              '<script src="js/progress-sync.js"></script>\n')

PAGES = [('/simulados.html', 'Simulados'), ('/rumo-c2.html', 'Rumo ao C2'),
         ('/alemao-a1b1.html', 'Alemão A1–B1'), ('/russo-a1.html', 'Russo A1'), ('/espanhol-pratica.html', 'Espanhol prática')]


def nav(active):
    links = '\n'.join(f'  <a href="{u}"{" class=\"active\"" if u == active else ""}>{n}</a>' for u, n in PAGES)
    return ('<nav class="atlas-nav">\n  <button class="nav-ham" onclick="openSidebar()" aria-label="Menu">☰</button>\n'
            '  <span class="nav-logo">ATLAS <span>DIPL.</span></span>\n' + links +
            '\n  <div class="nav-spacer"></div>\n  <span class="sync-status" id="syncStatus"></span>\n'
            '  <div class="nav-user" id="navUser">?</div>\n</nav>\n<aside id="sidebar"></aside>\n'
            '<script src="_sidebar.js"></script>\n')


PROFILE = ('<script>\nDB.getProfile().then(p=>{if(!p)return;const n=(p.name||p.email||\'?\').trim();'
           'const el=document.getElementById(\'navUser\');\n el.textContent=n.split(/\\s+/).map(w=>w[0])'
           '.slice(0,2).join(\'\').toUpperCase();el.title=n}).catch(()=>{});\n</script>\n')

# CSS da nav (independente de theme.css) + sidebar copiada de theme.css com cores fixas
NAV_CSS = '''
/* ── Atlas nav ── */
nav.atlas-nav{position:sticky;top:0;z-index:200;height:52px;background:#000;border-bottom:1px solid rgba(255,255,255,0.07);display:flex;align-items:center;padding:0 16px;gap:2px;overflow-x:auto;scrollbar-width:none;font-family:Inter,system-ui,sans-serif}
nav.atlas-nav::-webkit-scrollbar{display:none}
.nav-logo{font-size:13px;font-weight:900;letter-spacing:2.5px;margin-right:14px;white-space:nowrap;flex-shrink:0;color:#fff}
.nav-logo span{text-decoration:underline}
nav.atlas-nav a{color:#888;text-decoration:none;font-size:11px;font-weight:600;padding:5px 9px;border-radius:6px;transition:.15s;white-space:nowrap;flex-shrink:0;letter-spacing:.3px}
nav.atlas-nav a:hover{color:#fff;background:rgba(255,255,255,0.06)}
nav.atlas-nav a.active{color:#d4af37;border-bottom:2px solid #d4af37;border-radius:0;padding-bottom:3px}
.nav-ham{background:none;border:none;color:#888;font-size:16px;cursor:pointer;padding:4px 8px;border-radius:6px;flex-shrink:0;margin-right:4px;min-height:auto}
.nav-ham:hover{color:#fff;background:rgba(255,255,255,.07)}
.nav-spacer{flex:1;min-width:8px}
.nav-user{width:28px;height:28px;border-radius:50%;background:rgba(255,255,255,.1);display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:700;flex-shrink:0;margin-left:6px;color:#bbb}
.sync-status{font-size:11px;font-weight:600;white-space:nowrap;flex-shrink:0;padding:3px 10px;border-radius:20px;border:1px solid rgba(255,255,255,.1);color:#9ca3af}
.sync-status.ok{color:#34d399;border-color:rgba(52,211,153,.3)}
.sync-status.busy{color:#d4af37;border-color:rgba(212,175,55,.3)}
.sync-status.err{color:#f87171;border-color:rgba(248,113,113,.35)}
.sync-status:empty{display:none}
'''


def sidebar_css():
    t = open(os.path.join(ROOT, 'theme.css'), encoding='utf-8').read()
    a = t.index('#sidebar {')
    b = t.index('/* ── Cards / Surfaces')
    css = t[a:b]
    vals = {'--border2': 'rgba(255,255,255,0.10)', '--border': 'rgba(255,255,255,0.07)', '--gold': '#d4af37',
            '--muted2': '#5a5550', '--muted': '#8a8078', '--red2': '#8f2c22', '--red': '#B83A2D',
            '--surface': '#141416', '--text': '#f0ece6'}
    for k, v in vals.items():
        css = css.replace(f'var({k})', v)
    return css + '.sb-close{border:0 !important;min-height:auto !important;background:none !important}\n#sidebar{font-family:Inter,system-ui,sans-serif}\n'


HG_CSS = """
/* ── grade de lições/textos no cabeçalho (como no Rumo ao C2) ── */
header #hgrid{display:block;padding-block:0 30px}
header #hgrid[hidden]{display:none}
#hgrid .hgl{font-size:13px;font-weight:700;opacity:.8;margin-bottom:8px;text-transform:uppercase;letter-spacing:.06em}
#hgrid .hgg{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:6px}
#hgrid h4{grid-column:1/-1;margin:8px 0 0;font-size:14px;opacity:.85}
#hgrid button{display:flex;align-items:center;gap:10px;min-height:48px;padding:6px 12px;border:0;border-radius:8px;background:color-mix(in srgb,currentColor 14%,transparent);color:inherit;text-align:left;font:inherit;cursor:pointer}
#hgrid button:hover{background:color-mix(in srgb,currentColor 24%,transparent)}
#hgrid .n{flex:none;min-width:26px;font-weight:800;opacity:.75}
#hgrid .tt{flex:1;line-height:1.25}#hgrid .tt b{display:block;font-weight:600;font-size:15px}#hgrid .tt small{font-size:13px;opacity:.8}
#hgrid .pc{flex:none;font-size:12px;font-weight:700}
#hgrid button.cur{background:#fff;color:#161616}
#lchips,#rchips,#tchips{scroll-margin-top:120px}
.cbar .all,.cgrid{display:none!important}
"""

HG_JS = ("const __PK={},__HV={exercicios:'lchips',leitura:'rchips',treinos:'tchips'};"
 "function __hpc(id,i){try{if(id==='lchips'){const l=L[i],ok=l.e.filter((_,k)=>done[l.n+'-'+k]===1).length;"
 "return ok?`<span class=\"pc\">${ok}/${l.e.length}</span>`:''}}catch(e){}return ''}"
 "function hgrid(){const el=$('hgrid');if(!el)return;const id=__HV[st.view],p=id&&__PK[id];if(!p){el.hidden=true;return}el.hidden=false;"
 "const [items,cur,pick,unit]=p;"
 "el.innerHTML=`<div class=\"hgl\">${unit==='Lição'?'Lições':unit==='Texto'?'Textos':'Capítulos'} · toque para abrir</div><div class=\"hgg\">`"
 "+items.map((x,i)=>`${x.g&&(!i||items[i-1].g!==x.g)?`<h4>${esc(x.g)}</h4>`:''}<button type=\"button\" data-i=\"${i+1}\" class=\"${i+1===cur?'cur':''}\">"
 "<span class=\"n\">${x.k||i+1}</span><span class=\"tt\"><b>${esc(x.ru??x.de)}</b><small>${esc(x.pt)}</small></span>${__hpc(id,i)}</button>`).join('')+'</div>';"
 "el.querySelectorAll('button').forEach(b=>b.onclick=()=>{pick(+b.dataset.i);$(id).scrollIntoView({behavior:'smooth'})})}\n")


def add_hgrid():
    """Grade de lições/textos no cabeçalho, ligada ao picker() das páginas de idioma."""
    global h
    if 'id="hgrid"' in h:
        return
    i = h.index('</style>\n<header>')
    h = h[:i] + HG_CSS + h[i:]
    rep('</header>', '<div class="wrap" id="hgrid" hidden></div>\n</header>')
    rep('const openP={};', 'const openP={};' + HG_JS)
    rep('function picker(id,items,cur,unit,note,pick){', 'function picker(id,items,cur,unit,note,pick){__PK[id]=[items,cur,pick,unit];setTimeout(hgrid);')
    rep('function show(v){\n', 'function show(v){setTimeout(hgrid);\n')
    rep('function stats(){', 'function stats(){setTimeout(hgrid);')


def build_lang(title, out, pfx, ls, deck, active):
    global h
    h = re.sub(r'<title>.*?</title>', f'<title>{title} — Atlas Diplomático</title>\n' + ATLAS_HEAD, h, count=1)
    # 1º </style> do head recebe nav + sidebar
    i = h.index('</style>')
    h = h[:i] + NAV_CSS + sidebar_css() + h[i:]
    # abas da página não podem ser <nav> (o CSS da nav do Atlas pegaria)
    rep('<nav class="tabs" aria-label="Seções"><div class="wrap" role="tablist">',
        '<div class="tabs" role="navigation" aria-label="Seções"><div class="wrap" role="tablist">')
    rep('</div></nav>\n', '</div></div>\n')
    h = h.replace('nav.tabs{position:sticky;top:0;', 'div.tabs{position:sticky;top:52px;').replace('nav.tabs', 'div.tabs')
    rep('<body>\n', '<body>\n' + nav(active))
    # store → objeto em memória carregado da conta
    old = (f"const store={{get(k,d){{try{{const v=localStorage.getItem('{pfx}'+k);return v?JSON.parse(v):d}}catch(e){{return d}}}},"
           f"set(k,v){{try{{localStorage.setItem('{pfx}'+k,JSON.stringify(v))}}catch(e){{}}}}}};")
    rep(old, f"const _P=window.__PROG;const store={{get(k,d){{return Object.prototype.hasOwnProperty.call(_P,k)?_P[k]:d}},"
             f"set(k,v){{_P[k]=v;ProgressSync.save('{ls}','{deck}',_P)}}}};")
    rep('<script>\n{\n', '<script>\nwindow.__APP=function(){\n')
    loader = (f"<script>\n(async()=>{{await DB.requireAuth();let d=await ProgressSync.load('{ls}','{deck}');"
              f"if(!d){{d={{}};try{{for(let i=0;i<localStorage.length;i++){{const k=localStorage.key(i);"
              f"if(k.startsWith('{pfx}'))d[k.slice({len(pfx)})]=JSON.parse(localStorage.getItem(k))}}}}catch(e){{}}}}"
              f"window.__PROG=d;window.__APP()}})();\n</script>\n")
    rep('}\n</script>\n</body>', '};\n</script>\n' + loader + PROFILE + '</body>')
    add_hgrid()
    open(os.path.join(ROOT, out), 'w', encoding='utf-8', newline='\n').write(h)
    print('ok', out, len(h))


def build_c2():
    """Versão com textos da prova (tradução) + gramática. Todo o progresso vai num único objeto P
    salvo em ProgressSync('c2-gram','__rumo_c2_gram__'): {S,M,K,D} da gramática + 'tx-tr','tx-or','tx-bx','tx-area'."""
    global h
    SAVE = "ProgressSync.save('c2-gram','__rumo_c2_gram__',window.__PROG)"
    rep('<title>Rumo ao C2 · Gramática inglesa</title>',
        '<title>Rumo ao C2 — Atlas Diplomático</title>\n<link rel="stylesheet" href="theme.css"/>\n' + ATLAS_HEAD)
    rep('</style></head>', 'p{margin-block:1em}\n' + NAV_CSS + '.sb-close{border:0 !important;min-height:auto !important;background:none !important}\n</style></head>')
    rep('<body>\n', '<body>\n' + nav('/rumo-c2.html'))
    rep('<script>{\n', '<script>\nwindow.__APP=function(){\n')
    rep("try{S=JSON.parse(localStorage.getItem('gram-prog')||'{}')}catch(e){}\n"
        "try{M=JSON.parse(localStorage.getItem('gram-miss')||'{}')}catch(e){}\n"
        "try{K=JSON.parse(localStorage.getItem('gram-kahoot')||'{}')}catch(e){}\n"
        "try{D=JSON.parse(localStorage.getItem('gram-done')||'null')}catch(e){}\n",
        "{const d=window.__PROG;S=d.S||{};M=d.M||{};K=d.K||{};D=d.D||null}\n")
    s = h.index("const save=()=>{try{localStorage.setItem('gram-done'"); e = h.index('\n', s)
    h = h[:s] + "const save=()=>{Object.assign(window.__PROG,{S,M,K,D});" + SAVE + "};" + h[e:]
    s = h.index("const tj={get(k){try{return JSON.parse(localStorage.getItem('gram-tx-'"); e = h.index('\n', s)
    h = (h[:s] + "const tj={get(k){return window.__PROG['tx-'+k]||{}},set(k,v){window.__PROG['tx-'+k]=v;" + SAVE + "}};" + h[e:])
    rep('(guardada só neste navegador)', '(guardada na sua conta do Atlas)')
    rep("try{window.claude?.hot?.snapshot?.(()=>({cur,view,area,xc}))}catch(e){}\n"
        "window.claude?.hot?.ready?window.claude.hot.ready(start):start(window.claude?.hot?.data);",
        "start();")
    rep('}</script>\n</body>', '};</script>\n<script>\n(async()=>{await DB.requireAuth();'
        "window.__PROG=await ProgressSync.load('c2-gram','__rumo_c2_gram__')||{};window.__APP()})();\n</script>\n" + PROFILE + '</body>')
    assert 'gram-prog' not in h and 'gram-done' not in h and 'gram-tx-' not in h
    open(os.path.join(ROOT, 'rumo-c2.html'), 'w', encoding='utf-8', newline='\n').write(h)
    print('ok rumo-c2.html', len(h))


if kind == 'c2':
    build_c2()
elif kind == 'alemao':
    build_lang('Alemão A1–B1', 'alemao-a1b1.html', 'de1:', 'de1-prog', '__alemao_a1b1__', '/alemao-a1b1.html')
elif kind == 'russo':
    build_lang('Russo A1', 'russo-a1.html', 'ru1:', 'ru1-prog', '__russo_a1__', '/russo-a1.html')
elif kind == 'espanhol':
    build_lang('Espanhol prática', 'espanhol-pratica.html', 'es1:', 'es1-prog', '__espanhol_pratica__', '/espanhol-pratica.html')
elif kind == 'hgrid':  # aplica a grade do cabeçalho numa página já gerada
    add_hgrid()
    open(src, 'w', encoding='utf-8', newline='\n').write(h)
    print('ok hgrid', src)
