const Groq = require('groq-sdk');
const { groqCreate } = require('./_lib/groq-client');

const CORRECTION_RULES = `Regras para lidar com o gabarito:
- Se o gabarito for CERTO: apenas reafirme a assertiva como está, sem inventar ressalvas.
- Se o gabarito for ERRADO e vier uma justificativa do CSV: essa justificativa é a fonte da verdade
  sobre qual detalhe da assertiva está errado. Corrija SOMENTE esse detalhe, mantendo o resto do
  enunciado como verdadeiro.
- Se o gabarito for ERRADO e NÃO vier justificativa: você não sabe qual detalhe específico está
  errado. NUNCA negue a existência do evento, missão, tratado, pessoa ou instituição citado na
  assertiva — eles normalmente existem de fato, o erro costuma estar em outro detalhe (data,
  motivo, consequência, atores envolvidos). Nesse caso, diga que a assertiva é falsa e oriente o
  candidato a conferir a fonte primária, em vez de inventar qual é o erro.`;

const SYSTEM_PROMPT = `Você é professor especializado no CACD (Concurso de Admissão à Carreira Diplomática).
A partir de uma questão de CERTO/ERRADO que o candidato errou, gere um flashcard didático e uma explicação falada.
front = conceito principal da questão (nome do tema, máx 80 chars).
back = explicação clara e objetiva do que é correto e por quê (2-3 frases, sem rodeios).
explanation = explicação em áudio (será lida por TTS) de por que a resposta correta é CERTO ou ERRADO,
falada, clara, objetiva, 2-4 frases, sem markdown, sem listas, texto corrido.
${CORRECTION_RULES}
Responda APENAS em JSON válido, sem markdown, sem texto extra:
{"front":"...","back":"...","explanation":"..."}`;

const SUMMARY_SYSTEM_PROMPT = `Você é professor especializado no CACD (Concurso de Admissão à Carreira Diplomática).
A partir de uma lista de questões de CERTO/ERRADO que o candidato errou, gere um resumo em bullet points,
bem sucinto, cobrindo os pontos-chave que o candidato precisa revisar.
Cada bullet point deve ser uma frase curta e objetiva (máx 1-2 linhas), afirmando o conceito correto
(não repita a questão, vá direto ao ponto que precisa ser corrigido/entendido).
NUNCA termine o bullet com "(certo)", "(errado)", "(CERTO)", "(ERRADO)" ou qualquer indicação do
gabarito da questão original — isso confunde o candidato. Escreva a afirmação já como o fato correto,
sem rótulos de certo/errado.
${CORRECTION_RULES}
Agrupe por tema quando fizer sentido. Não use markdown além do "-" no início de cada bullet.
Responda APENAS em JSON válido, sem markdown, sem texto extra:
{"bullets":["...", "..."]}`;

async function handleFlashcard(req, res, groq) {
  const { question, correct_answer, justification, subject_label, section } = req.body || {};
  if (!question) return res.status(400).json({ error: 'question é obrigatório' });

  const userContent = [
    subject_label ? `Matéria: ${subject_label}` : null,
    section ? `Tópico: ${section}` : null,
    `Questão: ${question}`,
    `Resposta correta (gabarito): ${correct_answer || ''}`,
    justification ? `Justificativa do gabarito (fonte da verdade sobre o que está errado): ${justification}` : null,
  ].filter(Boolean).join('\n');

  const completion = await groq.chat.completions.create({
    model: 'openai/gpt-oss-120b',
    response_format: { type: 'json_object' },
    reasoning_effort: 'medium',
    messages: [
      { role: 'system', content: SYSTEM_PROMPT },
      { role: 'user', content: userContent },
    ],
    temperature: 0.2,
    max_tokens: 600,
  });

  const raw = completion.choices[0]?.message?.content;
  if (!raw) return res.status(502).json({ error: 'Resposta vazia do modelo' });

  let parsed;
  try { parsed = JSON.parse(raw); }
  catch { return res.status(502).json({ error: 'Resposta inválida do modelo' }); }

  return res.status(200).json({
    front: String(parsed.front || '').trim().slice(0, 120),
    back: String(parsed.back || '').trim().slice(0, 600),
    explanation: String(parsed.explanation || '').trim().slice(0, 800),
  });
}

