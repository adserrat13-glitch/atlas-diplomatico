"""Gera apostila-cacd.html a partir do HTML avulso do usuário (Desktop/arenas/Apostila CACD completa.html).

Uso:
  python scripts/build-apostila.py <Apostila CACD completa.html>

Injeta a nav/sidebar do Atlas, aplica o tema escuro/dourado e troca o localStorage por
ProgressSync (simulado_checkpoints '__apostila_cacd__', ls 'cacd-v1').
Também passa a guardar o simulado da apostila, que o original não salva:
  S.sm = {q:[ids], r:{id:'C'|'E'}, f:corrigido}   simulado aberto
  S.h  += {k:'s', o, e, n, t}                     notas dos simulados corrigidos
"""
import sys, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# reaproveita nav(), NAV_CSS etc. do script dos idiomas sem executá-lo
_p = os.path.join(ROOT, 'scripts', 'build-paginas-idiomas.py')
_src = open(_p, encoding='utf-8').read()
_src = _src[:_src.index("if kind == 'c2':")].replace("kind, src = sys.argv[1], sys.argv[2]\nh = open(src, encoding='utf-8').read()", "h=''")
_ns = {'__file__': _p}
exec(_src, _ns)
_ns['PAGES'][:] = [('/simulados.html', 'Simulados'), ('/apostila-cacd.html', 'Apostila CACD'),
                   ('/portugues-cespe.html', 'Português CESPE'),
                   ('/arena-politica-internacional.html', 'Política Internacional'),
                   ('/arena-direito-internacional.html', 'Direito Internacional'),
                   ('/arena-cronologia.html', 'Cronologia')]

OUT = 'apostila-cacd.html'
h = open(sys.argv[1], encoding='utf-8').read()


def rep(a, b, cnt=1):
    global h
    assert h.count(a) == cnt, (a[:70], h.count(a))
    h = h.replace(a, b)


