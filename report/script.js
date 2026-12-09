'use strict';
/* =========================================================
   Zero-Day Malware Detection – Module Demo
   ALL data and processing here is SIMULATED (front-end only).
   Modules (from the PPT): 1. Behavioral Monitoring
                           2. Malware Detection
                           3. Incident Response
   ========================================================= */

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const sleep = ms => new Promise(r => setTimeout(r, ms));

/* ---------- Module definitions (taken from the PPT) ---------- */
const MODULES = [
  {
    id: 'm1',
    name: 'Behavioral Monitoring',
    blurb: 'Continuously monitors endpoints and collects behavioral data to identify unusual activity.',
    purpose: 'Continuously monitor endpoint devices (desktops, laptops and servers) in real time and collect behavioral data so unusual or suspicious activity can be identified.',
    how: [
      'Monitors the endpoint continuously in real time.',
      'Tracks process execution, file modifications, registry changes and network connections.',
      'Compares current behavior with normal behavior patterns to detect anomalies.',
      'Sends the collected behavioral data to the AI-based Malware Detection module.'
    ],
    expected: 'A live stream of endpoint activity, a comparison of current vs. normal behavior with anomalies flagged, and a behavioral data package ready for Module 2.'
  },
  {
    id: 'm2',
    name: 'Malware Detection',
    blurb: 'Preprocesses data, extracts features, and uses AI/ML to classify activity as Normal, Suspicious or Malicious.',
    purpose: 'Analyze the behavioral data using AI and Machine Learning to identify malicious or abnormal behavior, and raise threat alerts.',
    how: [
      'Receives and preprocesses the behavioral data from the monitoring module.',
      'Extracts important features from the collected data.',
      'Uses AI/ML to identify malicious or abnormal behavior.',
      'Classifies system activity as Normal, Suspicious or Malicious.',
      'Generates threat alerts and forwards detected malware information to Incident Response.'
    ],
    expected: 'A classification (Normal / Suspicious / Malicious) with a threat score, and a threat alert forwarded to Module 3 when a threat is found.'
  },
  {
    id: 'm3',
    name: 'Incident Response',
    blurb: 'Automatically isolates the endpoint, stops malicious processes, alerts admins, and records the incident.',
    purpose: 'Automatically contain detected threats, notify administrators, and record the incident so security can be improved.',
    how: [
      'Automatically isolates the infected endpoint to stop malware from spreading.',
      'Terminates malicious processes and quarantines infected files.',
      'Generates real-time alerts and notifications for system administrators.',
      'Records detailed logs of the threat and the response actions.',
      'Creates an incident report to help prevent similar attacks in the future.'
    ],
    expected: 'Each response action completed in order, a timestamped log, and a downloadable incident report.'
  }
];