async function handleSummary(req, res, groq) {
  const { items } = req.body || {};
  if (!Array.isArray(items) || !items.length) return res.status(400).json({ error: 'items é obrigatório' });

  const userContent = items.slice(0, 150).map((it, i) =>
    [
      `${i + 1}. Questão: ${it.question || ''}`,
      it.subject_label ? `Matéria: ${it.subject_label}` : null,
      `Resposta correta (gabarito): ${it.correct_answer || ''}`,
      it.justification ? `Justificativa do gabarito: ${it.justification}` : null,
    ].filter(Boolean).join(' | ')
  ).join('\n');

  const completion = await groq.chat.completions.create({
    model: 'openai/gpt-oss-120b',
    response_format: { type: 'json_object' },
    reasoning_effort: 'medium',
    messages: [
      { role: 'system', content: SUMMARY_SYSTEM_PROMPT },
      { role: 'user', content: userContent },
    ],
    temperature: 0.2,
    max_tokens: 4000,
  });

  const raw = completion.choices[0]?.message?.content;
  if (!raw) return res.status(502).json({ error: 'Resposta vazia do modelo' });

  let parsed;
  try { parsed = JSON.parse(raw); }
  catch { return res.status(502).json({ error: 'Resposta inválida do modelo' }); }

  const bullets = Array.isArray(parsed.bullets)
    ? parsed.bullets
        .map(b => String(b || '')
          .replace(/\s*\((?:certo|errado)\)\.?\s*$/i, '.')
          .trim())
        .filter(Boolean)
        .slice(0, 150)
    : [];

  return res.status(200).json({ bullets: bullets.slice(0, 150) });
}

async function handleVocabText(req, res, groq) {
  const { words, language } = req.body || {};
  if (!Array.isArray(words) || !words.length) return res.status(400).json({ error: 'words é obrigatório' });
  const lang = language === 'es' ? 'espanhol' : 'inglês';
  const list = words.slice(0, 60).map(w => `- ${w.word} (= ${w.meaning})`).join('\n');

  const completion = await groq.chat.completions.create({
    model: 'openai/gpt-oss-120b',
    response_format: { type: 'json_object' },
    reasoning_effort: 'low',
    messages: [
      { role: 'system', content: `Você é professor de ${lang} para candidatos ao CACD (carreira diplomática).
Escreva um texto curto em ${lang} (150-300 palavras), no estilo de artigo de política internacional
(diplomacia, organismos internacionais, geopolítica, comércio), usando NATURALMENTE TODAS as palavras da lista.
Envolva cada palavra da lista com **asteriscos duplos** no texto. Depois, uma tradução fiel em português.
Responda APENAS em JSON válido: {"title":"...","text":"...","translation":"..."}` },
      { role: 'user', content: `Palavras que o candidato errou:\n${list}` },
    ],
    temperature: 0.6,
    max_tokens: 3000,
  });

  const raw = completion.choices[0]?.message?.content;
  if (!raw) return res.status(502).json({ error: 'Resposta vazia do modelo' });
  let parsed;
  try { parsed = JSON.parse(raw); }
  catch { return res.status(502).json({ error: 'Resposta inválida do modelo' }); }
  return res.status(200).json({
    title: String(parsed.title || ''), text: String(parsed.text || ''), translation: String(parsed.translation || '')
  });
}

