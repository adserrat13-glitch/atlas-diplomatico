"""Gera as Arenas (páginas de estudo gamificadas) do Atlas a partir dos HTML standalone do usuário.

Uso:
  python scripts/build-arenas.py cronologia <cronologia Completa.html>
  python scripts/build-arenas.py di         <Direito Internacional.html>
  python scripts/build-arenas.py pi2        <Politica Internacional II.html>

Injeta a nav/sidebar do Atlas, aplica o tema escuro/dourado do Atlas e troca o
localStorage por ProgressSync (progresso salvo na conta: simulado_checkpoints
deck '__arena_...__'). A chave do localStorage é a mesma do HTML original, então
o progresso feito no arquivo avulso neste navegador sobe para a conta.
"""
import sys, re, os, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# reaproveita NAV_CSS / sidebar_css / PROFILE / ATLAS_HEAD do script dos idiomas sem executá-lo
_src = open(os.path.join(ROOT, 'scripts', 'build-paginas-idiomas.py'), encoding='utf-8').read()
_src = _src[:_src.index("if kind == 'c2':")].replace("kind, src = sys.argv[1], sys.argv[2]\nh = open(src, encoding='utf-8').read()", "h=''")
_ns = {'__file__': os.path.join(ROOT, 'scripts', 'build-paginas-idiomas.py')}
exec(_src, _ns)
NAV_CSS, sidebar_css, PROFILE, ATLAS_HEAD = _ns['NAV_CSS'], _ns['sidebar_css'], _ns['PROFILE'], _ns['ATLAS_HEAD']

kind, src = sys.argv[1], sys.argv[2]
h = open(src, encoding='utf-8').read()

PAGES = [('/simulados.html', 'Simulados'), ('/arena-cronologia.html', 'Cronologia'),
         ('/arena-politica-internacional.html', 'Política Internacional'),
         ('/arena-direito-internacional.html', 'Direito Internacional')]

CFG = {
    'cronologia': dict(out='arena-cronologia.html', title='Arena · Cronologia', key='arena_diplomata_completa_v1',
                       deck='__arena_cronologia__', logo='Cronologia'),
    'di': dict(out='arena-direito-internacional.html', title='Arena · Direito Internacional', key='arena_diplomata_di_v1',
               deck='__arena_di__', logo='Direito Internacional'),
    'pi2': dict(out='arena-politica-internacional.html', title='Arena · Política Internacional', key='arena_diplomata_pi2_v1',
                deck='__arena_pi2__', logo='Política Internacional'),
}[kind]


def rep(a, b, cnt=1):
    global h
    assert h.count(a) == cnt, (a[:70], h.count(a))
    h = h.replace(a, b)


def nav(active):
    links = '\n'.join(f'  <a href="{u}"{" class=\"active\"" if u == active else ""}>{n}</a>' for u, n in PAGES)
    return ('<nav class="atlas-nav">\n  <button class="nav-ham" onclick="openSidebar()" aria-label="Menu">☰</button>\n'
            '  <span class="nav-logo">ATLAS <span>DIPL.</span></span>\n' + links +
            '\n  <div class="nav-spacer"></div>\n  <span class="sync-status" id="syncStatus"></span>\n'
            '  <div class="nav-user" id="navUser">?</div>\n</nav>\n<aside id="sidebar"></aside>\n'
            '<script src="_sidebar.js"></script>\n')


