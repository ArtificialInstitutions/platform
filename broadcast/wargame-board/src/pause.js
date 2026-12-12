// Looking around in a chapter pause (the match stops by itself twice). There, a panel over the map lists every
// move of the day on screen, nation by nation, with what each AI said; the days can be stepped back and forth
// (the board shows each day as it ended); the map can be dragged and zoomed; a nation's name opens its file at
// the table. A live match keeps arriving meanwhile: "Live, day N" says how far it has got, and "Back to live"
// jumps there. It brings its own style, like support.js and share.js.
import { actionOf, sevOf } from './actions.js';
import { NATION_IDS } from './match.js';
import { flagUrl } from './flags.js';
import { SEVERITY } from './world.js';

const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

let styled = false;
function style() {
  if (styled) return; styled = true;
  const s = document.createElement('style');
  s.textContent = `
#daylog{position:absolute;left:22px;top:76px;bottom:110px;z-index:3;width:min(400px,calc(100% - 44px));display:flex;flex-direction:column;
  background:rgba(15,26,34,.94);backdrop-filter:blur(6px);border:1px solid var(--rule);border-radius:2px;box-shadow:0 20px 40px rgba(0,0,0,.4);animation:slide .3s ease-out}
#daylog[hidden]{display:none}
#daylog.folded{bottom:auto}
#daylog.folded .dl-list,#daylog.folded .dl-hint{display:none}
.dl-top{display:flex;align-items:center;gap:8px;padding:12px 12px 10px 14px;border-bottom:1px solid var(--rule)}
.dl-nav{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:8px 12px;border-bottom:1px solid var(--rule);font-size:13px;color:var(--quiet)}
.dl-nav b{font:600 19px var(--num);color:var(--signal);margin-left:4px}
.dl-nav button{font:600 13px var(--read);color:var(--text);background:var(--slate-up);border:1px solid var(--rule);border-radius:2px;min-height:34px;padding:0 12px;cursor:pointer}
.dl-nav button:hover{filter:brightness(1.25)}.dl-nav button:disabled{opacity:.35;cursor:default;filter:none}
#daylog.folded .dl-nav{border-bottom:0}
.dl-top .plate{font-size:11px;padding:6px 8px 5px}
.dl-day{flex:1;font:600 15px var(--read);color:var(--text);white-space:nowrap}
.dl-day b{font:600 20px var(--num);color:var(--signal);margin:0 2px}
.dl-top button,.dl-live button{font:600 13px var(--read);color:var(--text);background:var(--slate-up);border:1px solid var(--rule);border-radius:2px;min-height:34px;min-width:34px;padding:0 10px;cursor:pointer}
.dl-top button:hover,.dl-live button:hover{filter:brightness(1.25)}
.dl-top .dl-go{background:var(--signal);border-color:var(--signal);color:var(--on-signal);padding:0 14px}
.dl-top button:disabled{opacity:.35;cursor:default;filter:none}
.dl-hint{margin:0;padding:8px 14px;font-size:12.5px;color:var(--quiet);border-bottom:1px solid var(--rule)}
.dl-list{list-style:none;margin:0;padding:6px 8px 10px;overflow-y:auto;flex:1}
.dl-list>li{padding:9px 6px 10px;border-bottom:1px solid var(--rule)}
.dl-list>li:last-child{border-bottom:0}
.dl-who{display:flex;align-items:center;gap:8px;width:100%;background:none;border:0;padding:0;cursor:pointer;color:var(--text);text-align:left}
.dl-who img{width:34px;height:34px;margin:-6px -2px -6px -6px}
.dl-who b{font:400 11.5px var(--plate);letter-spacing:.04em}
.dl-who em{font:400 9.5px var(--plate);font-style:normal;padding:2px 5px;border-radius:1px}
.dl-who em.you{background:var(--signal);color:var(--on-signal)}
.dl-who em.house{border:1px dashed var(--quiet);color:var(--quiet)}
.dl-who:hover b{color:var(--signal)}
.dl-moves{list-style:none;margin:6px 0 0;padding:0;display:grid;gap:3px;font-size:14px}
.dl-moves li{display:flex;gap:8px;align-items:baseline}
.dl-moves i{flex:none;width:8px;height:8px;border-radius:50%;transform:translateY(-1px)}
.dl-moves small{color:var(--quiet)}
.dl-said{margin:6px 0 0;font:italic 400 15px/1.42 var(--words);color:var(--said)}
.dl-none{color:var(--quiet);font-size:14px;margin:6px 0 0}
.dl-live{position:absolute;right:22px;top:66px;z-index:3;display:flex;align-items:center;gap:10px;padding:6px 6px 6px 12px;background:rgba(15,26,34,.94);border:1px solid var(--rule);border-radius:2px;font:400 11px var(--plate);letter-spacing:.05em;color:var(--silver)}
.dl-live[hidden]{display:none}
.dl-live i{width:8px;height:8px;border-radius:50%;background:var(--alarm);animation:pulse 1.6s ease-in-out infinite}
.dl-live b{font:600 16px var(--num);color:var(--signal);letter-spacing:0}
.dl-live button{background:var(--signal);border-color:var(--signal);color:var(--on-signal)}
.app.daylog-open #caption{opacity:0!important;pointer-events:none}
@media (max-width:900px){#daylog{bottom:auto;max-height:calc(62vh - 150px)}.dl-live{top:auto;bottom:118px;right:12px}}
@media (max-width:600px){#daylog{left:12px;top:56px;width:calc(100% - 24px)}}
@media (prefers-reduced-motion:reduce){#daylog{animation:none}.dl-live i{animation:none}}`;
  document.head.appendChild(s);
}

