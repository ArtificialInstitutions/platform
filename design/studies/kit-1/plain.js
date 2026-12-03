// ---------- the paper, in a reader's words
// The record's paper states every figure. A reader wants the story: what happened and which way things went.
// These rules turn each of the paper's sentences into plain words; the figures stay in a table that opens on request.
var NUM = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve'];
function word(n){n = +n; return n >= 0 && n < NUM.length && n === Math.round(n) ? NUM[n] : String(n)}
function share(p){
  var t = [[10, 'a tenth'], [20, 'a fifth'], [25, 'a quarter'], [33, 'a third'], [50, 'half'], [67, 'two thirds'], [75, 'three quarters'], [100, 'all']], best = t[0];
  t.forEach(function(x){if (Math.abs(x[0] - p) < Math.abs(best[0] - p)) best = x}); return best[1];
}
function f(x){return parseFloat(String(x).replace(/,/g, ''))}
function cap(t){return t.charAt(0).toUpperCase() + t.slice(1)}
var MOVE = [
  [/carbon price/, function(up, was){return was === 0 ? 'put a price on carbon' : up ? 'raised the price on carbon' : 'lowered the price on carbon'}],
  [/import tariffs/, function(up){return up ? 'raised taxes on imports' : 'lowered taxes on imports'}],
  [/repression of the opposition/, function(up){return up ? 'cracked down on the opposition' : 'eased its grip on the opposition'}],
  [/press and internet control/, function(up){return up ? 'tightened its control of the press and the internet' : 'loosened its control of the press and the internet'}],
  [/migration policy/, function(up){return up ? 'opened the borders further' : 'closed the borders further'}],
  [/^elections$/, function(up){return up ? 'made elections freer' : 'made elections less free'}],
  [/independent courts/, function(up){return up ? 'made the courts more independent' : 'put the courts under its hand'}],
  [/power sharing/, function(up){return up ? 'shared power more widely' : 'shared power less'}],
  [/tax$/, function(up, was, b){return (up ? 'raised ' : 'cut ') + b}],
  [/anti-corruption agency/, function(up){return up ? 'strengthened the agency against corruption' : 'weakened the agency against corruption'}],
  [/family planning/, function(up){return up ? 'expanded family planning' : 'cut back family planning'}],
  [/fossil fuel phase-out/, function(up){return up ? 'moved faster to leave fossil fuels' : 'slowed its exit from fossil fuels'}],
  [/nuclear power/, function(up){return up ? 'built up nuclear power' : 'ran down nuclear power'}],
  [/^military/, function(up){return up ? 'put more money into the army' : 'cut spending on the army'}],
  [/clean energy/, function(up){return up ? 'put more money into clean energy' : 'cut spending on clean energy'}],
  [/^pensions$/, function(up){return up ? 'raised pensions' : 'cut pensions'}],
  [/^police and courts$/, function(up){return up ? 'put more money into police and courts' : 'cut spending on police and courts'}]
];
function move(block, now, was, money){
  var up = now > was;
  for (var i = 0; i < MOVE.length; i++) if (MOVE[i][0].test(block)) return MOVE[i][1](up, was, block);
  if (money) return (up ? 'put more money into ' : 'cut spending on ') + block.replace(/ spending$/, '');
  return (up ? 'stepped up ' : 'scaled back ') + block.replace(/ programme$/, '');
}
function termWords(t){
  var out = [], m;
  if ((m = t.match(/income per person (rose|fell) ([\d.,]+)%/))){
    var p = f(m[2]) * (m[1] === 'rose' ? 1 : -1);
    out.push(Math.abs(p) < 1 ? 'incomes hardly moved' : p >= 15 ? 'people grew much richer' : p >= 6 ? 'people grew clearly richer' : p > 0 ? 'people grew a little richer' : p > -5 ? 'people grew a little poorer' : 'people grew much poorer');
  }
  if ((m = t.match(/Public debt went from ([\d.,]+)% to ([\d.,]+)%/))){var d = f(m[2]) - f(m[1]); out.push(d > 5 ? 'the public debt grew' : d < -5 ? 'the public debt shrank' : 'the public debt stayed about where it was');}
  if ((m = t.match(/Life satisfaction moved from ([\d.]+) to ([\d.]+)/))){var s2 = f(m[2]) - f(m[1]); out.push(s2 >= .15 ? 'people were happier with their lives' : s2 <= -.15 ? 'people were less happy with their lives' : 'people were about as happy with their lives as before');}
  var extra = [];
  if ((m = t.match(/life expectancy from ([\d.]+) to ([\d.]+)/))){var l = f(m[2]) - f(m[1]); if (l >= .8) extra.push('People can expect to live longer.'); else if (l <= -.3) extra.push('People can expect to live less long.');}
  if ((m = t.match(/democracy index from ([\d.]+) to ([\d.]+)/))){var q = f(m[2]) - f(m[1]); if (q >= .05) extra.push('The country became more democratic.'); else if (q <= -.05) extra.push('The country became less democratic.');}
  if (!out.length) return '';
  var line = out.length > 1 ? out.slice(0, -1).join(', ') + ' and ' + out[out.length - 1] : out[0];
  return 'Over these four years ' + line + '.' + (extra.length ? ' ' + extra.join(' ') : '');
}
function plainSentence(t){
  var m;
  if (/^Settings are counted/.test(t) || /^Their severity is/.test(t)) return '';
  if ((m = t.match(/^The government of (.+) changed (\d+) polic(?:y|ies) between/))) return 'The government of ' + m[1] + ' changed course on ' + word(m[2]) + (m[2] === '1' ? ' thing' : ' things') + ' this term.';
  if ((m = t.match(/^The government of (.+) changed no policy/))) return 'The government of ' + m[1] + ' changed nothing this term.';
  if ((m = t.match(/^In (\d{4}) the government set (.+?) (-?[\d.]+) points of GDP (above|below) the level of \d{4} \(it had been (-?[\d.]+)\)/))){
    var now = f(m[3]) * (m[4] === 'above' ? 1 : -1); return 'In ' + m[1] + ' it ' + move(m[2], now, f(m[5]), true) + '.';
  }
  if ((m = t.match(/^In (\d{4}) the government set (.+?) to (-?[\d.]+) on a scale from .*?; it had been (-?[\d.]+)/))) return 'In ' + m[1] + ' it ' + move(m[2], f(m[3]), f(m[4]), false) + '.';
  if ((m = t.match(/^Its officials sent back (\d+) instructions? they could not carry out/))) return 'Its officials sent back ' + word(m[1]) + (m[1] === '1' ? ' instruction' : ' instructions') + ' they could not carry out.';
  if ((m = t.match(/^War in (.+): fighting passes/))) return 'War has broken out in ' + m[1] + '.';
  if ((m = t.match(/^At the end of \d{4} income per person in (.+) stood at [\d,]+ dollars, ([\d.]+)% (above|below) its level of (\d{4}); public debt was ([\d.]+)%/))){
    var p = f(m[2]), d = f(m[5]);
    var a = p < 3 ? 'People there are about as well off as in ' + m[4] : 'People there are ' + (p < 15 ? 'a little' : p < 50 ? 'clearly' : 'far') + (m[3] === 'above' ? ' better' : ' worse') + ' off than in ' + m[4];
    return a + '.' + (d > 100 ? ' The state owes more than the whole country earns in a year.' : d >= 70 ? ' The public debt is heavy.' : '');
  }
  if ((m = t.match(/^(.+) defaults, with debt at [\d.]+% of a year's income; ([\d.]+)% of the debt is written off and nothing can be borrowed for (\d+) years/))) return m[1] + ' has stopped paying its debts. About ' + share(f(m[2])) + ' of what it owes is written off, and nobody will lend to it for ' + word(m[3]) + ' years.';
  if ((m = t.match(/^(.+) defaults, with debt/))) return m[1] + ' has stopped paying its debts.';
  if ((m = t.match(/^Income per person in (.+) has fallen ([\d.]+)% below its highest level/))) return 'People in ' + m[1] + ' are poorer than at their best: incomes are down by about ' + share(f(m[2])) + '.';
  if ((m = t.match(/^Income per person in (.+) has grown by half since (\d{4})/))) return 'People in ' + m[1] + ' earn half as much again as in ' + m[2] + '.';
  if ((m = t.match(/^Income per person in (.+) has doubled since (\d{4})/))) return 'People in ' + m[1] + ' earn twice what they did in ' + m[2] + '.';
  if ((m = t.match(/^Income per person in (.+) has tripled since (\d{4})/))) return 'People in ' + m[1] + ' earn three times what they did in ' + m[2] + '.';
  if ((m = t.match(/^Income per person in (.+) is four times what it was in (\d{4})/))) return 'People in ' + m[1] + ' earn four times what they did in ' + m[2] + '.';
  if (/^No government's policy did this/.test(t)) return 'No government did this. It came from the world.';
  if ((m = t.match(/^(.+): a political opening: electoral democracy rises/))) return m[1] + ' has opened up: within a year it became far more democratic.';
  if ((m = t.match(/^(.+): the political order breaks/))) return 'Democracy has broken down in ' + m[1] + ' within a year.';
  if ((m = t.match(/^Fighting in (.+) falls below/))) return 'The fighting in ' + m[1] + ' has died down.';
  if ((m = t.match(/^Fighting passed [\d,]+ battle deaths a year in (.+)$/))) return 'War broke out in ' + m[1].replace(/ and (\d+) more\./, function(_, n){return ' and ' + word(n) + ' more.'});
  if ((m = t.match(/^Fighting fell below that line in (.+)$/))) return 'Fighting died down in ' + m[1].replace(/ and (\d+) more\./, function(_, n){return ' and ' + word(n) + ' more.'});
  if ((m = t.match(/^(\d+) countr(?:y|ies) stopped paying part of the public debt: (.+)$/))) return cap(word(m[1])) + (m[1] === '1' ? ' country' : ' countries') + ' stopped paying their debts: ' + m[2];
  if ((m = t.match(/^At the end of (\d{4}) the world had ([\d.]+) billion people and had warmed by ([\d.]+) degrees; (\d+) of \d+ countries were at war/))) return 'At the end of ' + m[1] + ' the world had ' + m[2] + ' billion people and was ' + m[3] + ' degrees warmer than before industry. ' + cap(word(m[4])) + (m[4] === '1' ? ' country was' : ' countries were') + ' at war.';
  return t.replace(/ and (\d+) more\./, function(_, n){return ' and ' + word(n) + ' more.'});
}
function plain(t){
  if (/^In \d{4} the government said: "/.test(t) || /tried something that is on no list/.test(t)) return t;
  if (/^The term in /.test(t)) return termWords(t);
  return t.split(/(?<=[.!?])\s+(?=[A-Z])/).map(plainSentence).filter(Boolean).join(' ');
}