/* ---------- Sample (simulated) endpoint activity ---------- */
const SCENARIOS = {
  normal: {
    label: 'Normal activity',
    desc: 'Everyday office work (browser, text editor).',
    process: 'none', file: 'none',
    metrics: { processes: 4, fileMods: 8, registry: 1, network: 3, unknownDest: 0, cpu: 24 },
    events: [
      ['process', 'Process started: chrome.exe (signed, parent: explorer.exe)'],
      ['network', 'Connection to 142.250.x.x:443 (known website)'],
      ['file', 'Modified: C:\\Users\\Student\\Documents\\notes.txt'],
      ['process', 'Process started: notepad.exe (signed)'],
      ['file', 'Modified: C:\\Users\\Student\\Documents\\report.docx'],
      ['registry', 'Registry read: HKCU\\Software\\Microsoft\\Notepad'],
      ['network', 'Connection to 13.107.x.x:443 (known update service)'],
      ['file', 'Created: C:\\Users\\Student\\Downloads\\lecture.pdf'],
      ['process', 'Process started: acrobat.exe (signed)'],
      ['network', 'Connection to 172.217.x.x:443 (known website)']
    ]
  },
  suspicious: {
    label: 'Unusual activity',
    desc: 'An unfamiliar helper app behaving oddly.',
    process: 'updater_helper.exe', file: 'C:\\Users\\Public\\helper.tmp',
    metrics: { processes: 7, fileMods: 40, registry: 6, network: 8, unknownDest: 2, cpu: 55 },
    events: [
      ['process', 'Process started: updater_helper.exe (unsigned, parent: explorer.exe)', 1],
      ['file', 'Created: C:\\Users\\Public\\helper.tmp'],
      ['network', 'Connection to 198.51.100.23:8080 (unknown host)', 1],
      ['registry', 'Registry write: HKCU\\...\\Run\\helper (startup entry)', 1],
      ['file', 'Modified 12 files in C:\\Users\\Student\\Documents'],
      ['process', 'Process started: chrome.exe (signed)'],
      ['network', 'Connection to 198.51.100.77:8080 (unknown host)', 1],
      ['file', 'Modified 28 files in C:\\Users\\Student\\Pictures', 1],
      ['registry', 'Registry write: HKCU\\Software\\helper\\config'],
      ['process', 'updater_helper.exe CPU usage rose to 55%', 1]
    ]
  },
  zeroday: {
    label: 'Zero-day malware behavior',
    desc: 'Unknown app exhibiting classic malicious behavior.',
    process: 'invoice_viewer.exe', file: 'C:\\Users\\Public\\payload.dat',
    metrics: { processes: 11, fileMods: 85, registry: 16, network: 16, unknownDest: 4, cpu: 85 },
    events: [
      ['process', 'Process started: invoice_viewer.exe (unsigned, parent: outlook.exe)', 1],
      ['process', 'invoice_viewer.exe spawned powershell.exe (encoded command)', 1],
      ['file', 'Created: C:\\Users\\Public\\payload.dat', 1],
      ['registry', 'Registry write: HKCU\\...\\Run\\winupdater (persistence)', 1],
      ['network', 'Outbound connection to 203.0.113.45:4444 (unknown host)', 1],
      ['file', 'Rapid modification: 85 files changed in 20 seconds', 1],
      ['registry', 'Registry write: security settings changed', 1],
      ['network', 'Outbound connection to 203.0.113.99:8443 (unknown host)', 1],
      ['process', 'Process injection attempt into explorer.exe', 1],
      ['process', 'invoice_viewer.exe CPU usage rose to 85%', 1],
      ['network', 'Large upload to unknown host (data exfiltration pattern)', 1],
      ['registry', 'Registry write: new service created']
    ]
  }
};

/* ---------- Features & simulated "AI model" ---------- */
// base = normal behavior, cap = value treated as fully abnormal, weight = points contributed at cap.
const FEATURES = [
  { key: 'processes',   label: 'Processes spawned',        base: 3,  cap: 12, max: 15,  weight: 15 },
  { key: 'fileMods',    label: 'File modifications',       base: 5,  cap: 100, max: 120, weight: 25 },
  { key: 'registry',    label: 'Registry changes',         base: 1,  cap: 20, max: 25,  weight: 20 },
  { key: 'network',     label: 'Network connections',      base: 2,  cap: 20, max: 25,  weight: 10 },
  { key: 'unknownDest', label: 'Unknown hosts contacted',  base: 0,  cap: 5,  max: 8,   weight: 20 },
  { key: 'cpu',         label: 'CPU usage (%)',            base: 20, cap: 90, max: 100, weight: 10 }
];
const THRESH = { suspicious: 35, malicious: 70 };

function scoreOf(m) {
  let total = 0;
  const parts = FEATURES.map(f => {
    const dev = Math.max(0, Math.min(1, (m[f.key] - f.base) / (f.cap - f.base)));
    const pts = dev * f.weight;
    total += pts;
    return { f, dev, pts };
  });
  return { total: Math.round(total * 10) / 10, parts };
}
const classify = s => (s >= THRESH.malicious ? 'Malicious' : s >= THRESH.suspicious ? 'Suspicious' : 'Normal');

/* ---------- App state ---------- */
const state = {
  endpoint: 'PC',
  scenario: 'zeroday',
  monDone: false,
  data: null,       // output of Module 1
  analysed: false,  // Module 2 run?
  live: null,       // editable feature values in Module 2
  result: null,     // output of Module 2
  response: null,   // output of Module 3
  alertSeq: 0
};
let current = 'm1';
let token = 0; // cancels running animations when the user navigates away

/* ---------- Navigation ---------- */

