// Leitura em voz alta para páginas avulsas (Diagnóstico CACD etc.).
// Usa a MESMA configuração de Simulados (localStorage 'tts_config'): velocidade, tom, idioma e voz.
// Textos em inglês são detectados e lidos com voz inglesa; o resto usa o idioma/voz do painel.
(function () {
  const OK = 'speechSynthesis' in window;
  const DEF = { rate: 1, pitch: 1, voiceName: '', lang: 'pt-BR', loopMinutes: 5, enVoiceName: '' };
  const load = () => { try { return { ...DEF, ...JSON.parse(localStorage.getItem('tts_config') || '{}') }; } catch { return { ...DEF }; } };
  const store = c => localStorage.setItem('tts_config', JSON.stringify(c));
  const LANGS = [['pt-BR', 'Português'], ['en-US', 'Inglês'], ['es-ES', 'Espanhol'], ['de-DE', 'Alemão'], ['ru-RU', 'Russo'], ['fr-FR', 'Francês']];

  function isEnglish(t) {
    const s = ' ' + String(t).toLowerCase() + ' ';
    const en = (s.match(/\b(the|and|of|to|is|that|was|with|which|are|it|be|for)\b/g) || []).length;
    const pt = (s.match(/\b(que|não|os|as|das|dos|para|uma|com|é|são|pela|pelo|em|da|do)\b/g) || []).length;
    return en > pt * 1.2 && en >= 2;
  }
  function pickVoice(voices, lang) {
    const p = lang.slice(0, 2).toLowerCase();
    const same = voices.filter(v => v.lang && v.lang.replace('_', '-').toLowerCase().startsWith(p));
    return same.find(v => /microsoft/i.test(v.name) && /natural|online/i.test(v.name))
      || same.find(v => /microsoft/i.test(v.name))
      || same.find(v => v.lang.replace('_', '-') === lang) || same[0] || null;
  }

  let curBtn = null;
  function resetBtn() { if (curBtn) { curBtn.textContent = '🔊'; curBtn.classList.remove('tts-on'); curBtn = null; } }
  function stop() { if (OK) speechSynthesis.cancel(); resetBtn(); }

  function speak(text, btn, forceLang) {
    if (!OK || !text) return;
    if (btn && btn === curBtn) { stop(); return; } // clicar de novo para
    stop();
    const cfg = load();
    const en = forceLang ? forceLang.startsWith('en') : isEnglish(text);
    const lang = en ? 'en-US' : cfg.lang;
    const u = new SpeechSynthesisUtterance(String(text).replace(/\s+/g, ' ').trim());
    u.lang = lang; u.rate = cfg.rate; u.pitch = cfg.pitch;
    if (btn) { curBtn = btn; btn.textContent = '⏹'; btn.classList.add('tts-on'); }
    u.onend = u.onerror = () => { if (curBtn === btn) resetBtn(); };
    const go = () => {
      const vs = speechSynthesis.getVoices();
      const wanted = en ? (cfg.lang.startsWith('en') ? cfg.voiceName : cfg.enVoiceName) : cfg.voiceName;
      const v = (wanted && vs.find(x => x.name === wanted)) || pickVoice(vs, lang);
      if (v) u.voice = v;
      speechSynthesis.resume();
      speechSynthesis.speak(u);
    };
    if (speechSynthesis.getVoices().length) setTimeout(go, 60);
    else { let d = false; const once = () => { if (!d) { d = true; go(); } }; speechSynthesis.addEventListener('voiceschanged', once, { once: true }); setTimeout(once, 700); }
  }

  function css() {
    const st = document.createElement('style');
    st.textContent = `
.tts-btn{min-height:32px!important;padding:2px 10px!important;font-size:15px!important;border-radius:16px!important;line-height:1}
.tts-btn.tts-on{background:var(--hi,#d4af37)!important;color:#0f1115!important;border-color:var(--hi,#d4af37)!important}
.tts-nav{background:none;border:1px solid rgba(255,255,255,.12);color:#bbb;font-size:12px;font-weight:600;min-height:28px;padding:3px 10px;border-radius:20px;cursor:pointer;flex-shrink:0;margin-left:6px}
.tts-nav:hover{color:#d4af37;border-color:rgba(212,175,55,.4)}
#ttsPop{position:fixed;top:60px;right:16px;z-index:300;width:min(380px,calc(100vw - 32px));background:#171a21;border:1px solid #2a2f3a;border-radius:14px;padding:16px 20px;box-shadow:0 10px 40px rgba(0,0,0,.5);font:14px Inter,system-ui,sans-serif;color:#e5e7eb}
#ttsPop[hidden]{display:none}
#ttsPop h4{margin:0 0 4px;font-size:15px}
#ttsPop .r{margin-top:14px}
#ttsPop .r label{display:flex;justify-content:space-between;font-size:12px;color:#9ca3af;margin-bottom:6px}
#ttsPop input[type=range]{width:100%;min-height:auto;padding:0}
#ttsPop select{width:100%;min-height:38px;font-size:13px;padding:6px 10px}
#ttsPop .x{position:absolute;top:8px;right:10px;min-height:auto;border:0;background:none;color:#9ca3af;font-size:18px;padding:4px}`;
    document.head.appendChild(st);
  }

  function panel() {
    const cfg = load();
    const el = document.createElement('div');
    el.id = 'ttsPop'; el.hidden = true;
    el.innerHTML = `<button class="x" aria-label="Fechar">×</button><h4>🔊 Configurar leitura em voz alta</h4>
      <div style="font-size:12px;color:#9ca3af">Mesma configuração de Simulados. Textos em inglês usam a voz inglesa.</div>
      <div class="r"><label><span>Velocidade</span><span id="ttsRV"></span></label><input type="range" id="ttsR" min="0.5" max="10" step="0.1"></div>
      <div class="r"><label><span>Tom</span><span id="ttsPV"></span></label><input type="range" id="ttsP" min="0" max="2" step="0.1"></div>
      <div class="r"><label><span>Idioma de leitura</span></label><select id="ttsL">${LANGS.map(([v, n]) => `<option value="${v}">${n}</option>`).join('')}</select></div>
      <div class="r"><label><span>Voz</span></label><select id="ttsV"></select></div>
      <div class="r"><label><span>Voz para textos em inglês</span></label><select id="ttsVE"></select></div>
      <div class="r" style="display:flex;gap:8px"><button id="ttsTest" style="min-height:34px;font-size:13px">▶ Testar</button><button id="ttsStop" style="min-height:34px;font-size:13px">⏹ Parar</button></div>`;
    document.body.appendChild(el);
    const $ = id => el.querySelector('#' + id);
    $('ttsR').value = cfg.rate; $('ttsP').value = cfg.pitch; $('ttsL').value = cfg.lang;
    $('ttsRV').textContent = cfg.rate + 'x'; $('ttsPV').textContent = cfg.pitch + 'x';
    const fill = () => {
      const c = load(), vs = speechSynthesis.getVoices();
      const opts = (pre, sel) => { const l = vs.filter(v => v.lang && v.lang.startsWith(pre));
        return { html: '<option value="">Padrão do navegador</option>' + l.map(v => `<option value="${v.name.replace(/"/g, '&quot;')}">${v.name} (${v.lang})</option>`).join(''), ok: sel && l.some(v => v.name === sel) }; };
      const a = opts(c.lang.slice(0, 2), c.voiceName); $('ttsV').innerHTML = a.html; $('ttsV').value = a.ok ? c.voiceName : '';
      const b = opts('en', c.enVoiceName); $('ttsVE').innerHTML = b.html; $('ttsVE').value = b.ok ? c.enVoiceName : '';
    };
    fill(); speechSynthesis.addEventListener('voiceschanged', fill);
    const upd = f => { const c = load(); f(c); store(c); };
    $('ttsR').oninput = () => upd(c => { c.rate = parseFloat($('ttsR').value); $('ttsRV').textContent = c.rate + 'x'; });
    $('ttsP').oninput = () => upd(c => { c.pitch = parseFloat($('ttsP').value); $('ttsPV').textContent = c.pitch + 'x'; });
    $('ttsL').onchange = () => { upd(c => { c.lang = $('ttsL').value; c.voiceName = ''; }); fill(); };
    $('ttsV').onchange = () => upd(c => { c.voiceName = $('ttsV').value; });
    $('ttsVE').onchange = () => upd(c => { c.enVoiceName = $('ttsVE').value; });
    $('ttsTest').onclick = () => speak(load().lang.startsWith('en') ? 'This is how the reading voice sounds.' : 'Assim soa a voz de leitura.', null, load().lang);
    $('ttsStop').onclick = stop;
    el.querySelector('.x').onclick = () => { el.hidden = true; };
    return el;
  }

  function init() {
    if (!OK) return;
    css();
    const pop = panel();
    const nav = document.querySelector('nav');
    if (nav) {
      const b = document.createElement('button');
      b.className = 'tts-nav'; b.textContent = '🔊 Voz'; b.title = 'Configurar leitura em voz alta';
      b.onclick = () => { pop.hidden = !pop.hidden; };
      const sp = nav.querySelector('.nav-spacer');
      sp ? sp.after(b) : nav.appendChild(b);
    }
    speechSynthesis.getVoices();
    window.addEventListener('beforeunload', () => speechSynthesis.cancel());
  }

  window.AtlasTTS = { speak, stop, isEnglish, supported: OK };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
