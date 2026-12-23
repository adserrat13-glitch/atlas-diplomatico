"""Gera portugues-cespe.html (Questões CESPE · Língua Portuguesa) a partir do HTML avulso do usuário.

Uso:
  python scripts/build-portugues-cespe.py <Portugues.html>

Injeta a nav/sidebar do Atlas, aplica o tema escuro/dourado do Atlas e troca o
localStorage por ProgressSync (progresso salvo na conta):
  respostas  -> simulado_checkpoints '__lp_cespe__'         (ls 'cespe600_pt_v1')
  recordes   -> simulado_checkpoints '__lp_cespe_kahoot__'  (ls 'cespe600_kahoot_v1')
As chaves do localStorage são as do HTML original: o progresso feito no arquivo
avulso neste navegador sobe para a conta no primeiro acesso.
"""
import sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# reaproveita NAV_CSS / sidebar_css / PROFILE / ATLAS_HEAD do script dos idiomas sem executá-lo
_src = open(os.path.join(ROOT, 'scripts', 'build-paginas-idiomas.py'), encoding='utf-8').read()
_src = _src[:_src.index("if kind == 'c2':")].replace("kind, src = sys.argv[1], sys.argv[2]\nh = open(src, encoding='utf-8').read()", "h=''")
_ns = {'__file__': os.path.join(ROOT, 'scripts', 'build-paginas-idiomas.py')}
exec(_src, _ns)
NAV_CSS, sidebar_css, PROFILE, ATLAS_HEAD = _ns['NAV_CSS'], _ns['sidebar_css'], _ns['PROFILE'], _ns['ATLAS_HEAD']

OUT = 'portugues-cespe.html'
h = open(sys.argv[1], encoding='utf-8').read()


def rep(a, b, cnt=1):
    global h
    assert h.count(a) == cnt, (a[:70], h.count(a))
    h = h.replace(a, b)


PAGES = [('/simulados.html', 'Simulados'), ('/portugues-cespe.html', 'Português CESPE'),
         ('/arena-politica-internacional.html', 'Política Internacional'),
         ('/arena-direito-internacional.html', 'Direito Internacional'), ('/arena-cronologia.html', 'Cronologia')]


def nav(active):
    links = '\n'.join(f'  <a href="{u}"{" class=\"active\"" if u == active else ""}>{n}</a>' for u, n in PAGES)
    return ('<nav class="atlas-nav">\n  <button class="nav-ham" onclick="openSidebar()" aria-label="Menu">☰</button>\n'
            '  <span class="nav-logo">ATLAS <span>DIPL.</span></span>\n' + links +
            '\n  <div class="nav-spacer"></div>\n  <span class="sync-status" id="syncStatus"></span>\n'
            '  <div class="nav-user" id="navUser">?</div>\n</nav>\n<aside id="sidebar"></aside>\n'
            '<script src="_sidebar.js"></script>\n')