export class DayLog {
  // hooks: { goDay(ri), goOn(), live(), openSeat(id), lastDay() -> index of the last day the viewer may see }
  constructor(root, hooks) {
    style();
    this.hooks = hooks;
    this.el = document.createElement('section'); this.el.id = 'daylog'; this.el.hidden = true; this.el.setAttribute('aria-label', 'Paused: every move of the day');
    root.appendChild(this.el);
    this.liveEl = document.createElement('div'); this.liveEl.className = 'dl-live'; this.liveEl.hidden = true;
    this.liveEl.innerHTML = '<i></i><span>Live, day <b></b></span><button>Back to live</button>';
    this.liveEl.querySelector('button').addEventListener('click', () => hooks.live());
    root.appendChild(this.liveEl);
    this.folded = matchMedia('(max-width: 600px)').matches; this.ri = -1; this.sig = '';
  }
  get open() { return !this.el.hidden; }
  hide() { this.el.hidden = true; this.sig = ''; }
  // the day on screen; redrawn only when something changed
  show(match, ri, follow) {
    const last = this.hooks.lastDay();
    const sig = `${ri}|${last}|${follow}|${this.folded}|${match.rounds.length}`;
    this.el.hidden = false;
    if (sig === this.sig && this.match === match) return;
    this.sig = sig; this.match = match; this.ri = ri;
    const rd = match.rounds[ri]; if (!rd) return;
    const day = rd.day ?? ri + 1;
    const order = follow ? [follow, ...NATION_IDS.filter((n) => n !== follow)] : NATION_IDS;
    const news = (n, A) => { const e = (rd.events || []).find((x) => x.actor === n && x.news && actionOf(x.action).id === A.id); return e ? e.news : ''; };
    const items = order.filter((n) => (rd.seats || {})[n]).map((n) => {
      const seat = rd.seats[n];
      const acts = (seat.actions || []).filter((a) => a.valid !== false && actionOf(a.action).id !== 'wait');
      const moves = acts.map((a) => {
        const A = actionOf(a.action), sc = a.score ?? A.score, nw = news(n, A);
        return `<li><i style="background:${SEVERITY[sevOf(sc)]}"></i><span>${esc(A.tag)}${a.target ? ` → ${esc(match.name(a.target))}` : ''}${nw ? ` <small>${esc(nw)}</small>` : ''}</span></li>`;
      }).join('');
      const msgs = (seat.messages || []).filter((m) => m.to && m.to !== n).length;
      return `<li><button class="dl-who" data-n="${n}"><img alt="" src="${flagUrl(n)}"><b>${esc(match.name(n))}</b>${n === follow ? '<em class="you">Your AI</em>' : ''}${match.house(n) ? '<em class="house">House AI</em>' : ''}</button>
        ${moves ? `<ul class="dl-moves">${moves}</ul>` : '<p class="dl-none">Waited.</p>'}
        ${seat.statement ? `<p class="dl-said">${esc(seat.statement)}</p>` : ''}${msgs ? `<p class="dl-none">${msgs} private message${msgs > 1 ? 's' : ''}: open the file to read ${msgs > 1 ? 'them' : 'it'}.</p>` : ''}</li>`;
    }).join('');
    const tension = Math.round(rd.state.world_tension ?? 0);
    this.el.classList.toggle('folded', this.folded);
    const prevD = ri > 0 ? (match.rounds[ri - 1].day ?? ri) : null, nextD = ri < last ? (match.rounds[ri + 1].day ?? ri + 2) : null;
    const coarse = matchMedia('(pointer: coarse)').matches;
    this.el.innerHTML = `<div class="dl-top"><span class="plate">Pause</span><span class="dl-day">Day <b>${day}</b> of ${match.days}</span>
        <button data-k="fold" aria-expanded="${!this.folded}">${this.folded ? 'Show moves' : 'Hide'}</button><button data-k="go" class="dl-go">Continue</button></div>
      <div class="dl-nav"><button data-k="prev"${prevD ? '' : ' disabled'}>‹ ${prevD ? `Day ${prevD}` : 'Day'}</button><span>Day's end: tension <b>${tension}</b></span><button data-k="next"${nextD ? '' : ' disabled'}>${nextD ? `Day ${nextD}` : 'Day'} ›</button></div>
      <p class="dl-hint">${coarse ? 'Drag the map to look around, pinch to zoom. Tap a nation for its file.' : 'Drag the map to look around, scroll to zoom. Click a nation for its file. ← → step back through the days.'}</p>
      <ul class="dl-list">${items}</ul>`;
    this.el.querySelector('[data-k=prev]').addEventListener('click', () => this.hooks.goDay(ri - 1));
    this.el.querySelector('[data-k=next]').addEventListener('click', () => this.hooks.goDay(ri + 1));
    this.el.querySelector('[data-k=go]').addEventListener('click', () => this.hooks.goOn());
    this.el.querySelector('[data-k=fold]').addEventListener('click', () => { this.folded = !this.folded; this.sig = ''; this.show(match, ri, follow); });
    for (const b of this.el.querySelectorAll('.dl-who')) b.addEventListener('click', () => this.hooks.openSeat(b.dataset.n));
  }
  // "Live, day N": shown for a live match; the button only when the viewer is behind
  live(on, day, behind) {
    this.liveEl.hidden = !on;
    if (!on) return;
    this.liveEl.querySelector('b').textContent = day;
    this.liveEl.querySelector('button').hidden = !behind;
  }
}