# Tema do Atlas para a página de Política Internacional II (originalmente clara)
PI_THEME = '''
/* ===== Tema Atlas Diplomático ===== */
:root{color-scheme:dark;--bg:#0f1115;--card:rgba(255,255,255,.04);--ink:#e5e7eb;--muted:#9ca3af;--line:rgba(255,255,255,.12);
 --brand:#d4af37;--brand2:#d4af37;--ok:#34d399;--bad:#f87171;--warn:#f59e0b;--sh:0 0 60px rgba(142,167,255,.04);--r:20px}
html,body{background:var(--bg);color:var(--ink);font-family:Georgia,"Times New Roman",serif}
body{background-image:linear-gradient(rgba(255,255,255,.022) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.022) 1px,transparent 1px);background-size:44px 44px;background-attachment:fixed}
header{background:#0a0b0d;border-bottom:1px solid var(--line);box-shadow:none;padding:12px 18px 0}
.logo{font-weight:900;font-size:21px;color:#fff}
.logo small{font-family:Inter,system-ui,sans-serif;color:var(--muted);opacity:1;margin-top:2px}
.pill{background:transparent;border:1px solid rgba(212,175,55,.55);color:#d4af37;font-family:Georgia,serif}
.pill b{color:#d4af37}
.tabnav button{color:#d6d3d1;font-family:Georgia,serif;font-weight:700;letter-spacing:.4px;border-radius:0;padding:10px 12px 9px;border-bottom:2px solid transparent;background:transparent}
.tabnav button:hover{color:#fff}
.tabnav button.on{background:transparent;color:#d4af37;border-bottom-color:#d4af37}
h2{font-weight:900;letter-spacing:.3px;color:#fff}h3,h4{color:#f0ece6}
.sub,.muted{color:var(--muted)}
.card{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.14);border-radius:20px;box-shadow:var(--sh)}
.big{color:#d4af37;font-weight:900}
.btn{background:#d4af37;color:#0f1115;border-radius:10px;font-family:Georgia,serif}
.btn:hover{filter:brightness(1.08)}
.btn.alt{background:transparent;color:#d4af37;border:1.5px solid rgba(212,175,55,.6)}
.btn.gold{background:#f07167;color:#fff}
.chip{background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.14);color:#d6d3d1;font-family:Georgia,serif}
.chip:hover{border-color:rgba(212,175,55,.5)}
.chip.on{background:#d4af37;color:#0f1115;border-color:#d4af37}
select,textarea{background:#1c1c1f;color:var(--ink);border:1px solid rgba(255,255,255,.14)}
.bar{background:rgba(255,255,255,.08)}.bar>span{background:#d4af37}
.mastery{color:#d6d3d1}
.face{border:1px solid rgba(255,255,255,.14);box-shadow:0 10px 40px rgba(0,0,0,.4)}
.front{background:#16181d}.back{background:#1d1a10;border-color:rgba(212,175,55,.35)}
.face .q,.face .a{color:#f0ece6}
.boxes div{background:#16181d;border:1px solid rgba(255,255,255,.1);color:#d6d3d1}.boxes b{color:#d4af37}
.stem{background:#1c1c1f;color:#d6d3d1;border-left-color:#d4af37}
.item{color:#f0ece6}
.fb.ok{background:rgba(52,211,153,.12);color:#6ee7b7}.fb.bad{background:rgba(248,113,113,.12);color:#fca5a5}.fb.neu{background:rgba(255,255,255,.05);color:#d6d3d1}
.opts button{background:#16181d;border:1px solid rgba(255,255,255,.12);color:var(--ink)}
.opts button .L{color:#d4af37}
.opts button.right{background:rgba(52,211,153,.12);border-color:#34d399}
.opts button.wrong{background:rgba(248,113,113,.12);border-color:#f87171}
.kh{background:radial-gradient(120% 100% at 0% 0%,#1d1a10 0%,#121418 55%,#0f1115 100%);border:1px solid rgba(212,175,55,.35);box-shadow:0 0 80px rgba(212,175,55,.06)}
.kh .kq{background:#1c1c1f;color:#f0ece6;border:1px solid rgba(255,255,255,.12);box-shadow:none}
.kh .meta{color:#e5e7eb}
.timer{background:rgba(255,255,255,.1)}.timer span{background:#d4af37}
.kh .kopts button{box-shadow:0 4px 0 rgba(0,0,0,.45);font-family:Georgia,serif}
.mmbox{background:#121418;border:1px solid rgba(255,255,255,.1)}
.mmpanel .sub{background:#1c1c1f;border-left-color:#d4af37}.mmpanel .sub:hover{background:#24221c}
.mmpanel .sub span{color:#a8a29e}
.mmlist .lk{border-left-color:color-mix(in srgb,var(--c) 45%,#0f1115)}
.mmlist .d1>.lt{background:color-mix(in srgb,var(--c) 18%,#0f1115)}
.mmlist .ld{color:#a8a29e}
.mmlist .blur{text-shadow:0 0 8px rgba(255,255,255,.55)}
.tl{border-left-color:rgba(255,255,255,.12)}.tl .ev::before{border-color:#0f1115}.tl .yr{color:#d4af37}
.ord li{background:#16181d;border:1px solid rgba(255,255,255,.12);color:var(--ink)}
.ord li button{background:#2a2f3a;color:#e5e7eb}
.ord li.ok{background:rgba(52,211,153,.12);border-color:#34d399}.ord li.no{background:rgba(248,113,113,.12);border-color:#f87171}
.ord li .y{color:#d4af37}
.tip p{color:#a8a29e}
.upd{background:rgba(245,158,11,.10);border-left-color:#f59e0b;color:#e7e5e4}
table.plan td,table.plan th{border-bottom-color:rgba(255,255,255,.1)}
.toast{background:#d4af37;color:#0f1115}
::-webkit-scrollbar{width:10px;height:10px}::-webkit-scrollbar-thumb{background:#2a2f3a;border-radius:10px}::-webkit-scrollbar-track{background:transparent}
'''


