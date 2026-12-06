// ScamShield scanner: a custom Streamlit component. All user text is written with textContent, never innerHTML.
const SAMPLES = {
  scam: {
    title: 'Data Entry Clerk - Work From Home',
    company_profile: '',
    description: 'Earn $5000 weekly from home. No experience needed. Send your bank details and a small registration fee by wire transfer to start immediately. Easy money.',
    requirements: 'No experience required. Must have internet.',
    benefits: 'Unlimited income, daily cash payments',
  },
  real: {
    title: 'Senior Software Engineer',
    company_profile: 'We are a software company building analytics tools for hospitals.',
    description: 'Design and maintain Python services, review code and mentor junior engineers as part of an agile team.',
    requirements: '5 years of Python, SQL, Git. Degree in computer science or equivalent.',
    benefits: 'Health insurance, paid time off, retirement plan',
  },
};
const FIELDS = [['title', 'Job title'], ['company_profile', 'Company profile'], ['description', 'Job description'],
  ['requirements', 'Requirements'], ['benefits', 'Benefits']];
const STEPS = ['Reading the posting', 'Weighing 20,000 terms', 'Scoring with Logistic Regression'];
const MIN_SCAN_MS = 1500;
const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

// A cleaned term like "work home" also matches "work from home" in the original text.
const termRegex = term => new RegExp('\\b' + term.split(' ').map(esc).join('\\W+(?:\\w+\\W+){0,2}?') + '\\b', 'gi');

function markUp(text, raised, lowered) {
  const spans = [];
  for (const [kind, terms] of [['up', raised], ['down', lowered]])
    for (const term of terms) for (const m of text.matchAll(termRegex(term))) spans.push([m.index, m.index + m[0].length, kind]);
  spans.sort((a, b) => a[0] - b[0]);
  const frag = document.createDocumentFragment();
  let pos = 0, i = 0;
  for (const [start, end, kind] of spans) {
    if (start < pos) continue;
    frag.append(document.createTextNode(text.slice(pos, start)));
    const mark = document.createElement('mark');
    mark.className = kind; mark.textContent = text.slice(start, end); mark.style.setProperty('--i', i++);
    frag.append(mark); pos = end;
  }
  frag.append(document.createTextNode(text.slice(pos)));
  return frag;
}

function build(root, app) {
  const $ = s => app.querySelector(s);
  const doc = $('.doc');
  const inputs = Object.fromEntries(FIELDS.map(([name]) => [name, app.querySelector(`[name="${name}"]`)]));
  const values = () => Object.fromEntries(FIELDS.map(([name]) => [name, inputs[name].value]));

  function scan() {
    const fields = values();
    if (!Object.values(fields).some(v => v.trim())) {
      $('.hint').textContent = 'Fill in at least one field, then scan.';
      inputs.title.focus();
      return;
    }
    $('.hint').textContent = '';
    app.__pending = { id: Date.now(), started: performance.now(), fields };
    doc.style.setProperty('--h', doc.offsetHeight + 'px');
    app.classList.add('scanning');
    app.dataset.state = 'busy';
    let step = 0;
    $('.step').textContent = STEPS[0];
    clearInterval(app.__ticker);
    app.__ticker = setInterval(() => { $('.step').textContent = STEPS[++step % STEPS.length]; }, 520);
    if (innerWidth < 900) $('.panel').scrollIntoView({ behavior: still() ? 'auto' : 'smooth', block: 'start' });
    app.__send('scan', { id: app.__pending.id, ...fields });
  }

  app.querySelectorAll('[data-sample]').forEach(b => b.addEventListener('click', () => {
    const sample = SAMPLES[b.dataset.sample];
    for (const [name] of FIELDS) inputs[name].value = sample[name];
    scan();
  }));
  $('.go').addEventListener('click', scan);
  app.addEventListener('keydown', e => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) scan(); });
  $('[data-act="edit"]').addEventListener('click', () => { doc.dataset.mode = 'edit'; $('.stamp').className = 'stamp'; inputs.title.focus(); });
  $('[data-act="new"]').addEventListener('click', () => {
    for (const [name] of FIELDS) inputs[name].value = '';
    doc.dataset.mode = 'edit'; $('.stamp').className = 'stamp'; app.dataset.state = 'idle';
    doc.scrollIntoView({ behavior: still() ? 'auto' : 'smooth', block: 'start' });
    inputs.title.focus();
  });
}

