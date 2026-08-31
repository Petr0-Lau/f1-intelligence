MODEL_TEST_HTML = r'''<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Model Test Lab · F1 Intelligence</title>
  <style>
    :root { color-scheme: light; --ink:#161616; --muted:#6d6d6d; --paper:#f7f7f5; --panel:#fff; --rule:#d9d9d6; --red:#b42323; --green:#1c6b3c; }
    * { box-sizing: border-box; }
    body { margin:0; background:var(--paper); color:var(--ink); font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }
    button, input, textarea { font: inherit; }
    button { cursor:pointer; }
    .app { display:grid; grid-template-columns:320px minmax(0,1fr); min-height:100vh; }
    .rail { padding:28px 22px 24px; background:var(--ink); color:#f6f3ee; }
    .rail h1 { margin:0 0 34px; font:700 25px/1.1 Georgia, serif; letter-spacing:.04em; }
    .label, .section-title { display:block; margin:0 0 9px; font-size:11px; font-weight:800; letter-spacing:.12em; text-transform:uppercase; }
    .section { border-top:1px solid #4a4a48; margin-top:24px; padding-top:18px; }
    .field { margin-bottom:16px; }
    input, textarea { width:100%; border:1px solid #696966; border-radius:0; background:#202020; color:#f6f3ee; padding:11px 10px; outline:none; }
    input:focus, textarea:focus { border-color:#f6f3ee; }
    textarea { min-height:175px; resize:vertical; line-height:1.5; }
    .hint { margin:7px 0 0; color:#aaa9a4; font-size:11px; line-height:1.5; }
    .controls { display:flex; gap:8px; align-items:center; }
    .small-input { width:70px; }
    .secondary { border:1px solid #777; background:transparent; color:#f6f3ee; padding:10px 11px; font-size:11px; text-transform:uppercase; }
    .provider-list { display:grid; gap:8px; }
    .provider { display:flex; gap:9px; align-items:flex-start; border-left:2px solid var(--red); padding:10px 8px; background:#202020; }
    .provider input { width:auto; margin-top:3px; accent-color:var(--red); }
    .provider-main { min-width:0; flex:1; }
    .provider-name { display:flex; justify-content:space-between; gap:8px; font-size:12px; font-weight:800; }
    .provider-model { margin-top:5px; color:#b7b6b1; font-size:11px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
    .provider-status { color:#6bd197; font-size:10px; }
    .provider-status.off { color:#ef8d8d; }
    .run { width:100%; border:0; background:var(--red); color:#fff; margin-top:20px; padding:15px 14px; font-size:14px; font-weight:800; letter-spacing:.05em; }
    .run:disabled { cursor:wait; opacity:.55; }
    .privacy { margin:13px 0 0; color:#aaa9a4; font-size:10px; line-height:1.55; }
    .main { min-width:0; padding:31px 30px 48px; }
    .main-head { display:flex; justify-content:space-between; gap:24px; align-items:flex-start; border-bottom:1px solid var(--rule); padding-bottom:18px; }
    .kicker { color:var(--red); font-size:12px; font-weight:800; letter-spacing:.16em; }
    .main-title { margin:9px 0 0; font:700 clamp(24px,3vw,34px)/1.15 Georgia, serif; }
    .timing { text-align:right; white-space:nowrap; }
    .timing-label { color:var(--muted); font-size:10px; letter-spacing:.1em; text-transform:uppercase; }
    .timing-value { color:var(--red); margin-top:5px; font-size:24px; }
    .article { display:flex; justify-content:space-between; gap:24px; padding:20px 0 18px; }
    .article-label { color:var(--muted); font-size:10px; letter-spacing:.1em; text-transform:uppercase; }
    .article-title { max-width:780px; margin-top:8px; font:700 20px/1.3 Georgia, serif; }
    .article-meta { margin-top:7px; color:var(--muted); font-size:11px; }
    .stage-timing { display:flex; gap:16px; color:var(--muted); font-size:10px; white-space:nowrap; }
    .stage-timing strong { display:block; color:var(--ink); margin-top:4px; font-size:13px; font-weight:500; }
    .message { border:1px dashed var(--rule); padding:18px; color:var(--muted); line-height:1.6; }
    .message.error { border-color:#c98c8c; color:var(--red); }
    .results { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:18px; }
    .result { min-width:0; border:1px solid var(--rule); background:var(--panel); }
    .result-head { display:flex; justify-content:space-between; gap:12px; align-items:flex-start; border-bottom:1px solid var(--rule); padding:15px; }
    .result-name { color:var(--red); font-size:12px; font-weight:800; }
    .result-model { color:var(--muted); margin-top:6px; font-size:11px; }
    .result-time { color:var(--muted); text-align:right; font-size:10px; letter-spacing:.08em; text-transform:uppercase; }
    .result-time strong { display:block; color:var(--ink); margin-top:5px; font-size:15px; font-weight:500; letter-spacing:0; text-transform:none; }
    .block { padding:15px; }
    .block + .block { border-top:1px solid var(--rule); }
    .block-title { color:var(--muted); margin-bottom:10px; font-size:10px; letter-spacing:.1em; text-transform:uppercase; }
    .analysis-summary { margin:0 0 12px; line-height:1.55; }
    .analysis-group { margin-top:12px; }
    .analysis-group strong { font-size:11px; }
    .analysis-group ul { margin:6px 0 0; padding-left:17px; }
    .analysis-group li { margin:4px 0; line-height:1.45; }
    .certainty { padding:9px 10px; background:#f0efeb; line-height:1.5; }
    .body { margin:0; font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; font-size:14px; line-height:1.8; white-space:normal; }
    .body p { margin:0 0 12px; }
    .body p:last-child { margin-bottom:0; }
    .failed { color:var(--red); line-height:1.6; }
    .failed strong { display:block; margin-bottom:7px; }
    .empty { padding:50px 20px; text-align:center; color:var(--muted); }
    @media (max-width:1000px) { .app { grid-template-columns:260px minmax(0,1fr); } .rail { padding-left:16px; padding-right:16px; } .main { padding-left:20px; padding-right:20px; } .results { grid-template-columns:1fr; } }
    @media (max-width:680px) { .app { display:block; } .rail { padding:22px 18px; } .rail h1 { margin-bottom:22px; } .main { padding:23px 16px 36px; } .main-head, .article { display:block; } .timing { margin-top:18px; text-align:left; } .stage-timing { margin-top:15px; flex-wrap:wrap; } }
  </style>
</head>
<body>
  <div class="app">
    <aside class="rail">
      <h1>MODEL TEST LAB</h1>
      <form id="run-form">
        <div class="section">
          <div class="section-title">RSS ARTICLE</div>
          <div class="field">
            <label class="label" for="rss-url">RSS URL</label>
            <input id="rss-url" type="url" value="https://feeds.bbci.co.uk/sport/formula1/rss.xml" required>
          </div>
          <div class="controls">
            <label class="label" for="article-index" style="margin:0">条目序号</label>
            <input id="article-index" class="small-input" type="number" value="0" min="0" max="9">
            <span class="hint" style="margin:0">0 = RSS 返回的第一条</span>
          </div>
        </div>
        <div class="section">
          <label class="section-title" for="instruction">ANALYSIS REQUIREMENTS</label>
          <textarea id="instruction"></textarea>
          <p class="hint">会和正文一起发送给每个已勾选的 provider。</p>
        </div>
        <div class="section">
          <div class="section-title">PROVIDERS</div>
          <div id="providers" class="provider-list"><div class="hint">正在读取服务端配置…</div></div>
        </div>
        <button id="run" class="run" type="submit">RUN COMPARISON</button>
        <p class="privacy">API key 只从服务端环境变量读取，不进入本页、不写入数据库。此页面用于实验，不是发布链路。</p>
      </form>
    </aside>
    <main class="main">
      <div class="main-head">
        <div><div class="kicker">RESULTS</div><h2 class="main-title">同一篇新闻，多模型并行对照</h2></div>
        <div class="timing"><div class="timing-label">TOTAL ELAPSED TIME</div><div id="total-time" class="timing-value">—</div></div>
      </div>
      <section id="article" class="article" hidden></section>
      <div id="message" class="message">配置 provider 后，运行一次比较即可抓取 RSS 第一条、读取正文并展示结果。</div>
      <section id="results" class="results" style="margin-top:18px"></section>
    </main>
  </div>
  <script>
    const defaultInstruction = `请以 F1 新闻编辑的视角分析这篇文章：
1. 提炼关键事实，并区分已确认、报道声称和仍待确认的信息。
2. 列出涉及的车手、车队、赛事或技术对象。
3. 说明这条新闻对比赛、车队或车手可能意味着什么，但不要把推测写成事实。
4. 列出读者仍应关注的开放问题。
请基于原文，不补充原文没有提供的事实。`;
    const instruction = document.querySelector('#instruction');
    instruction.value = defaultInstruction;
    const state = { profiles: [] };
    const escapeHtml = (value) => String(value ?? '').replace(/[&<>"']/g, (char) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
    const paragraphs = (value) => String(value ?? '').split(/\n{2,}/).map((part) => part.trim()).filter(Boolean).map((part) => `<p>${escapeHtml(part).replace(/\n/g, '<br>')}</p>`).join('');
    const list = (items) => items?.length ? `<ul>${items.map((item) => `<li>${escapeHtml(item)}</li>`).join('')}</ul>` : '<div style="color:#6d6d6d">—</div>';
    const formatTime = (ms) => ms == null ? '—' : `${(ms / 1000).toFixed(2)}s`;
    const showMessage = (text, error = false) => { const node = document.querySelector('#message'); node.hidden = !text; node.className = `message${error ? ' error' : ''}`; node.textContent = text || ''; };
    const renderProviders = () => {
      const node = document.querySelector('#providers');
      if (!state.profiles.length) { node.innerHTML = '<div class="hint">没有配置 provider。请在服务端设置 MODEL_TEST_PROVIDERS_JSON。</div>'; return; }
      node.innerHTML = state.profiles.map((profile) => `<label class="provider"><input type="checkbox" value="${escapeHtml(profile.id)}" ${profile.configured ? 'checked' : 'disabled'}><span class="provider-main"><span class="provider-name"><span>${escapeHtml(profile.name)}</span><span class="provider-status ${profile.configured ? '' : 'off'}">${profile.configured ? 'Ready' : 'No key'}</span></span><span class="provider-model">${escapeHtml(profile.provider)} · ${escapeHtml(profile.model)}</span></span></label>`).join('');
    };
    const renderAnalysis = (analysis) => `<p class="analysis-summary">${escapeHtml(analysis.summary)}</p><div class="analysis-group"><strong>关键事实</strong>${list(analysis.key_facts)}</div><div class="analysis-group"><strong>对象</strong>${list(analysis.entities)}</div><div class="analysis-group"><strong>确定性</strong><div class="certainty">${escapeHtml(analysis.certainty)}</div></div><div class="analysis-group"><strong>影响</strong>${list(analysis.implications)}</div><div class="analysis-group"><strong>待确认</strong>${list(analysis.open_questions)}</div>`;
    const renderResult = (result) => {
      const body = result.status === 'success' ? `<div class="block"><div class="block-title">ANALYSIS</div>${renderAnalysis(result.output.analysis)}</div><div class="block"><div class="block-title">PLAIN TRANSLATION</div><div class="body">${paragraphs(result.output.translation)}</div></div><div class="block"><div class="block-title">REWRITTEN ARTICLE</div><div class="body">${paragraphs(result.output.rewrite)}</div></div>` : `<div class="block failed"><strong>Provider failed</strong>${escapeHtml(result.error || '未知错误')}</div>`;
      return `<article class="result"><div class="result-head"><div><div class="result-name">${escapeHtml(result.name)}</div><div class="result-model">${escapeHtml(result.provider)} · ${escapeHtml(result.model)}</div></div><div class="result-time">PROCESSING TIME<strong>${formatTime(result.processing_time_ms)}</strong></div></div>${body}</article>`;
    };
    const renderRun = (run) => {
      document.querySelector('#total-time').textContent = formatTime(run.total_time_ms);
      const article = document.querySelector('#article');
      article.hidden = false;
      article.innerHTML = `<div><div class="article-label">ARTICLE · ${escapeHtml(run.source_name)}</div><div class="article-title">${escapeHtml(run.article_title)}</div><div class="article-meta">${escapeHtml(run.article_url)} · ${run.article_chars.toLocaleString()} chars</div></div><div class="stage-timing"><div>RSS FETCH<strong>${formatTime(run.rss_fetch_time_ms)}</strong></div><div>BODY FETCH<strong>${formatTime(run.article_fetch_time_ms)}</strong></div></div>`;
      document.querySelector('#results').innerHTML = run.providers.map(renderResult).join('');
    };
    async function loadConfig() {
      try { const response = await fetch('/api/model-test/config'); if (!response.ok) throw new Error(`HTTP ${response.status}`); state.profiles = (await response.json()).items || []; renderProviders(); }
      catch (error) { document.querySelector('#providers').innerHTML = `<div class="hint">配置读取失败：${escapeHtml(error.message)}</div>`; }
    }
    document.querySelector('#run-form').addEventListener('submit', async (event) => {
      event.preventDefault();
      const selected = [...document.querySelectorAll('#providers input[type=checkbox]:checked')].map((node) => node.value);
      if (!selected.length) { showMessage('请至少选择一个已配置的 provider。', true); return; }
      const button = document.querySelector('#run'); button.disabled = true; button.textContent = 'RUNNING…';
      document.querySelector('#results').innerHTML = ''; document.querySelector('#article').hidden = true; document.querySelector('#total-time').textContent = '…';
      showMessage('正在抓取 RSS、读取正文，并依次调用已选择的 provider…');
      try {
        const response = await fetch('/api/model-test/run', { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({ rss_url:document.querySelector('#rss-url').value, article_index:Number(document.querySelector('#article-index').value), instruction:instruction.value, provider_ids:selected }) });
        const payload = await response.json(); if (!response.ok) throw new Error(payload.detail || `HTTP ${response.status}`);
        renderRun(payload); showMessage('比较完成。结果为本次实时调用，不代表 provider 的长期质量结论。');
      } catch (error) { document.querySelector('#total-time').textContent = '—'; showMessage(`运行失败：${error.message}`, true); }
      finally { button.disabled = false; button.textContent = 'RUN COMPARISON'; }
    });
    loadConfig();
  </script>
</body>
</html>'''