THEME = '''
/* ===== Tema Atlas Diplomático ===== */
:root,:root[data-theme],:root:not([data-theme=light]){color-scheme:dark;--bg:#0f1115;--card:#16181d;--ink:#e5e7eb;--mut:#9ca3af;--line:rgba(255,255,255,.12);
 --acc:#d4af37;--accs:rgba(212,175,55,.14);--ok:#34d399;--oks:rgba(52,211,153,.12);--bad:#f87171;--bads:rgba(248,113,113,.12);--warn:#f59e0b;--warns:rgba(245,158,11,.12)}
body{background:#0f1115;background-image:linear-gradient(rgba(255,255,255,.022) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.022) 1px,transparent 1px);background-size:44px 44px;background-attachment:fixed}
header{top:52px;background:#0a0b0d;border-bottom:1px solid var(--line)}
h1{font-family:Georgia,"Times New Roman",serif;font-weight:900;font-size:19px;color:#fff;letter-spacing:.3px}
h2,h3,h4{font-family:Georgia,"Times New Roman",serif}
.tab{font-family:Georgia,serif;font-weight:700;color:#d6d3d1;border:0;border-radius:0;border-bottom:2px solid transparent;padding:8px 12px}
.tab:hover{color:#fff}
.tab.on{background:transparent;color:#d4af37;border-color:transparent;border-bottom-color:#d4af37}
.bar{background:rgba(255,255,255,.08)}
.card,.kpi{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.14);border-radius:20px;box-shadow:0 0 60px rgba(142,167,255,.04)}
.pill{border:1px solid rgba(212,175,55,.55);background:transparent;color:#d4af37}
.ctx{background:#1c1c1f;border-left-color:#d4af37;color:#d6d3d1}
.stem{color:#f0ece6}
.btn{background:#16181d;border-color:rgba(255,255,255,.14);border-radius:10px;font-family:Georgia,serif}
.btn:hover:not(:disabled){border-color:rgba(212,175,55,.6)}
.opt b{background:transparent;border:1px solid rgba(212,175,55,.55);color:#d4af37}
.link{color:#d4af37}
.mini div{background:#1c1c1f}.mini b,.kpi b{color:#d4af37;font-family:Georgia,serif}
.cell{background:#16181d}
select,input[type=search]{background:#1c1c1f;border-color:rgba(255,255,255,.14);color:var(--ink)}
.fb h4{color:#f0ece6}
.khero{background:radial-gradient(120% 100% at 0% 0%,#1d1a10 0%,#121418 55%,#0f1115 100%);border:1px solid rgba(212,175,55,.35);box-shadow:0 0 80px rgba(212,175,55,.06);color:#f0ece6}
.khero h2{color:#d4af37}
.kgo{background:#d4af37;color:#0f1115;box-shadow:0 4px 0 #6b5716;font-family:Georgia,serif}
.kgo:active{box-shadow:0 2px 0 #6b5716}
.ktimer i{background:#d4af37}
.kq{background:#1c1c1f;color:#f0ece6;border-color:rgba(255,255,255,.12)}
.kend .big{color:#d4af37}
.kpod div{background:#16181d}
::-webkit-scrollbar{width:10px;height:10px}::-webkit-scrollbar-thumb{background:#2a2f3a;border-radius:10px}::-webkit-scrollbar-track{background:transparent}
'''

# 1) head: título, scripts do Atlas, tema
rep('<title>Questões CESPE – Língua Portuguesa</title>',
    '<title>Português CESPE — Atlas Diplomático</title>\n' + ATLAS_HEAD)
rep('</style>\n</head>', THEME + NAV_CSS + sidebar_css() + '</style>\n</head>')
# botão "Próxima" em destaque: texto escuro sobre o dourado
rep("background:var(--acc);color:#fff;border-color:var(--acc)", "background:var(--acc);color:#0f1115;border-color:var(--acc)")

# 2) nav do Atlas
rep('<body>\n', '<body>\n' + nav('/' + OUT))

# 3) progresso na conta: carrega antes de rodar o app (o script inteiro vira uma função async)
rep('<script>\nconst DATA=',
    "<script>\n(async()=>{await DB.requireAuth();"
    "const __st=await ProgressSync.load('cespe600_pt_v1','__lp_cespe__');"
    "const __rec=await ProgressSync.load('cespe600_kahoot_v1','__lp_cespe_kahoot__');\nconst DATA=")
rep("try{const s=localStorage.getItem(KEY);if(s)st=Object.assign(st,JSON.parse(s));}catch(e){}",
    "if(__st)st=Object.assign(st,__st);")
rep("function save(){try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){}}",
    "function save(){ProgressSync.save(KEY,'__lp_cespe__',st)}")
rep("let rec={};try{rec=JSON.parse(localStorage.getItem(KEY2)||'{}')}catch(e){}",
    "let rec=__rec||{};")
rep("const saveRec=()=>{try{localStorage.setItem(KEY2,JSON.stringify(rec))}catch(e){}};",
    "const saveRec=()=>ProgressSync.save(KEY2,'__lp_cespe_kahoot__',rec,0);")
rep("home();\n}\n</script>\n</body>", "home();\n}\n})();\n</script>\n" + PROFILE + "</body>")

open(os.path.join(ROOT, OUT), 'w', encoding='utf-8', newline='\n').write(h)
print('ok', OUT, len(h))