function finish(app, result) {
  const $ = s => app.querySelector(s);
  const { fields } = app.__pending;
  app.__pending = null;
  clearInterval(app.__ticker);
  app.classList.remove('scanning');

  const unclear = result.label === 'Unclear';
  const bad = result.label === 'Fraudulent';
  const pct = unclear ? 0 : result.fraud_probability * 100;
  const tone = unclear ? '#9aa3c7' : bad ? 'var(--flare)' : 'var(--lime)';
  const done = $('.done');
  done.style.setProperty('--tone', tone);
  $('.verdict').style.setProperty('--tone', tone);
  $('.verdict').textContent = unclear ? 'Cannot judge this text' : bad ? 'Likely fraudulent' : 'Looks real';
  $('.advice').textContent = unclear
    ? 'No words the model knows were found. It reads English job text only. Paste the posting in English.'
    : bad
    ? 'Do not send money or personal details. Verify the employer through its official website.'
    : 'No strong scam pattern found. Still verify the employer before sharing details.';
  $('.conf').textContent = unclear ? 'No verdict given.' : `ScamShield is ${(result.confidence * 100).toFixed(1)}% confident in this verdict.`;

  for (const [cls, terms] of [['up', result.raised], ['down', result.lowered]]) {
    const box = $(`.chips.${cls}`);
    box.replaceChildren(...terms.map((t, i) => {
      const c = document.createElement('span'); c.className = 'chip'; c.textContent = t; c.style.setProperty('--i', i); return c;
    }));
    if (!terms.length) { const n = document.createElement('span'); n.className = 'none'; n.textContent = 'None found.'; box.append(n); }
  }

  const list = $('.marked');
  list.replaceChildren();
  for (const [name, label] of FIELDS) {
    if (!fields[name].trim()) continue;
    const dt = document.createElement('dt'); dt.textContent = label;
    const dd = document.createElement('dd'); if (name === 'title') dd.className = 'title';
    dd.append(markUp(fields[name], result.raised, result.lowered));
    list.append(dt, dd);
  }
  const stamp = $('.stamp');
  stamp.textContent = unclear ? 'UNCLEAR' : bad ? 'FLAGGED' : 'CLEARED';
  stamp.className = `stamp on ${unclear ? 'unclear' : bad ? 'bad' : 'good'}`;
  $('.doc').dataset.mode = 'read';
  app.dataset.state = 'done';

  const arc = $('.arc'), num = $('.pct');
  arc.style.strokeDashoffset = 100;
  requestAnimationFrame(() => requestAnimationFrame(() => { arc.style.strokeDashoffset = 100 - pct; }));
  if (unclear) { num.textContent = '--'; return; }
  if (still()) { num.textContent = pct.toFixed(1); return; }
  const t0 = performance.now();
  const tick = now => {
    const k = Math.min(1, (now - t0) / 1100), eased = 1 - Math.pow(1 - k, 4);
    num.textContent = (pct * eased).toFixed(1);
    if (k < 1) requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}

export default function (component) {
  const { data, setTriggerValue, parentElement } = component;
  let app = parentElement.querySelector('.app');
  if (!app.__built) { app.__built = true; app.dataset.state = 'idle'; build(parentElement, app); }
  app.__send = setTriggerValue;

  const stats = data && data.stats;
  if (stats && !app.__stats) {
    app.__stats = true;
    const n = x => x.toLocaleString('en-US');
    app.querySelector('.tested').textContent = `Tested on ${n(stats.tn + stats.fp + stats.fn + stats.tp)} postings it never saw`;
    app.querySelector('.caught').textContent = `${stats.tp} of ${stats.tp + stats.fn}`;
    app.querySelector('.false').textContent = `${stats.fp} of ${n(stats.tn + stats.fp)}`;
  }

  const result = data && data.result;
  const pending = app.__pending;
  if (result && pending && result.id === pending.id) {
    const wait = still() ? 0 : Math.max(0, MIN_SCAN_MS - (performance.now() - pending.started));
    setTimeout(() => finish(app, result), wait);
  }
}
