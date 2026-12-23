const main = document.querySelector('main');
const store = 'ielts-pocket:';
const days = Object.keys(docs).filter(k => k.startsWith('day')).sort();
const state = JSON.parse(localStorage.getItem(store+'progress') || '{"done":[],"saved":[]}');
const theme = document.querySelector('#theme');
const statusBox = document.querySelector('[role=status]');
let timer;
function notify(text) {
  clearTimeout(timer);
  statusBox.textContent = text;
  timer = setTimeout(() => statusBox.textContent = '', 3800);
}
document.body.dataset.theme = localStorage.getItem(store+'theme') || (matchMedia('(prefers-color-scheme:dark)').matches ? 'dark' : 'light');
theme.onclick = () => {
  const mode = document.body.dataset.theme === 'dark' ? 'light' : 'dark';
  document.body.dataset.theme = mode;
  localStorage.setItem(store+'theme', mode);
};
function toggle(list, id) {
  const i = list.indexOf(id);
  if (i < 0) list.push(id);
  else list.splice(i, 1);
  localStorage.setItem(store+'progress', JSON.stringify(state));
}
function row(key, title) {
  return `<a class="row" href="#${key}">${state.done.includes(key) ? '✓ ' : ''}${title}<span>›</span></a>`;
}
const rows = keys => keys.map(k => row(k,docs[k][0])).join('');
function home() {
  const next = days.find(d => !state.done.includes(d));
  const key = next || days.at(-1);
  const count = days.filter(d => state.done.includes(d)).length;
  const t = new Date();
  const topic = (t.getDate()-1) % topics.length;
  main.innerHTML = `<section class="hero"><small>IELTS ACADEMIC　/　目标 7.0</small>
    <p>${next ? '今日学习' : '已完成 40 天 · 回顾最后一课'}　·　${docs[key][2] ?? 45} 分钟</p>
    <h1>${docs[key][0].replace('：','<br>')}</h1>
    <a class="cta" href="#${key}">${next ? '进入学习' : '再读一次'}　→</a>
    <p>已打卡 ${count} / 40 天</p><progress value="${count}" max="40"></progress></section>
    <h2>碎片时间 <small>5 MIN</small></h2>${row(`card-${topic}-0`,topics[topic][0]+' · 6 个搭配')}
    <h2>每日学习</h2>${[0, 7, 14, 21, 28, 35].map((start, week) =>
    `<details${days.slice(start, start+7).includes(key) ? ' open' : ''}><summary>${week < 5 ? `第 ${week+1} 周` : '最后 5 天'} · Day ${start+1}–${Math.min(start+7, days.length)}</summary>${rows(days.slice(start, start+7))}</details>`
  ).join('')}
    <h2>备考工具</h2>${rows(['plan01','plan05','plan06','plan07'])}
    <details><summary>安装到 iPhone 和离线使用</summary>用 Safari 打开，点分享 → 添加到主屏幕 → 添加。首次从桌面联网打开，等下方显示可离线阅读。新版下载后关闭全部站点窗口再打开。进度和收藏只保存在当前浏览器或桌面 App 内，清除网站数据会重置。</details>
    <p id="offline">正在检查离线状态…</p>`;
  const info = document.querySelector('#offline');
  if (!('serviceWorker' in navigator)) info.textContent = '当前环境不支持离线缓存，请使用 HTTPS。';
  else navigator.serviceWorker.ready.then(() => info.textContent = '✓ 资料已缓存，可离线阅读');
}
function article(k) {
  main.innerHTML = `<a href="${days.includes(k)?'#home':'#books'}">‹ 返回目录</a><h1>${docs[k][0]}</h1>
    <button id="save"></button><article>${docs[k][1]}</article>${days.includes(k)?'<button class="primary" id="done"></button>':''}`;
  wireSave(k);
  const done = document.querySelector('#done');
  if (done) {
    const label = () => done.textContent = state.done.includes(k) ? '✓ 已完成 · 取消打卡' : '完成今日学习';
    label();
    done.onclick = () => { toggle(state.done,k); label(); };
  }
  main.querySelectorAll('table').forEach(table => {
    const wrap = document.createElement('div');
    wrap.className = 'table';
    table.replaceWith(wrap);
    wrap.append(table);
  });
  main.querySelectorAll('blockquote, article li > code').forEach(el => {
    const text = el.textContent.trim();
    if (/^[A-Za-z]/.test(text) && !/[\u4e00-\u9fff]/.test(text)) {
      const btn = document.createElement('button');
      btn.textContent = '▷ 朗读';
      btn.onclick = () => speak(text);
      el.after(btn);
    }
  });
}
function speak(text) {
  if (!window.speechSynthesis) return notify('此浏览器不支持语音朗读');
  speechSynthesis.cancel();
  const voice = new SpeechSynthesisUtterance(text);
  voice.lang = 'en-GB';
  voice.rate = 0.9;
  voice.onerror = e => {
    if (!['canceled','interrupted'].includes(e.error)) notify('朗读失败，请检查系统英文语音和网络');
  };
  speechSynthesis.speak(voice);
}
function wireSave(id) {
  const button = document.querySelector('#save');
  const label = () => button.textContent = state.saved.includes(id) ? '★ 已收藏' : '☆ 收藏';
  label();
  button.onclick = () => { toggle(state.saved,id); label(); };
}
function card(t,i) {
  const [title,items,notes] = topics[t];
  const [en,cn] = items[i];
  main.innerHTML = `<a href="#cards">‹ 全部话题</a><h1>${title}</h1>
    <button class="flash"><small>${i+1} / ${items.length}</small><strong>${cn}</strong>
    <span>点按查看英文</span></button><div class="controls"><button id="say">▷ 朗读</button><button id="save"></button>
    <a class="primary" href="#card-${i+1===items.length?(t+1)%topics.length:t}-${(i+1)%items.length}">${i+1===items.length?'下一话题':'下一张'} →</a></div>
    <h2>观点链</h2>${notes}`;
  const flip = main.querySelector('.flash');
  flip.onclick = () => {
    const open = flip.classList.toggle('open');
    flip.querySelector('strong').textContent = open ? en : cn;
    flip.querySelector('span').textContent = open ? cn : '点按查看英文';
  };
  document.querySelector('#say').onclick = () => speak(en);
  wireSave(`card-${t}-${i}`);
}
function render() {
  window.speechSynthesis?.cancel();
  const k = location.hash.slice(1) || 'home';
  const [,t,i] = /^card-(\d+)-(\d+)$/.exec(k) || [];
  const tab = t ? 'cards' : days.includes(k) ? 'home' : Object.hasOwn(docs,k) ? 'books' : k;
  document.querySelectorAll('nav a').forEach(a => a.classList.toggle('active',a.hash==='#'+tab));
  if (Object.hasOwn(docs,k)) article(k);
  else if (topics[t]?.[1][i]) card(+t,+i);
  else if (k==='cards') main.innerHTML = `<h1>话题词卡</h1><p>${topics.length} 个话题 · 先回忆，再翻面</p>`+topics.map(([title],j)=>row(`card-${j}-0`,String(j+1).padStart(2,'0')+'　'+title)).join('');
  else if (k==='books') main.innerHTML = '<h1>资料库</h1><h2>40 天冲 7</h2>'+rows(Object.keys(docs).filter(id=>id.startsWith('plan')))+'<h2>专项技巧与冲刺</h2>'+rows(Object.keys(docs).filter(id=>id.startsWith('guide')));
  else if (k==='saved') main.innerHTML = '<h1>我的收藏</h1>'+(state.saved.slice().reverse().map(id=>{
    const [,a,b] = id.split('-');
    const label = docs[id]?.[0] || topics[a]?.[1][b]?.join(' · ');
    return label ? row(id,label) : '';
  }).join('') || '<p>在词卡或文章中点 ☆ 收藏，方便下次复习。</p>');
  else home();
  window.scrollTo(0,0);
}
addEventListener('hashchange',render);
render();
if ('serviceWorker' in navigator) navigator.serviceWorker.register('./sw.js').then(reg=>{
  if (reg.waiting) notify('新资料已下载，关闭全部站点窗口后重开即可更新');
}).catch(() => {
  const info = document.querySelector('#offline');
  if (info) info.textContent = '缓存失败，请联网刷新重试';
  notify('离线功能未启用');
});