function go(view) {
  token++;
  current = view;
  $$('.view').forEach(v => v.classList.toggle('active', v.id === 'view-' + view));
  $$('#topnav button').forEach(b => b.classList.toggle('active', b.dataset.view === view));
  if (view === 'm1') render1();
  if (view === 'm2') render2();
  if (view === 'm3') render3();
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function buildShell() {
  // top navigation: Home + modules in PPT order
  const nav = $('#topnav');
  nav.innerHTML = MODULES.map((m, i) => `<button data-view="${m.id}">${i + 1}. ${m.name}</button>`).join('');
  nav.addEventListener('click', e => { const b = e.target.closest('button'); if (b) go(b.dataset.view); });

  // module sections
  const root = $('#modules');
  MODULES.forEach((m, i) => {
    const prev = MODULES[i - 1], next = MODULES[i + 1];
    const sec = document.createElement('section');
    sec.className = 'view';
    sec.id = 'view-' + m.id;
    sec.innerHTML = `
      <div class="mod-head">
        <span class="chip">Module ${i + 1} of ${MODULES.length}</span>
        <h2>Module ${i + 1}: ${m.name}</h2>
      </div>
      <div class="grid-2">
        <article class="card"><h3>Purpose</h3><p>${m.purpose}</p></article>
        <article class="card"><h3>How it works</h3><ol class="how">${m.how.map(h => `<li>${h}</li>`).join('')}</ol></article>
      </div>
      <article class="card">
        <div class="card-title"><h3>Interactive Demonstration</h3><span class="sim">SIMULATED – sample data</span></div>
        <div id="demo-${m.id}"></div>
      </article>
      <article class="card">
        <h3>Expected Output / Result</h3>
        <p class="muted">${m.expected}</p>
        <div id="out-${m.id}"></div>
      </article>
      <div class="module-nav">
        <button class="btn" data-view="${prev ? prev.id : ''}" ${prev ? '' : 'disabled'}>← Previous Module${prev ? ': ' + prev.name : ''}</button>
        <button class="btn primary" data-view="${next ? next.id : ''}" ${next ? '' : 'disabled'}>Next Module${next ? ': ' + next.name : ''} →</button>
      </div>`;
    sec.addEventListener('click', e => {
      const b = e.target.closest('.module-nav button');
      if (b && b.dataset.view) go(b.dataset.view);
    });
    root.appendChild(sec);
  });

  $('#brandHome').addEventListener('click', () => go(MODULES[0].id));
}

/* ---------- Shared helpers ---------- */
function setData(endpoint, key) {
  state.data = {
    endpoint, scenarioKey: key,
    metrics: { ...SCENARIOS[key].metrics },
    collectedAt: new Date().toLocaleTimeString()
  };
  state.live = { ...state.data.metrics };
  state.analysed = false;
  state.result = null;
  state.response = null;
  state.alertId = null;
}
const epIcon = { PC: '🖥️', Laptop: '💻', Server: '🗄️' };

/* =========================================================
   MODULE 1 – BEHAVIORAL MONITORING
   ========================================================= */
function render1() {
  const d = $('#demo-m1');
  d.innerHTML = `
    <div class="demo-grid">
      <div class="panel">
        <h4>1. Choose endpoint device</h4>
        <div class="seg" id="epSeg">
          ${['PC', 'Laptop', 'Server'].map(e => `<button class="seg-btn ${state.endpoint === e ? 'on' : ''}" data-ep="${e}">${epIcon[e]} ${e}</button>`).join('')}
        </div>
        <h4>2. Choose simulated activity</h4>
        <div class="options" id="scList">
          ${Object.entries(SCENARIOS).map(([k, s]) => `
            <label class="opt ${state.scenario === k ? 'on' : ''}">
              <input type="radio" name="sc" value="${k}" ${state.scenario === k ? 'checked' : ''}><b>${s.label}</b>
              <span>${s.desc}</span>
            </label>`).join('')}
        </div>
        <div class="row">
          <button class="btn primary" id="startMon">▶ Start Monitoring</button>
          <button class="btn ghost" id="resetMon">Reset</button>
        </div>
      </div>
      <div class="panel">
        <h4>Live activity feed <span class="status idle" id="monStatus">Idle</span></h4>
        <div class="counters">
          <div class="counter"><b id="c-process">0</b><span>Process executions</span></div>
          <div class="counter"><b id="c-file">0</b><span>File modifications</span></div>
          <div class="counter"><b id="c-registry">0</b><span>Registry changes</span></div>
          <div class="counter"><b id="c-network">0</b><span>Network connections</span></div>
        </div>
        <div class="feed" id="feed"><div class="ph">Press “Start Monitoring” to simulate endpoint activity…</div></div>
      </div>
    </div>
    <div class="panel" id="compare"><h4>Current behavior vs. normal behavior</h4>
      <p class="muted">Appears after monitoring finishes.</p></div>`;
  $('#out-m1').innerHTML = '';

  $('#epSeg').addEventListener('click', e => {
    const b = e.target.closest('.seg-btn'); if (!b) return;
    state.endpoint = b.dataset.ep;
    $$('#epSeg .seg-btn').forEach(x => x.classList.toggle('on', x === b));
  });
  $('#scList').addEventListener('change', e => {
    state.scenario = e.target.value;
    $$('#scList .opt').forEach(o => o.classList.toggle('on', o.querySelector('input').checked));
  });
  $('#startMon').addEventListener('click', runMonitoring);
  $('#resetMon').addEventListener('click', () => {
    token++; state.monDone = false; state.data = null; state.live = null;
    state.analysed = false; state.result = null; state.response = null;
    render1();
  });

  if (state.monDone && state.data) { // coming back to a finished run
    const sc = SCENARIOS[state.data.scenarioKey];
    $('#feed').innerHTML = '';
    sc.events.forEach(ev => addEvent(ev));
    updateCounters(state.data.metrics, 1);
    setStatus('done', 'Completed');
    finishMonitoring(false);
  }
}

function addEvent([type, text, flag]) {
  const feed = $('#feed');
  const ph = $('.ph', feed); if (ph) ph.remove();
  const div = document.createElement('div');
  div.className = `ev t-${type}${flag ? ' flag' : ''}`;
  div.innerHTML = `<span class="tag">[${type.toUpperCase()}]</span><span>${text}</span>`;
  feed.appendChild(div);
  feed.scrollTop = feed.scrollHeight;
}
function updateCounters(m, progress) {
  $('#c-process').textContent = Math.round(m.processes * progress);
  $('#c-file').textContent = Math.round(m.fileMods * progress);
  $('#c-registry').textContent = Math.round(m.registry * progress);
  $('#c-network').textContent = Math.round(m.network * progress);
}
function setStatus(cls, text) {
  const s = $('#monStatus'); if (!s) return;
  s.className = 'status ' + cls; s.textContent = text;
}

async function runMonitoring() {
  const my = ++token;
  const sc = SCENARIOS[state.scenario];
  setData(state.endpoint, state.scenario);
  state.monDone = false;
  $('#feed').innerHTML = '';
  $('#out-m1').innerHTML = '';
  $('#compare').innerHTML = '<h4>Current behavior vs. normal behavior</h4><p class="muted">Collecting data…</p>';
  $('#startMon').disabled = true;
  $$('#epSeg .seg-btn').forEach(b => b.disabled = true);
  $('#scList').classList.add('locked');
  setStatus('live', '● Monitoring ' + state.endpoint);
  updateCounters(state.data.metrics, 0);

  for (let i = 0; i < sc.events.length; i++) {
    await sleep(650);
    if (my !== token) return;
    addEvent(sc.events[i]);
    updateCounters(state.data.metrics, (i + 1) / sc.events.length);
  }
  await sleep(400);
  if (my !== token) return;
  state.monDone = true;
  setStatus('done', 'Completed');
  $('#startMon').disabled = false;
  $$('#epSeg .seg-btn').forEach(b => b.disabled = false);
  $('#scList').classList.remove('locked');
  finishMonitoring(true);
}

function finishMonitoring(animate) {
  const m = state.data.metrics;
  let anomalies = 0;
  const rows = FEATURES.map(f => {
    const dev = (m[f.key] - f.base) / (f.cap - f.base);
    const bad = dev > 0.35;
    if (bad) anomalies++;
    return `
      <div class="bar-row">
        <div>${f.label}<br><small class="muted">current ${m[f.key]} · normal ≈ ${f.base}</small></div>
        <div class="track">
          <div class="fill ${bad ? 'warn' : ''}" style="width:${animate ? 0 : Math.min(100, m[f.key] / f.max * 100)}%" data-w="${Math.min(100, m[f.key] / f.max * 100)}"></div>
          <div class="base-mark" style="left:${f.base / f.max * 100}%" title="Normal behavior"></div>
        </div>
        <div class="tagflag ${bad ? 'bad' : 'ok'}">${bad ? 'Anomaly' : 'Normal'}</div>
      </div>`;
  }).join('');
  $('#compare').innerHTML = `<h4>Current behavior vs. normal behavior</h4>${rows}
    <div class="legend">Coloured bar = current behavior · black line = normal behavior pattern (sample baseline)</div>`;
  if (animate) requestAnimationFrame(() => setTimeout(() =>
    $$('#compare .fill').forEach(f => f.style.width = f.dataset.w + '%'), 30));

  const pkg = {
    endpoint: state.data.endpoint,
    collected_at: state.data.collectedAt,
    process_executions: m.processes,
    file_modifications: m.fileMods,
    registry_changes: m.registry,
    network_connections: m.network,
    unknown_hosts_contacted: m.unknownDest,
    cpu_usage_percent: m.cpu,
    anomalies_flagged: anomalies + ' of ' + FEATURES.length
  };
  $('#out-m1').innerHTML = `
    <p><strong>Result:</strong> Monitoring of <b>${state.data.endpoint}</b> complete – <b>${anomalies}</b> of ${FEATURES.length} behaviors deviate from the normal pattern.</p>
    <p class="muted">Behavioral data package (simulated) sent to Module 2:</p>
    <pre class="json">${JSON.stringify(pkg, null, 2)}</pre>
    <div class="row"><button class="btn primary" id="sendM2">Send to Malware Detection →</button></div>`;
  $('#sendM2').addEventListener('click', () => go('m2'));
}

/* =========================================================
   MODULE 2 – MALWARE DETECTION
   ========================================================= */
const PIPE = [
  ['Receive & preprocess data', n => `Received ${n} behavioral records; cleaned and normalized.`],
  ['Extract features', () => `${FEATURES.length} features built into a structured dataset.`],
  ['AI / ML analysis', () => 'Simulated model compares features with normal behavior and computes a threat score.'],
  ['Classify activity', () => 'Normal, Suspicious or Malicious.'],
  ['Generate alert & forward', () => 'Threat alert sent to the Incident Response module.']
];

function render2() {
  const d = $('#demo-m2');
  if (!state.data) {
    d.innerHTML = `<div class="empty">No behavioral data has been received from Module 1 yet.<br>
      Run Module 1 first, or load sample data to try this module on its own.
      <div class="row" style="justify-content:center">
        <button class="btn primary" id="loadSample">Load sample zero-day data</button>
        <button class="btn" id="goM1">Go to Module 1</button></div></div>`;
    $('#out-m2').innerHTML = '';
    $('#loadSample').addEventListener('click', () => { setData('PC', 'zeroday'); render2(); });
    $('#goM1').addEventListener('click', () => go('m1'));
    return;
  }
  const m = state.data.metrics;
  const records = m.processes + m.fileMods + m.registry + m.network;
  d.innerHTML = `
    <div class="inbox">
      <div class="kv"><span>Endpoint</span><b>${epIcon[state.data.endpoint]} ${state.data.endpoint}</b></div>
      <div class="kv"><span>Input from Module 1</span><b>${SCENARIOS[state.data.scenarioKey].label}</b></div>
      <div class="kv"><span>Records received</span><b>${records}</b></div>
      <button class="btn primary" id="runAI">▶ Run AI Analysis</button>
    </div>
    <div class="demo-grid" style="grid-template-columns: 1fr 1.4fr">
      <div class="panel"><h4>Processing pipeline</h4>
        <ol class="pipeline" id="pipe">
          ${PIPE.map((p, i) => `<li><span class="dot">${i + 1}</span><div><b>${p[0]}</b><small>${p[1](records)}</small></div></li>`).join('')}
        </ol></div>
      <div class="panel" id="featPanel"><h4>Extracted features <span class="sim">SIMULATED MODEL</span></h4>
        <p class="muted">Run the analysis to see the features and the AI result.</p></div>
    </div>
    <div class="panel" id="resPanel"></div>`;
  $('#out-m2').innerHTML = '';
  $('#runAI').addEventListener('click', runAnalysis);
  if (state.analysed) { // revisiting after a completed run
    $$('#pipe li').forEach(li => li.classList.add('done'));
    showFeatures(); updateScoreUI();
  }
}

async function runAnalysis() {
  const my = ++token;
  state.live = { ...state.data.metrics };
  state.analysed = false;
  $('#runAI').disabled = true;
  $('#resPanel').innerHTML = ''; $('#out-m2').innerHTML = '';
  $('#featPanel').innerHTML = '<h4>Extracted features</h4><p class="muted">Waiting for step 2…</p>';
  const items = $$('#pipe li');
  items.forEach(li => li.className = '');
  for (let i = 0; i < items.length; i++) {
    items[i].classList.add('active');
    await sleep(900);
    if (my !== token) return;
    items[i].classList.replace('active', 'done');
    if (i === 1) showFeatures();
    if (i === 3) updateScoreUI();
  }
  state.analysed = true;
  updateScoreUI();
  $('#runAI').disabled = false;
}

function showFeatures() {
  const live = state.live;
  $('#featPanel').innerHTML = `
    <h4>Extracted features <span class="sim">SIMULATED MODEL</span></h4>
    <p class="muted" style="font-size:.85rem">Drag a slider to change a feature and watch the classification react.</p>
    ${FEATURES.map(f => `
      <div class="feat-row">
        <div>${f.label}<small>normal ≈ ${f.base}</small></div>
        <input type="range" min="0" max="${f.max}" value="${live[f.key]}" data-key="${f.key}">
        <div class="val" id="v-${f.key}">${live[f.key]}</div>
        <div class="pts" id="p-${f.key}">+0.0 pts</div>
      </div>`).join('')}`;
  $$('#featPanel input[type=range]').forEach(r => r.addEventListener('input', () => {
    state.live[r.dataset.key] = +r.value;
    updateScoreUI();
  }));
}

function updateScoreUI() {
  if (!state.live) return;
  const { total, parts } = scoreOf(state.live);
  parts.forEach(p => {
    const v = $('#v-' + p.f.key), pts = $('#p-' + p.f.key);
    if (v) v.textContent = state.live[p.f.key];
    if (pts) pts.textContent = '+' + p.pts.toFixed(1) + ' pts';
  });
  const done = $$('#pipe li.done').length;
  if (done < 4) return;
  const label = classify(total);
  const cls = label.toLowerCase();
  if (!state.alertSeq || !state.alertId) { state.alertSeq++; state.alertId = 'ALT-' + String(state.alertSeq).padStart(3, '0'); }
  state.result = { id: state.alertId, score: total, label, endpoint: state.data.endpoint, scenarioKey: state.data.scenarioKey, metrics: { ...state.live } };
  state.response = null;

  $('#resPanel').innerHTML = `
    <h4>AI result <span class="pill ${cls}">${label}</span></h4>
    <div class="meter"><div class="marker" data-score="${total}" style="left:calc(${Math.min(total, 100)}% - 2px)"></div></div>
    <div class="meter-scale"><span>Normal (0–34)</span><span>Suspicious (35–69)</span><span>Malicious (70–100)</span></div>`;

  const alertText = label === 'Normal'
    ? 'No threat detected. Monitoring continues – nothing is forwarded to Incident Response.'
    : `Threat alert <b>${state.alertId}</b> generated and forwarded to the Incident Response module.`;
  $('#out-m2').innerHTML = `
    <div class="alert-box ${cls}">
      <b>Classification: ${label}</b> · Threat score ${total} / 100 · Endpoint: ${state.data.endpoint}<br>${alertText}
    </div>
    <div class="row"><button class="btn primary" id="sendM3" ${label === 'Normal' ? 'disabled' : ''}>Forward to Incident Response →</button></div>`;
  $('#sendM3').addEventListener('click', () => go('m3'));
}

/* =========================================================
   MODULE 3 – INCIDENT RESPONSE
   ========================================================= */
const ACTIONS = [
  { id: 'isolate',    icon: '🔌', label: 'Isolate infected endpoint',      msg: r => `Endpoint ${r.endpoint} disconnected from the network (simulated).` },
  { id: 'terminate',  icon: '⛔', label: 'Terminate malicious processes',  msg: r => `Process ${SCENARIOS[r.scenarioKey].process} terminated (simulated).` },
  { id: 'quarantine', icon: '🔒', label: 'Quarantine infected files',      msg: r => `File ${SCENARIOS[r.scenarioKey].file} moved to quarantine (simulated).` },
  { id: 'alert',      icon: '🔔', label: 'Alert system administrator',     msg: r => `Notification sent to administrator for ${r.id} (simulated).` },
  { id: 'log',        icon: '📝', label: 'Log and record the incident',    msg: r => `Incident ${r.id} written to the threat log (simulated).` }
];
const ts = () => new Date().toLocaleTimeString();

function render3() {
  const d = $('#demo-m3');
  const r = state.result;
  if (!r) {
    d.innerHTML = `<div class="empty">No threat alert has been received from Module 2 yet.<br>
      Run Modules 1 and 2 first, or load a sample alert to try this module on its own.
      <div class="row" style="justify-content:center">
        <button class="btn primary" id="loadAlert">Load sample malicious alert</button>
        <button class="btn" id="goM2">Go to Module 2</button></div></div>`;
    $('#out-m3').innerHTML = '';
    $('#loadAlert').addEventListener('click', () => {
      state.alertSeq++; state.alertId = 'ALT-' + String(state.alertSeq).padStart(3, '0');
      const m = { ...SCENARIOS.zeroday.metrics };
      state.result = { id: state.alertId, score: scoreOf(m).total, label: 'Malicious', endpoint: 'PC', scenarioKey: 'zeroday', metrics: m };
      state.response = null;
      render3();
    });
    $('#goM2').addEventListener('click', () => go('m2'));
    return;
  }
  const cls = r.label.toLowerCase();
  const sc = SCENARIOS[r.scenarioKey];
  d.innerHTML = `
    <div class="inbox">
      <div class="kv"><span>Alert ID</span><b>${r.id}</b></div>
      <div class="kv"><span>Endpoint</span><b>${epIcon[r.endpoint]} ${r.endpoint}</b></div>
      <div class="kv"><span>Classification</span><span class="pill ${cls}">${r.label}</span></div>
      <div class="kv"><span>Threat score</span><b>${r.score} / 100</b></div>
      <div class="kv"><span>Suspect process</span><b>${sc.process}</b></div>
      <div class="kv"><span>Endpoint status</span><span class="ep-chip online" id="epStatus">Online</span></div>
    </div>
    <div class="demo-grid" style="grid-template-columns: 1fr 1fr">
      <div class="panel"><h4>Automated response actions</h4>
        <ul class="actions" id="actList">
          ${ACTIONS.map(a => `<li id="act-${a.id}"><span>${a.icon}</span><span>${a.label}</span><span class="st">Pending</span></li>`).join('')}
        </ul>
        <div class="row"><button class="btn primary" id="runIR">▶ Run Automated Response</button></div>
        <div id="irNote" class="muted" style="font-size:.82rem;margin-top:.6rem"></div>
      </div>
      <div class="panel"><h4>Incident log</h4><div class="log" id="irLog"><div style="color:#7d8fb5">Log is empty – run the response to record entries…</div></div>
        <div class="notify" id="notify" hidden></div></div>
    </div>`;
  $('#out-m3').innerHTML = '';

  const note = $('#irNote');
  if (r.label === 'Normal') {
    $('#runIR').disabled = true;
    note.textContent = 'Classified as Normal – no response needed. The system simply continues monitoring.';
  } else if (r.label === 'Suspicious') {
    note.textContent = 'Demo policy (simulated): for a Suspicious result only the administrator alert and logging are performed; containment actions are skipped.';
  } else {
    note.textContent = 'Malicious result: all five response actions will run automatically.';
  }
  $('#runIR').addEventListener('click', runResponse);
  if (state.response) restoreResponse();
}

async function runResponse() {
  const my = ++token;
  const r = state.result;
  const malicious = r.label === 'Malicious';
  const log = $('#irLog');
  log.innerHTML = '';
  const addLog = t => { const x = document.createElement('div'); x.textContent = `[${ts()}] ${t}`; log.appendChild(x); log.scrollTop = log.scrollHeight; };
  $('#runIR').disabled = true;
  $('#out-m3').innerHTML = '';
  $('#notify').hidden = true;
  { const e = $('#epStatus'); e.className = 'ep-chip online'; e.textContent = 'Online'; }
  ACTIONS.forEach(a => { const li = $('#act-' + a.id); li.className = ''; $('.st', li).textContent = 'Pending'; });
  const entries = [];
  addLog(`Alert ${r.id} received – classification: ${r.label} (score ${r.score}).`);
  entries.push(`Alert ${r.id} received – ${r.label} (score ${r.score})`);

  for (const a of ACTIONS) {
    const li = $('#act-' + a.id), st = $('.st', li);
    const needed = malicious || a.id === 'alert' || a.id === 'log';
    if (!needed) {
      li.className = 'skipped'; st.textContent = 'Skipped';
      addLog(`${a.label}: skipped (not classified Malicious).`);
      continue;
    }
    li.className = 'running'; st.textContent = 'Running…';
    await sleep(900);
    if (my !== token) return;
    li.className = 'done'; st.textContent = 'Done ✓';
    const text = a.msg(r);
    addLog(text); entries.push(`${a.label}: ${text}`);
    if (a.id === 'isolate') { const e = $('#epStatus'); e.className = 'ep-chip isolated'; e.textContent = 'ISOLATED'; }
    if (a.id === 'alert') {
      const n = $('#notify'); n.hidden = false;
      n.innerHTML = `🔔 <b>Admin notification (simulated):</b> ${r.label} activity on ${r.endpoint} – alert ${r.id}.`;
    }
  }
  if (!malicious) { const e = $('#epStatus'); e.className = 'ep-chip watch'; e.textContent = 'Online – under watch'; }
  await sleep(500);
  if (my !== token) return;
  addLog('Incident report generated.');
  state.response = { entries, time: ts(), report: buildReport(r, entries) };
  showReport();
}

function buildReport(r, entries) {
  const sc = SCENARIOS[r.scenarioKey];
  return [
    'INCIDENT REPORT  (SIMULATED DEMO – NOT REAL DATA)',
    '------------------------------------------------',
    `Incident ID      : INC-${r.id.slice(4)}`,
    `Generated at     : ${new Date().toLocaleString()}`,
    `Endpoint         : ${r.endpoint}`,
    `Classification   : ${r.label} (threat score ${r.score}/100)`,
    `Suspect process  : ${sc.process}`,
    `Affected file    : ${sc.file}`,
    '',
    'Actions taken:',
    ...entries.map(e => '  - ' + e),
    '',
    'Recommendation: review the log, patch the affected application, and update the',
    'behavior baselines so similar attacks are detected earlier.'
  ].join('\n');
}

function showReport() {
  $('#out-m3').innerHTML = `
    <p><strong>Result:</strong> Response complete. The incident has been logged and a report created.</p>
    <div class="report" id="reportBox"></div>
    <div class="row"><button class="btn primary" id="dlReport">⬇ Download report (.txt)</button></div>`;
  $('#reportBox').textContent = state.response.report;
  $('#dlReport').addEventListener('click', () => {
    const url = URL.createObjectURL(new Blob([state.response.report], { type: 'text/plain' }));
    const a = document.createElement('a'); a.href = url; a.download = 'incident-report-demo.txt'; a.click();
    URL.revokeObjectURL(url);
  });
  $('#runIR').disabled = false;
  $('#runIR').textContent = '↻ Run again';
}

function restoreResponse() {
  const r = state.result, malicious = r.label === 'Malicious';
  const log = $('#irLog'); log.innerHTML = '';
  state.response.entries.forEach(t => { const x = document.createElement('div'); x.textContent = t; log.appendChild(x); });
  ACTIONS.forEach(a => {
    const li = $('#act-' + a.id), st = $('.st', li);
    const needed = malicious || a.id === 'alert' || a.id === 'log';
    li.className = needed ? 'done' : 'skipped'; st.textContent = needed ? 'Done ✓' : 'Skipped';
  });
  const e = $('#epStatus');
  if (malicious) { e.className = 'ep-chip isolated'; e.textContent = 'ISOLATED'; }
  else { e.className = 'ep-chip watch'; e.textContent = 'Online – under watch'; }
  showReport();
}

/* ---------- Start ---------- */
buildShell();
go('m1');