def style_fix(css):
    # as abas da arena eram <nav id="nav">; o seletor `nav` pegaria a nav do Atlas
    css = re.sub(r'(?<![\w.#-])nav(?=\s*[{:,\s.])(?!\.atlas)', '.tabnav', css)
    css = css.replace('position:sticky;top:0;z-index:20', 'position:sticky;top:52px;z-index:20')
    for a, b in (('top:130px', 'top:182px'), ('top:120px', 'top:172px')):
        css = css.replace(a, b)
    return css


# 1) head
h = re.sub(r'<title>.*?</title>', f'<title>{CFG["title"]} — Atlas Diplomático</title>\n' + ATLAS_HEAD, h, count=1)
s = h.index('<style>') + len('<style>'); e = h.index('</style>')
css = style_fix(h[s:e])
if kind == 'pi2':
    css += PI_THEME
h = h[:s] + css + NAV_CSS + sidebar_css() + h[e:]

# 2) abas internas + nav do Atlas + logo
rep('<nav id="nav"></nav>', '<div id="nav" class="tabnav" role="navigation" aria-label="Seções"></div>')
rep('<body>\n', '<body>\n' + nav('/' + CFG['out']))
if kind == 'cronologia':
    rep('<span class="lg">☰</span>', '')
    rep('<span class="lt1">ARENA <u>DIPL.</u></span>', '<span class="lt1">CRONOLOGIA</span>')
elif kind == 'di':
    rep('<div>Atlas <b>Dipl.</b><small>', '<div>Arena <b>Direito Internacional</b><small>')
else:
    rep('🎓 <div>Arena Diplomata<small>', '🎓 <div>Arena · Política Internacional<small>')

# 3) progresso na conta (ProgressSync), mesma chave do localStorage original
KEY, DECK = CFG['key'], CFG['deck']
rep('function save(){try{localStorage.setItem(KEY,JSON.stringify(S));}catch(e){}}',
    f"function save(){{ProgressSync.save(KEY,'{DECK}',S)}}")
load_line = ('try{const raw=localStorage.getItem(KEY);if(raw)S=Object.assign(S0(),JSON.parse(raw));}catch(e){}'
             if kind == 'cronologia' else
             'try{const raw=localStorage.getItem(KEY);if(raw)S=Object.assign(S,JSON.parse(raw));}catch(e){}')
rep(load_line, '')
base = 'S0()' if kind == 'cronologia' else 'S'
rep('\nhud();nav();VIEWS.home();\n',
    f"\n(async()=>{{await DB.requireAuth();let d=await ProgressSync.load(KEY,'{DECK}');"
    f"if(d)S=Object.assign({base},d);hud();nav();VIEWS.home();}})();\n")
rep('</body>', PROFILE + '</body>')

open(os.path.join(ROOT, CFG['out']), 'w', encoding='utf-8', newline='\n').write(h)
print('ok', CFG['out'], len(h))
