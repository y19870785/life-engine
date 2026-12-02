'use strict';
const token = location.hash.slice(1);
history.replaceState(null, '', '/');
let csrf = '', state = null, busy = false;
const pending = new Map();
const $ = id => document.getElementById(id);
const message = text => { $('message').textContent = text; };
const requestId = () => crypto.randomUUID().replaceAll('-', '');
async function call(path, body) {
  const headers = {Authorization: `Bearer ${token}`};
  const options = {method: body === undefined ? 'GET' : 'POST', headers};
  if (body !== undefined) {
    headers['Content-Type'] = 'application/json'; headers['X-X2-CSRF'] = csrf;
    options.body = JSON.stringify(body);
  }
  let response;
  try {
    response = await fetch(path, options);
  } catch (network) {
    const error = new Error('本地服务不可达'); error.definite = false; throw error;
  }
  let result = {};
  try { result = await response.json(); } catch (parse) { result = {}; }
  if (!response.ok) {
    const error = new Error(`${result.code || 'HTTP_' + response.status} · 阶段 ${result.stage || 'http'}`);
    error.definite = true; // 服务器明确拒绝：重试必须换一个新请求
    throw error;
  }
  return result;
}
function render(value) {
  state = value;
  const live = String(value.mode || '').startsWith('MODEL_CONNECTED');
  const companion = value.storage === 'COMPANION';
  $('tag').textContent = live ? 'Life Engine · X2 · 真实模型' : 'Life Engine · X2 · 离线回放';
  $('subtitle').textContent = live
    ? `角色：${value.character_name || '未命名'} · ${companion ? '归档存储（会记住）' : '临时存储'}`
    : 'OFFLINE_REPLAY / MODEL_NOT_CONNECTED · 原创合成灯塔探险';
  $('scope').textContent = live
    ? '本页只连你配置的模型端点；不发送到任何渠道，不碰生产 Host。'
    : '本页没有真实模型、真实小雪、生产 Host 或消息发送。请只输入合成情节。';
  $('hint').textContent = value.hint || '';
  $('world').textContent = value.world ? `眼下：${value.world.date} ${value.world.slot} · 在${value.world.place}，${value.world.activity}` : '';
  $('identity').textContent = `${value.version} · ${companion ? 'store' : 'fixture'} ${value.fixture} · 阶段 ${value.phase} · ${value.sessions}/${value.session_limit || 7} 故事`;
  $('reopen').textContent = companion
    ? '在终端用刚才那条命令重开：同样的 --name 会自动接着上次的记录'
    : `py -3.12 -I -S -B -X utf8 tools/experience_x2.py start --fixture ${value.fixture} --offline`;
  $('turn').textContent = live ? '记录一轮' : '记录一轮 · 离线回放';
  const claims = $('claims');
  claims.replaceChildren();
  if (['roleplay', 'interrupted'].includes(value.phase) && (value.suggested_claims || []).length) {
    const tip = document.createElement('p');
    tip.className = 'hint';
    tip.textContent = '她说过的话（勾选后才会写进回忆，且仍需你明确接受）';
    claims.appendChild(tip);
    for (const sentence of value.suggested_claims) {
      const label = document.createElement('label');
      const box = document.createElement('input'); box.type = 'checkbox'; box.value = sentence;
      label.append(box, document.createTextNode(' ' + sentence));
      claims.appendChild(label);
    }
  }
  $('turns').replaceChildren();
  for (const turn of value.turns) {
    const p = document.createElement('p'); p.textContent = `你：${turn.user}\n${live ? '她：' : '回放：'}${turn.model}`; $('turns').append(p);
  }
  $('candidate').textContent = value.candidate ? JSON.stringify(value.candidate, null, 2) : '尚无候选';
  $('recalls').replaceChildren();
  for (const recall of value.recalls) {
    const pre = document.createElement('pre'); pre.textContent = JSON.stringify(recall, null, 2); $('recalls').append(pre);
    const drop = document.createElement('button');
    drop.textContent = '不想记得这条';
    drop.addEventListener('click', async () => {
      if (!confirm('这条回忆将不再被召回（数据保留，可审计）。继续？')) return;
      try { render(await call('/api/forget', {id: recall.id})); message('已撤回这条回忆的可见性。'); }
      catch (error) { message(error.message); }
    });
    $('recalls').append(drop);
  }
  $('turn').disabled = value.phase !== 'roleplay';
  $('finish').disabled = !['roleplay', 'interrupted'].includes(value.phase) || !value.turns.length;
  $('accept').disabled = value.phase !== 'candidate';
  $('end').disabled = !['candidate', 'accepted'].includes(value.phase);
  $('new').disabled = !['empty', 'ended'].includes(value.phase);
  const explain = {
    RECENT_FALLBACK: '没有词面命中，下面是最近发生过的事（未必与这句话相关）。',
    NO_LEXICAL_MATCH: '有已接受的回忆，但这句话没有词面命中；换用原词试试，或留空看最近的事。',
    NO_ACCEPTED_RECALL: '还没有已接受的回忆。先扮演、生成候选并明确接受。',
    RECALL_MATCH: '按词面命中了已接受的回忆。'
  }[value.diagnostic] || '未接受候选不可召回。';
  message(`${value.diagnostic} · 反馈 ${value.feedback_count} 条。${explain}`);
}
async function action(name, data = {}, idempotent = false) {
  if (busy) return;
  busy = true;
  try {
    let body = data;
    if (idempotent) {
      if (!pending.has(name)) pending.set(name, {...data, request: requestId()});
      body = pending.get(name);
    }
    render(await call(`/api/${name}`, body));
    pending.delete(name);
  } catch (error) {
    if (error.definite) pending.delete(name); // 明确拒绝不留缓存，否则改正后仍会重发旧内容
    message(`${error.message}。操作结果不确定时请保留 fixture，停止并重开；不要更换身份重试。`);
  }
  finally { busy = false; }
}
$('new').addEventListener('click', () => action('new'));
$('turn').addEventListener('click', () => action('turn', {text: $('input').value}, true));
$('finish').addEventListener('click', () => action('finish', {claims: [...document.querySelectorAll('#claims input:checked')].map(box => box.value)}, true));
$('accept').addEventListener('click', () => action('accept', {revision: state.revision}, true));
$('end').addEventListener('click', () => action('end'));
$('search').addEventListener('click', async () => { try { render(await call('/api/query', {query: $('query').value})); } catch(e) { message(e.message); } });
$('feedback').addEventListener('click', () => action('feedback', {rating: $('rating').value, reason: $('reason').value}));
$('export').addEventListener('click', async () => { try { $('exported').textContent = JSON.stringify(await call('/api/export'), null, 2); } catch(e) { message(e.message); } });
$('stop').addEventListener('click', async () => { try { await call('/api/stop', {}); message('服务已停止。数据保留；请在终端重开同一 fixture，使用新地址。'); } catch(e) { message(e.message); } });
call('/api/bootstrap').then(result => { csrf = result.csrf; render(result.state); }).catch(e => message(`${e.message}。请从终端复制含 # 口令的完整地址；刷新后需要重新粘贴该地址。`));