const DISC_SYSTEM_PROMPT = `Você é professor do CACD (Concurso de Admissão à Carreira Diplomática) e corrige erros de um candidato.
Você recebe assertivas de CERTO/ERRADO (estilo Cebraspe) que o candidato ERROU, com o gabarito e, às vezes, a justificativa.
Para CADA assertiva, escreva uma MINI DISCURSIVA que explique o erro:
- "tema": o assunto em poucas palavras (máx. 60 caracteres).
- "pergunta": uma pergunta discursiva curta, estilo 2ª fase do CACD, cuja resposta obrigue a dominar exatamente o ponto que a assertiva cobra.
- "resposta": resposta-modelo em texto corrido, 5 a 8 linhas, linguagem técnica e precisa, que explique o conteúdo correto e deixe claro por que a assertiva é CERTA ou ERRADA. Cite dispositivo legal, autor, tratado, data ou jurisprudência quando for pertinente e você tiver segurança.
- "pegadinha": 1 frase dizendo qual detalhe da assertiva provavelmente induziu ao erro.
${CORRECTION_RULES}
Mantenha a mesma ordem e o mesmo "id" recebidos. Não invente fatos; se não tiver certeza de um detalhe, não o cite.
Responda APENAS em JSON válido, sem markdown:
{"discursivas":[{"id":1,"tema":"...","pergunta":"...","resposta":"...","pegadinha":"..."}]}`;

async function handleDiscursivasErros(req, res, groq) {
  const { items } = req.body || {};
  if (!Array.isArray(items) || !items.length) return res.status(400).json({ error: 'items é obrigatório' });
  const batch = items.slice(0, 15);
  const userContent = batch.map((it, i) => [
    `id ${i + 1}. Assertiva: ${String(it.question || '').slice(0, 1500)}`,
    it.subject_label ? `Matéria: ${it.subject_label}` : null,
    `Gabarito: ${it.correct_answer || ''}`,
    it.justification ? `Justificativa do gabarito: ${String(it.justification).slice(0, 1200)}` : null,
  ].filter(Boolean).join(' | ')).join('\n');

  // Plano grátis: 8K tokens/min contando entrada + max_tokens; ~350 tokens por discursiva.
  // groqCreate passa para a próxima chave (GROQ_API_KEY_2..4) em 429.
  const completion = await groqCreate({
    model: 'openai/gpt-oss-120b',
    response_format: { type: 'json_object' },
    reasoning_effort: 'low',
    messages: [
      { role: 'system', content: DISC_SYSTEM_PROMPT },
      { role: 'user', content: userContent },
    ],
    temperature: 0.3,
    max_tokens: Math.min(6000, 400 * batch.length + 700),
  });

  const raw = completion.choices[0]?.message?.content;
  if (!raw) return res.status(502).json({ error: 'Resposta vazia do modelo' });
  let parsed;
  try { parsed = JSON.parse(raw); }
  catch { return res.status(502).json({ error: 'Resposta inválida do modelo' }); }
  const list = Array.isArray(parsed.discursivas) ? parsed.discursivas : [];
  const out = list.map((d, i) => ({
    id: Number(d.id) || i + 1,
    tema: String(d.tema || '').trim().slice(0, 120),
    pergunta: String(d.pergunta || '').trim().slice(0, 800),
    resposta: String(d.resposta || '').trim().slice(0, 3000),
    pegadinha: String(d.pegadinha || '').trim().slice(0, 400),
  })).filter(d => d.resposta && d.id >= 1 && d.id <= batch.length);
  return res.status(200).json({ discursivas: out });
}

module.exports = async function handler(req, res) {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'POST, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');

  if (req.method === 'OPTIONS') return res.status(204).end();
  if (req.method !== 'POST') return res.status(405).json({ error: 'Método não permitido' });

  const apiKey = process.env.GROQ_API_KEY;
  if (!apiKey) return res.status(500).json({ error: 'GROQ_API_KEY não configurada' });

  try {
    const groq = new Groq({ apiKey });
    if (req.body?.mode === 'summary') return await handleSummary(req, res, groq);
    if (req.body?.mode === 'discursivas_erros') return await handleDiscursivasErros(req, res, groq);
    if (req.body?.mode === 'vocab_text') return await handleVocabText(req, res, groq);
    return await handleFlashcard(req, res, groq);
  } catch (err) {
    return res.status(err?.status || 500).json({ error: err?.message || 'Erro interno' });
  }
};
