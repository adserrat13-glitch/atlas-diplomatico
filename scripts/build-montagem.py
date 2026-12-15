# Gera montagem-<materia>.html a partir da página avulsa (versão do Desktop),
# encaixando nav do Atlas, tema escuro e sincronização de progresso (progress-sync.js).
# Uso: python scripts/build-montagem.py "<arquivo fonte>.html" <slug> "<Nome>" <deck>
#   ex.: python scripts/build-montagem.py "C:/Users/Dinopc/Desktop/Montagem de respostas — Direito2 CACD.html" direito "Direito" __disc_dir__
# Depois, atualize em montagem-respostas.html o 'total' da matéria (o script imprime).
import json, re, sys, pathlib

src, slug, nome, deck = sys.argv[1:5]
root = pathlib.Path(__file__).resolve().parent.parent
h = pathlib.Path(src).read_text(encoding='utf-8')
diag = (root / 'diagnostico-cacd.html').read_text(encoding='utf-8')

def rep(old, new, count=1):
    global h
    if old not in h:
        sys.exit(f'trecho não encontrado: {old[:70]!r}')
    h = h.replace(old, new, count)

nav_css = diag[diag.index('/* ── Atlas nav ── */'):diag.index('.sb-close')]
nav_css += '.sb-close{border:0 !important;min-height:auto !important;background:none !important}\n'

rep(re.search(r'<title>[^<]*</title>', h).group(0),
    f'<title>Montagem de respostas — {nome} — Atlas Diplomático</title>')
rep('<meta name="viewport" content="width=device-width,initial-scale=1">',
    '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
    '<link rel="stylesheet" href="theme.css"/>\n<script src="icons.js"></script>\n'
    '<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2"></script>\n'
    '<script src="supabase.js"></script>\n<script src="js/progress-sync.js"></script>')
# tema escuro do Atlas por cima da paleta da página
dark = (':root,:root[data-theme]{color-scheme:dark;--bg:#0f1115;--ink:#e5e7eb;--mut:#9ca3af;--pl:#171a21;--ln:#2a2f3a;'
        '--hi:#d4af37;--paper:#14171d;--rule:#262a33;--ok:#34d399;--bad:#f87171;--p6:#e5e7eb}\n'
        'body{background:var(--bg);color:var(--ink)}\n'
        'button.pri{background:var(--hi);color:#0f1115;border-color:var(--hi);font-weight:700}button.pri:hover{background:#b8962e}\n'
        'button:not(.pri):hover{border-color:var(--hi)}h1{font-family:Georgia,serif;color:#fff}\n'
        'summary{cursor:pointer;color:var(--hi)}.back{color:var(--hi);text-decoration:none;font-size:14px}\n')
rep('</style>\n<script>new MutationObserver', dark + nav_css + '</style>\n<script>new MutationObserver')
rep('<body>', '<body>\n<nav>\n  <button class="nav-ham" onclick="openSidebar()" aria-label="Menu">☰</button>\n'
    '  <span class="nav-logo">ATLAS <span>DIPL.</span></span>\n  <a href="/simulados.html">Simulados</a>\n'
    '  <a href="/diagnostico-cacd.html">Diagnóstico CACD</a>\n  <a href="/montagem-respostas.html" class="active">Montagem de respostas</a>\n'
    '  <div class="nav-spacer"></div>\n  <span class="sync-status" id="syncStatus"></span>\n  <div class="nav-user" id="navUser">?</div>\n'
    '</nav>\n<aside id="sidebar"></aside>\n<script src="_sidebar.js"></script>')
rep('.bar{position:sticky;top:0;', '.bar{position:sticky;top:52px;')
rep("const save=()=>{try{localStorage.setItem(K,JSON.stringify(S))}catch(e){}};",
    f"const save=()=>ProgressSync.save(K,'{deck}',S,4000);")
rep("app.innerHTML=`<h1>Montagem de respostas — Direito CACD</h1>",
    "app.innerHTML=`<p><a class=\"back\" href=\"/montagem-respostas.html\">← Todas as matérias</a></p><h1>Montagem de respostas — Direito CACD</h1>")
rep(".then(j=>{D=j;S=load()||",
    f".then(async j=>{{D=j;await DB.requireAuth();S=await ProgressSync.load(K,'{deck}')||")

out = root / f'montagem-{slug}.html'
out.write_text(h, encoding='utf-8')
data = json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>', h, re.S).group(1))
print(out.name, '· questões com banco:', len(data['banks']), 'de', len(data['qs']))
