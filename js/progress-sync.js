/* progress-sync.js — guarda o progresso de páginas avulsas (Diagnóstico CACD,
   Rumo ao C2) na conta do usuário, numa linha especial de simulado_checkpoints
   (mesmo esquema da fila de estudo: deck_name '__algo__', estado em answers).
   Também mantém cópia no localStorage; vale a versão salva mais recente.
   Requer supabase.js (DB). */
(function () {
  const pending = {};
  const timers = {};
  let statusEl = null;

  function setStatus(txt, cls) {
    statusEl = statusEl || document.getElementById('syncStatus');
    if (!statusEl) return;
    statusEl.textContent = txt;
    statusEl.className = 'sync-status ' + (cls || '');
  }

  function readLocal(lsKey) {
    try {
      const data = JSON.parse(localStorage.getItem(lsKey) || 'null');
      const t = +localStorage.getItem(lsKey + '-t') || 0;
      return data ? { t, data } : null;
    } catch (e) { return null; }
  }

  function writeLocal(lsKey, data, t) {
    try {
      localStorage.setItem(lsKey, JSON.stringify(data));
      localStorage.setItem(lsKey + '-t', String(t));
    } catch (e) {}
  }

  async function push(deck) {
    const p = pending[deck];
    if (!p) return;
    delete pending[deck];
    setStatus('salvando…', 'busy');
    try {
      await DB.saveQueueState(deck, { t: p.t, data: p.data });
      if (!pending[deck]) setStatus('✓ salvo na nuvem', 'ok');
    } catch (e) {
      console.warn('progress-sync: falha ao salvar', e);
      pending[deck] = pending[deck] || p;   // tenta de novo no próximo save
      setStatus('⚠ offline — salvo só neste aparelho', 'err');
      clearTimeout(timers[deck]);
      timers[deck] = setTimeout(() => push(deck), 15000);
    }
  }

  window.ProgressSync = {
    /** Carrega o estado mais recente (nuvem x este navegador). */
    async load(lsKey, deck) {
      const local = readLocal(lsKey);
      let remote = null;
      setStatus('carregando…', 'busy');
      try {
        const c = await DB.getCheckpoint(deck);
        if (c && c.answers && c.answers.data) remote = { t: +c.answers.t || 0, data: c.answers.data };
        setStatus('✓ sincronizado', 'ok');
      } catch (e) {
        console.warn('progress-sync: nuvem indisponível', e);
        setStatus('⚠ offline — usando cópia deste aparelho', 'err');
      }
      let best = remote;
      if (local && (!remote || local.t > remote.t)) {
        best = local;
        pending[deck] = { t: local.t || Date.now(), data: local.data };
        push(deck);                         // sobe o progresso local que a nuvem ainda não tem
      }
      if (best) writeLocal(lsKey, best.data, best.t);
      return best ? best.data : null;
    },

    /** Salva já no navegador e, com pequeno atraso, na nuvem. */
    save(lsKey, deck, data, delay) {
      const t = Date.now();
      writeLocal(lsKey, data, t);
      pending[deck] = { t, data: JSON.parse(JSON.stringify(data)) };
      clearTimeout(timers[deck]);
      timers[deck] = setTimeout(() => push(deck), delay == null ? 1200 : delay);
    },

    /** Envia imediatamente o que estiver pendente. */
    flush(deck) { clearTimeout(timers[deck]); return push(deck); },
  };

  // Ao sair da aba, tenta enviar o que ficou pendente (o localStorage já tem tudo).
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'hidden') Object.keys(pending).forEach(d => ProgressSync.flush(d));
  });
})();
