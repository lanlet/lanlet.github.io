import { joinRoom } from './lanlet-room.js';

import { progressStore } from './progress.js';

const saves = progressStore({
  id: 'demo.astro', key: 'astro.hits', schema: 1, initial: 0,
  validate: n => Number.isSafeInteger(n) && n >= 0
});

const $ = selector => document.querySelector(selector);
const buttons = [...document.querySelectorAll('#answers button')];
const room = joinRoom('astro-v2', {
  accept: pick => [0, 1, 2].includes(pick),
  render({ online, count, values }) {
    $('#connection').textContent = online
      ? '在线 ' + count + ' 人'
      : '本机练习 · 连接中';
    const hits = values.filter(pick => pick === 0).length;
    $('#room').textContent = '本轮提交 ' + values.length + ' 份 · 正确 ' + hits + ' 份';
  }
});

function progress() {
  try {
    $('#score').textContent = '本机累计答对 ' + saves.read() + ' 次';
  } catch {
    $('#score').textContent = '无法读取本机进度';
  }
}
progress();

buttons.forEach((button, index) => button.onclick = () => {
  buttons.forEach(item => item.disabled = true);
  button.classList.add('on');
  room.set(index);
  $('#note').textContent = (index === 0 ? '答对了！' : '再想想。') +
    '离太阳最近的是水星。它绕太阳一周约需 88 天。';
  if (index === 0) {
    resetPreview();
    try {
      saves.write(saves.read() + 1);
      progress();
    } catch {
      $('#score').textContent = '本次进度未保存';
    }
  }
});

// Older Hosts offer the file from the catalog instead of this page.
$('#share').ontoggle = async () => {
  if (!$('#share').open) return;
  $('#download').hidden = true;
  $('#addresses').replaceChildren();
  $('#help').textContent = '请从 Lanlet 分享访问链接，或在设备目录下载功能包。';
  try {
    const response = await fetch('/_lanlet/links', { cache: 'no-store' });
    if (!response.ok) return;
    const { accessUrls, downloadUrl } = await response.json();
    if (typeof downloadUrl === 'string' && downloadUrl) {
      const file = new URL(downloadUrl, location.href);
      if (file.origin === location.origin && file.pathname === '/_lanlet/package.zip') {
        $('#download').href = file.href;
        $('#download').hidden = false;
      }
    }
    if (!Array.isArray(accessUrls)) return;
    $('#help').textContent = accessUrls.length
      ? '复制朋友能连到的地址。保持开课设备在线，大家才能一起答题。'
      : '要一起答题，请在开课设备开启网络共享并允许访问本课件。';
    for (const address of accessUrls) {
      const input = document.createElement('input');
      input.readOnly = true;
      input.setAttribute('aria-label', '课堂访问链接');
      input.value = address;
      input.onclick = () => input.select();
      $('#addresses').append(input);
    }
  } catch {
    // The catalog and the sender’s client are still available as alternatives.
  }
};

// Plain text also works in WebViews without Blob download support.
const text = $('#save-text'), status = $('#save-status'), file = $('#save-file');
let pending;
function resetPreview() {
  pending = undefined;
  $('#restore').hidden = true;
  status.textContent = '';
  file.hidden = true;
  if (file.href) URL.revokeObjectURL(file.href);
  file.removeAttribute('href');
}

text.oninput = resetPreview;
$('#backup').onclick = () => {
  resetPreview();
  try {
    text.value = saves.backup();
    text.select();
    file.href = URL.createObjectURL(new Blob([text.value], { type: 'application/json' }));
    file.hidden = false;
    status.textContent = '已生成备份。请复制文字或下载文件。';
  } catch {
    status.textContent = '无法生成备份，请检查本机进度。';
  }
};

$('#save-input').onchange = async event => {
  const input = event.target, selected = input.files[0];
  if (!selected) return;
  input.value = '';
  resetPreview();
  text.value = '';
  try {
    if (selected.size > 4096) throw new Error();
    const content = await selected.text();
    resetPreview();
    text.value = content;
    $('#preview').click();
  } catch {
    status.textContent = '无法读取，请选择本课件的进度文件。';
  }
};

$('#preview').onclick = () => {
  resetPreview();
  try {
    pending = saves.preview(text.value);
    status.textContent = '将把本机累计答对次数替换为 ' + pending + ' 次。';
    $('#restore').hidden = false;
  } catch (error) {
    status.textContent = error instanceof SyntaxError ? '备份格式错误' : error.message;
  }
};

$('#restore').onclick = () => {
  if (pending === undefined) return;
  try {
    saves.write(pending);
    resetPreview();
    progress();
    status.textContent = '进度已恢复。';
  } catch {
    status.textContent = '无法恢复，原进度已保留。';
  }
};