THEME = '''
/* ===== Identidade do Atlas (mesmos valores de simulados.html) ===== */
:root,:root[data-theme]{color-scheme:dark;--bg:#0f1115;--ink:#e5e7eb;--mut:#9ca3af;--line:#2a2f3a;--soft:#16181d;--wine:#d4af37;--link:#d4af37;--ok:#34d399;--no:#f87171;--mark:#e9d9a0;--gd:rgba(212,175,55,.12);--card:linear-gradient(180deg,rgba(255,255,255,.045),rgba(255,255,255,.02))}
html{scroll-padding-top:128px}
body{font-family:Georgia,"Times New Roman",serif;background:#0f1115 linear-gradient(rgba(255,255,255,.025) 1px,transparent 1px) 0 0/40px 40px fixed;background-image:linear-gradient(rgba(255,255,255,.025) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.025) 1px,transparent 1px)}
h1,h2,h3,h4,button,input,select,textarea,#nav,.k,.p,th,.bars,.top,.fc,.fk,.fk dt,.fo button,.oc,.fl b,.fl .s,.set label,.lei figcaption,.ap h4,.ap .ori,#jogo summary,#progresso summary,.pg a.act,#play,#ev text{font-family:Georgia,"Times New Roman",serif!important}
main h1{background:linear-gradient(180deg,#fff,#e9d9a0);-webkit-background-clip:text;background-clip:text;color:transparent;letter-spacing:.5px;padding-bottom:.08em}
main h2{color:#f0ece6}
.k{display:table;font-size:11px;font-weight:800;letter-spacing:3px;text-transform:uppercase;padding:4px 14px;border:1px solid rgba(212,175,55,.3);border-radius:99px;background:var(--gd)}
.p,.p.a{border:1px solid rgba(212,175,55,.35);background:var(--gd);color:#d4af37}
/* barra da apostila */
.top{top:52px;background:#0a0b0d;border-bottom:1px solid rgba(255,255,255,.07)}
.top button{border:1px solid rgba(212,175,55,.35);background:var(--gd);color:#d4af37;border-radius:99px;font-weight:700;font-size:14px}
.top button:hover{border-color:#d4af37}
.top input{background:#16181d;border:1px solid var(--line);border-radius:11px;padding:0 14px}
/* menu de tópicos */
#nav{top:112px;height:calc(100vh - 112px);background:#0d0f14;scrollbar-width:thin;scrollbar-color:#2a2f3a transparent}
#nav a[aria-current]{background:var(--gd);color:#d4af37;box-shadow:inset 3px 0 #d4af37}
#nav a.done[aria-current]::after{color:var(--ok)}
#nav a[aria-current] .pb{background:var(--line)}#nav a[aria-current] .pb i{background:var(--ok)}
/* cartões */
.hero{background:none;border-bottom:1px solid var(--line)}
.bars i{background:linear-gradient(90deg,#b8962e,#d4af37);border-radius:99px}
.pg,.qs,.fc,.lei,.mais{background:var(--card);border:1px solid var(--line);border-radius:14px}
.fk{background:#0f1115;border:1px solid var(--line);border-radius:14px}
.oc{background:#d4af37;color:#0f1117}
textarea,select{background:#16181d;border:1px solid var(--line);border-radius:11px}
article img{background:#fff;border-radius:10px}
/* botões */
.b button,.redo,.act,.fo button{background:rgba(255,255,255,.05);border:1px solid var(--line);border-radius:11px;color:var(--ink)}
.b button:hover,.redo:hover,.act:hover:enabled,a.act:hover,.fo button:hover:enabled{border-color:rgba(212,175,55,.6);background:var(--gd)}
.act.go,.end .act.go,.pg a.act.go{background:#d4af37;border-color:#d4af37;color:#0f1117;font-weight:700}
.act.go:hover:enabled,.end a.act.go:hover{background:#e9c95a}
.act:disabled{opacity:.45}
.b .ok,.fo .ok,.fo .ok:disabled,.fg .a{border-color:var(--ok);color:var(--ok);background:rgba(52,211,153,.1)}
.b .no,.fo .no,.fo .no:disabled,.fg .e{border-color:var(--no);color:var(--no);background:rgba(248,113,113,.1)}
/* jogo */
#play h2{color:#f0ece6}#play .big{color:#d4af37}#play .tb i{background:#d4af37}
#play .hd button,#play .go2{border:1px solid rgba(212,175,55,.45);border-radius:11px;color:#d4af37}
#play .fb .go2,#play .go2.m{background:#d4af37;border-color:#d4af37;color:#0f1117}
#play .an button:nth-child(n){background:#16181d;color:#e5e7eb;border:1px solid var(--line);border-radius:14px}
#play .an button:hover:enabled{border-color:#d4af37;background:#1d1a10}
#play .an b{background:var(--gd);border:1px solid rgba(212,175,55,.4);color:#d4af37}
#play .an button.ok:nth-child(n){background:#10291f;border-color:var(--ok);box-shadow:none}
#play .an button.no:nth-child(n){background:#2d1618;border-color:var(--no);box-shadow:none}
@media(max-width:900px){#nav{inset:112px 0 0;height:auto}}
@media(max-width:600px){.top button{padding:0 12px}}
@media print{.atlas-nav,.top,#sidebar{display:none!important}}
'''

# 1) head
rep('<title>Apostila CACD completa</title>', '<title>Apostila CACD — Atlas Diplomático</title>\n' + _ns['ATLAS_HEAD'])
h = re.sub(r'<meta name="claude:search"[^>]*>\n', '', h, count=1)

h, n = re.subn(r'<link rel="stylesheet" href="https://fonts.googleapis[^>]*>\n', '', h)
assert n == 1, n

# 2) o <nav> da apostila vira <div>: o CSS e os seletores "nav" pegariam a nav do Atlas
i = h.index('</style></head>')
css, rest = h[:i], h[i:]
css = re.sub(r'(?<![\w.#-])nav(?=[\s{.:])', '#nav', css).replace('#3d0a18', '#0f1115')
css = re.sub(r'"Libre Franklin"(,system-ui)?(,sans-serif)?|Literata,Georgia,serif', 'Georgia,"Times New Roman",serif', css)
h = css + THEME + _ns['NAV_CSS'] + _ns['sidebar_css']() + rest
rep('<nav id="nav" aria-label', '<div id="nav" role="navigation" aria-label')
a = h.index('<div id="nav"')
b = h.index('</nav>', a)
h = h[:b] + '</div>' + h[b + 6:]
assert '<nav' not in h and '</nav>' not in h
h, n = re.subn(r"\$\$\('nav ", "$$('#nav ", h)
assert n == 6, n
rep('</head><body>\n', '</head><body>\n' + _ns['nav']('/' + OUT))

# 3) posições: a nav do Atlas ocupa 52px acima da barra da apostila
rep('r.top>=60&&', 'r.top>=112&&')
rep('if(y.top<64||y.bottom', 'if(y.top<116||y.bottom')

