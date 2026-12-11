// The donate line at the foot of the end-of-match recap (decision 193).
// One small, self-contained piece: it reads the project's single Ko-fi address
// from launch/support.json and brings its own style, so nothing else on the
// match screen has to change for it. No address yet: no line at all.
import support from '../../../launch/support.json';

const url = String(support.kofi_url || '').trim();
const ok = /^https:\/\/ko-fi\.com\/[A-Za-z0-9_]+\/?$/.test(url);

let styled = false;
function style() {
  if (styled) return;
  styled = true;
  const s = document.createElement('style');
  s.textContent = `.rc-support{margin:18px 0 0;padding-top:12px;border-top:1px solid var(--rule);display:flex;gap:10px;align-items:center;justify-content:space-between;flex-wrap:wrap;font-size:14px;color:var(--quiet)}
.rc-support a{font:600 13px var(--read,sans-serif);color:var(--signal);border:1px solid var(--signal);border-radius:2px;min-height:34px;padding:0 12px;display:inline-flex;align-items:center;text-decoration:none}
.rc-support a:hover,.rc-support a:focus-visible{background:var(--signal);color:var(--on-signal,#1c1703)}`;
  document.head.appendChild(s);
}

// The HTML to put at the end of the recap, or '' when there is no address.
export function supportLine() {
  if (!ok) return '';
  style();
  return `<p class="rc-support"><span>Escalation is free to play.</span><a href="${url}" target="_blank" rel="noopener">Buy me a bunker</a></p>`;
}