# 4) progresso na conta
rep("<script>\n{\nconst $=", "<script>\n(async()=>{await DB.requireAuth();const __st=await ProgressSync.load('cacd-v1','__apostila_cacd__');\nconst $=")
rep("try{S=Object.assign(S,JSON.parse(localStorage.getItem(K)||'{}'))}catch(e){}", "if(__st)S=Object.assign(S,__st);")
rep("const save=()=>{try{localStorage.setItem(K,JSON.stringify(S))}catch(e){}};", "const save=()=>ProgressSync.save(K,'__apostila_cacd__',S);")
# só salva ao sair se houver texto pendente: uma aba velha não pode passar por cima do progresso de outro aparelho
rep("clearTimeout(ot);ot=setTimeout(()=>{save();upd()},300)});addEventListener('pagehide',save);",
    "clearTimeout(ot);ot=setTimeout(()=>{ot=0;save();upd()},300)});"
    "const jaSalva=()=>{if(ot){clearTimeout(ot);ot=0;save();ProgressSync.flush('__apostila_cacd__')}};"
    "addEventListener('pagehide',jaSalva);document.addEventListener('visibilitychange',()=>{if(document.hidden)jaSalva()});")
rep("route();\n}\n</script></body></html>", "route();\n})();\n</script>\n" + _ns['PROFILE'] + "</body></html>")

# 5) simulado da apostila: respostas, correção e notas ficam salvas
rep('<div id="so"></div>', '<div id="sh"></div><div id="so"></div>')
rep("l.dataset.r=l.dataset.r===b.dataset.r?'':b.dataset.r;$$",
    "l.dataset.r=l.dataset.r===b.dataset.r?'':b.dataset.r;if(S.sm){l.dataset.r?S.sm.r[l.dataset.id]=l.dataset.r:delete S.sm.r[l.dataset.id];save()}$$")
rep("P=P.slice(0,+$('#sn').value);\n", "P=P.slice(0,+$('#sn').value);\nS.sm={q:P.map(l=>l.id),r:{},f:0};save();monta(P)};\nconst monta=P=>{\n")
rep("return`<li data-g=\"${l.dataset.g}\"><p class=\"s\">", "return`<li data-g=\"${l.dataset.g}\" data-id=\"${l.id}\"><p class=\"s\">")
rep("$('#sc').onclick=()=>{const L=", "const corrige=()=>{const L=")
rep("em branco.`;$('#sc').hidden=true}};",
    "em branco.`;$('#sc').hidden=true;return{o:ok,e:no,n:L.length}};\n"
    "$('#sc').onclick=()=>{const x=corrige();S.sm.f=1;S.h.push({k:'s',...x,t:Date.now()});S.h=S.h.slice(-3000);save();notas()};\n"
    "$$('#so li[data-g]').forEach(l=>{const r=S.sm.r[l.dataset.id];if(!r)return;l.dataset.r=r;$$('.b button',l).forEach(x=>{const y=x.dataset.r===r;x.style.boxShadow=y?'inset 0 0 0 2px':'';x.setAttribute('aria-pressed',y)})});if(S.sm.f)corrige()};\n"
    "const notas=()=>{const H=S.h.filter(x=>x.k==='s').slice(-10).reverse();$('#sh').innerHTML=H.length?`<details><summary>Seus últimos simulados</summary><ul>${H.map(x=>`<li>${new Date(x.t).toLocaleDateString('pt-BR')}: nota ${(x.o-x.e*.25).toLocaleString('pt-BR')} de ${x.n} (${x.o} certas, ${x.e} erradas, ${x.n-x.o-x.e} em branco)</li>`).join('')}</ul></details>`:''};notas();\n"
    "if(S.sm){const P=S.sm.q.map(i=>document.getElementById(i)).filter(Boolean);if(P.length)monta(P)}")

# 6) textos que diziam que o progresso era local
rep('O navegador guarda suas respostas só neste aparelho.', 'Suas respostas ficam salvas na sua conta do Atlas.')
h, n = re.subn(r'O progresso fica guardado só neste [^<]*', 'O progresso fica salvo na sua conta do Atlas.', h)
assert n == 1, n
assert 'localStorage' not in h

open(os.path.join(ROOT, OUT), 'w', encoding='utf-8', newline='\n').write(h)
print('ok', OUT, len(h))
