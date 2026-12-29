const CSS = `
:host{display:block;height:100%;color:var(--primary-text-color);background:var(--primary-background-color);font:400 14px/1.45 Roboto,Arial,sans-serif;--card:var(--card-background-color,#fff);--line:var(--divider-color,#8885);--muted:var(--secondary-text-color,#777);--a:var(--primary-color,#0086ac);--ink:color-mix(in srgb,var(--a) 72%,var(--primary-text-color));--soft:color-mix(in srgb,var(--a) 9%,var(--card));--bad:var(--error-color,#b32a29)}
*{box-sizing:border-box;min-width:0}
main{height:100%;max-height:100dvh;min-height:360px;max-width:1700px;margin:auto;padding:16px clamp(10px,2.4vw,36px);display:flex;flex-direction:column;gap:12px}
h1,h2,h3,p{margin:0}
h1{font-size:29px;font-weight:600;letter-spacing:-.7px}
h2{font-size:17px;font-weight:550}
h3{font-size:15px}
p,small,.muted{color:var(--muted)}
small{font-size:12px}
p,small,.wrap{overflow-wrap:anywhere}
button,input,select{font:inherit;color:inherit;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:8px 11px;min-height:38px;max-width:100%}
button{cursor:pointer;display:inline-flex;align-items:center;justify-content:center;gap:6px;font-weight:500;overflow-wrap:anywhere}
button:hover:not(:disabled),button.on{color:var(--ink);background:var(--soft)}
button:disabled,select:disabled{opacity:.48;cursor:default}
button.primary{color:var(--text-primary-color,#fff);background:var(--a);border-color:transparent}
button.primary:hover:not(:disabled){background:var(--ink);color:var(--card)}
button.icon{padding:5px;width:34px;min-height:34px;background:transparent;border:0;flex:none}
ha-icon{--mdc-icon-size:20px;flex:none}
button:focus-visible,input:focus-visible,select:focus-visible,summary:focus-visible{outline:3px solid var(--a);outline-offset:1px}
button.danger,.error{color:var(--bad)}
.bar,.row,.tabs,.chips,.line,.foot,.head{display:flex;align-items:center;gap:8px}
.bar,.chips,.line,.foot{flex-wrap:wrap}
.grow{flex:1}
.head{gap:12px}
.head>.tagBtn{margin-left:auto}
.display-mode{display:flex;gap:2px;background:var(--soft);border-radius:11px;padding:3px}
.display-mode button{font-size:13px;border:0;background:transparent;min-height:30px;padding:5px 10px}
.display-mode button.on{background:var(--card);color:var(--ink);box-shadow:0 1px 3px #0002}
.visible-targets{display:flex;gap:6px;flex-wrap:wrap}
.visible-targets .check{background:var(--soft);border-radius:10px;font-size:13px}
.visible-targets .check:has(:checked){color:var(--ink)}
.search{display:flex;align-items:center;gap:8px;flex:1;border:1px solid var(--line);background:var(--card);border-radius:12px;padding:0 12px;color:var(--muted)}
.search input{width:100%;border:0;background:transparent;padding-left:0;color:var(--primary-text-color)}
.search:focus-within{outline:2px solid var(--a)}
.search input:focus{outline:none}
.grid{flex:1;min-height:0;display:grid;grid-template-columns:1.13fr 1fr;gap:16px}
.box{display:flex;flex-direction:column;min-height:0;overflow:hidden;border:1px solid var(--line);border-radius:16px;background:var(--card)}
.box>.bar{padding:14px 14px 10px}
.list{overflow:auto;flex:1;overscroll-behavior:contain;scrollbar-gutter:stable;scroll-padding:8px}
.tabs{overflow:auto;padding:0 12px 9px;flex:none}
.tabs button{white-space:nowrap;flex:none;font-size:13px;border-radius:20px;min-height:32px;padding:5px 12px}
.tabs button.on{border-color:var(--a)}
.row{padding:6px 10px;gap:4px;border-top:1px solid var(--line);min-height:49px}
.row:hover,.row.open{background:var(--soft)}
.row .title{display:block;flex:1;text-align:left;background:none;border:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;padding:7px 3px}
.summary{max-width:36%;color:var(--ink);font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.section{width:100%;justify-content:flex-start;border:0;border-top:1px solid var(--line);border-radius:0;background:var(--soft);color:var(--ink);padding:7px 14px;font-size:13px}
.inside{padding:0 14px 12px 42px}
.entity{padding:12px 0;display:grid;gap:6px;overflow-wrap:anywhere}
.entity+.entity{border-top:1px solid var(--line)}
.chip{background:var(--soft);color:var(--ink);border:1px solid transparent;border-radius:16px;min-height:29px;font-size:12px;padding:4px 10px;display:inline-flex;align-items:center;gap:5px;max-width:100%;overflow-wrap:anywhere}
.chip ha-icon{--mdc-icon-size:16px}
.empty{padding:24px 16px;text-align:center;color:var(--muted)}
.foot{justify-content:flex-end}
.status{flex:1;min-width:100px;overflow-wrap:anywhere;font-size:13px}
.mobile{display:none}
.error{overflow-wrap:anywhere}
.stack{display:grid;gap:12px}
.field{display:grid;gap:5px;flex:1;min-width:130px}
.field>span{font-size:13px;color:var(--muted)}
.field input,.field select{width:100%}
dialog{border:1px solid var(--line);border-radius:18px;background:var(--card);color:inherit;width:min(680px,95vw);max-width:95vw;max-height:90dvh;padding:0;box-shadow:0 16px 70px #0003;overflow:hidden}
dialog[open]{display:flex;flex-direction:column}
dialog::backdrop{background:#10182066}
dialog>.bar,dialog>.foot{padding:14px 18px;flex:none}
dialog>.bar{border-bottom:1px solid var(--line)}
dialog>.foot{border-top:1px solid var(--line)}
.body{padding:18px;overflow:auto;display:flex;flex-direction:column;gap:14px}
.body>*{flex:none}
.card{border:1px solid var(--line);border-radius:12px;padding:12px;display:grid;gap:9px;overflow-wrap:anywhere}
.pick{max-height:230px;overflow:auto;border:1px solid var(--line);border-radius:10px;padding:5px}
.check{display:flex;align-items:center;gap:9px;padding:5px 7px;overflow-wrap:anywhere}
.check:hover{background:var(--soft)}
input[type=checkbox]{width:18px;height:18px;min-height:18px;accent-color:var(--a);flex:none}
.note{padding:10px 12px;background:var(--soft);border-radius:10px;overflow-wrap:anywhere}
.delta{display:grid;gap:5px;overflow-wrap:anywhere}
.plus{color:var(--success-color,#298247)}
.minus{color:var(--bad)}
.mini{width:78px}
.body .line>.grow{flex:1 1 130px}
.ha-room{display:flex;align-items:center;justify-content:space-between;gap:6px;flex-wrap:wrap}
.outlet-reading h3{font-size:14px;font-weight:500}
.ha-room .reading{font-variant-numeric:tabular-nums;color:var(--ink);font-weight:500}
.ha-areas{padding:10px 0;color:var(--ink);font-weight:500}
.ha-total{background:var(--soft);border-radius:10px;padding:12px}
.body .line>select{flex:1 1 140px}
.body button{flex-shrink:0}
.body .line>button.chip{flex-shrink:1}
.body .line>.icon{flex:none}
.body .line>input{flex:1 1 140px}
.body .line>input.mini{flex:0 1 78px}
details>summary{cursor:pointer;padding:7px 0;font-weight:500}
details[open]>summary{margin-bottom:6px}
a{color:var(--ink);text-decoration:none}
[hidden]{display:none!important}
@media(max-width:850px){.grid{grid-template-columns:1fr}
.mobile{display:flex}
.mobile button{flex:1}
.grid .box.off{display:none}
.head{gap:7px}
main{padding:10px;gap:9px}
.summary{max-width:31%}
.inside{padding-left:16px}
.row{padding:5px 7px;gap:2px}
.box>.bar{padding:10px 12px}
.foot{gap:7px}
.status{font-size:12px}
.body{padding:13px}
dialog>.foot,dialog>.bar{padding:12px}
.body .line{gap:6px}
}
@media(max-width:450px){h1{font-size:25px}
button{padding:7px 9px}
.row .icon{width:29px}
.row .title{font-size:13px}
.summary{max-width:26%}
.head button{font-size:13px}
.foot>.status{flex-basis:100%}
.mobile button{font-size:13px}
.box h2{font-size:15px}
.body .line>.grow{flex-basis:110px}
}
:host{height:100dvh;--ink:color-mix(in srgb,var(--a) 55%,var(--primary-text-color))}
main{padding-top:20px;gap:14px}
.grid{flex:0 1 auto;grid-template-rows:minmax(0,1fr)}
.box{box-shadow:0 2px 6px #00000006;min-height:min(350px,43dvh)}
.box>.bar{padding:16px;min-height:60px;column-gap:9px}
.box>.bar ha-icon,.presets ha-icon,.tagBtn ha-icon{color:var(--ink);--mdc-icon-size:22px}
.box>.bar small{font-weight:500;white-space:nowrap}
.tabs{order:10;width:100%;padding:0 0 0 28px}
.section{background:color-mix(in srgb,var(--a) 7%,var(--card));min-height:38px}
.row{padding:8px 10px}
.row .title{padding-left:6px;min-width:0}
.device{color:var(--muted);--mdc-icon-size:18px}
.row .icon{color:var(--muted)}
.row .icon:hover{color:var(--ink);background:var(--card)}
.list{scrollbar-gutter:auto}
.inside{padding:10px 18px 12px 50px}
.inside h3{margin-top:9px}
.summary{color:var(--muted);margin-right:5px}
.summary.has,.chip{background:var(--soft);color:var(--ink);border-radius:16px;padding:4px 10px}
.narrow,.nav.icon{display:none}
.chip:hover:not(:disabled){border-color:var(--ink)}
.chips select{font-size:13px;border-style:dashed;min-height:32px;padding:4px 8px}
.status{color:var(--muted)}
.foot:has(.primary:enabled) .status{color:var(--ink);font-weight:500}
.error:empty{display:none}
dialog>.error:not(:empty){padding:8px 15px}
.presets{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.presets button{text-align:left;justify-content:flex-start;padding:12px;gap:13px}
.presets .stack{gap:2px}
.presets small{font-weight:400}
.body h3:not(:first-child){border-top:1px solid var(--line);padding-top:13px}
.body .line>.grow{overflow-wrap:anywhere}
button.primary{background:var(--ink);color:var(--card)}
@media(max-width:1100px){.summary .full{display:none}
.summary .narrow{display:inline}
.device{display:none}
}
@media(max-width:870px){.nav.icon{display:flex}
}
@media(max-width:850px){main{gap:10px;padding:10px}
.box>.bar{min-height:48px;padding:10px 12px}
.row{padding:6px 7px}
.summary{margin-right:1px}
.inside{padding:4px 12px 12px 20px}
.row .icon{width:32px}
.box{min-height:0}
.row .title{padding-left:3px}
.presets button{gap:6px;padding:9px}
.presets .stack{gap:0}
.presets small{font-size:11px}
}
@media(max-width:475px){.presets{grid-template-columns:1fr}
.presets .stack{display:flex;flex:1;align-items:center;justify-content:space-between;gap:5px}
.summary.has{padding:4px 7px}
.head .tagBtn{padding:7px}
.box>.bar small{font-size:11px}
.box>.bar ha-icon{display:none}
}
@media(max-height:600px){.box{min-height:0}
main{gap:6px;padding:6px}
}
.box>.tabs{order:0;padding:0 6px;min-height:38px;gap:4px;align-items:stretch;background:color-mix(in srgb,var(--a) 7%,var(--card));border-top:1px solid var(--line)}
.box>.tabs button{border:0;border-bottom:2px solid transparent;border-radius:0;background:transparent}
.box>.tabs button.on{border-bottom-color:var(--ink)}
.box>.tabs ha-icon{--mdc-icon-size:18px}
.box>.bar h2{flex-basis:155px}
@media(max-height:520px){main{min-height:0}.box>.bar{padding:5px 8px;min-height:32px}.box>.bar h2{font-size:14px}.head button,.foot button,.mobile button,input{min-height:31px;padding:4px 8px}}

.light-title,.light-demo{display:grid;gap:4px;overflow-wrap:anywhere}
.light-grid{display:grid;grid-template-columns:minmax(0,1fr) 92px;align-items:center}
.light-grid>*:nth-child(3n+1){padding:8px 0}
.light-grid>strong{font-size:13px;color:var(--muted);padding:8px 0;text-align:center;border-bottom:1px solid var(--line)}
.light-grid>strong:first-child{text-align:left}
.light-grid input{width:20px;height:20px;cursor:pointer}
.light-preview{display:flex;flex-direction:column;gap:6px;padding:12px 14px;border:1px solid var(--line);border-radius:12px;background:var(--primary-background-color)}
.light-test{border-top:1px solid var(--line);padding-top:5px}
.light-test summary{color:var(--ink)}
.light-inputs{display:grid;gap:9px}
.light-values{display:flex;gap:10px}
.light-values .field{min-width:0}
.test-result:empty{display:none}
@media(max-width:520px){.light-grid{grid-template-columns:minmax(0,1fr) 72px}.light-grid>strong{font-size:12px}.light-grid span{overflow-wrap:anywhere}.light-grid input{width:22px;height:22px}}

.pair-code{font-variant-numeric:tabular-nums;font-weight:600;letter-spacing:3px;text-transform:uppercase}
.pair-status{color:var(--ink)}.pair-status:empty{display:none}
@media(max-width:480px){.head{gap:4px}.head .pairBtn,.head .tagBtn{padding:7px}.head .pairBtn ha-icon,.head .tagBtn ha-icon{display:none}.head h1{font-size:22px}.head .nav{width:26px}}
@media(max-width:355px){.head .tagBtn,.head .pairBtn{font-size:12px;padding:5px}}
.order-room{padding:8px;gap:2px}
.order-heading,.order-item{display:flex;align-items:center;gap:6px;position:relative}
.order-heading{flex-wrap:wrap;background:var(--soft);border-radius:8px;color:var(--ink)}
.body .order-heading h3:not(:first-child){margin:0;border:0;padding:0;overflow-wrap:anywhere}
.scene-tabs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px}
.scene-tabs .on,.scene-key{background:var(--soft);color:var(--ink);border-color:var(--a)}
.scene-key{display:block;min-width:80px;text-align:center;padding:9px;border-radius:10px}
.scene-step{display:grid;grid-template-columns:78px minmax(100px,1fr) minmax(111px,145px) 76px 34px;gap:7px;align-items:end}
.scene-step .field{min-width:0}
.scene-step input,.scene-step select{width:100%;padding:7px}
.scene-step input:disabled{opacity:.35}
@media(max-width:600px){.scene-step{grid-template-columns:75px minmax(95px,1fr) 36px;border-top:1px solid var(--line);padding-top:8px}.scene-step>*:nth-child(3){grid-column:2;grid-row:2}.scene-step>*:nth-child(4){grid-column:1;grid-row:2}.scene-step>button{grid-column:3;grid-row:1}}
.area-header{display:flex;align-items:center;background:var(--soft);border-top:1px solid var(--line);padding-right:7px}
.area-header .section{flex:1;background:transparent;border:0}

.access-grid{display:grid;grid-template-columns:minmax(150px,1fr) repeat(3,68px);align-items:center;gap:6px}
.access-grid>label{justify-self:center;cursor:pointer}
.access-grid .check{margin:0;gap:5px}
.access-grid small{display:block;overflow-wrap:anywhere}
.access-grid>strong{font-size:13px;text-align:center}
.access-perms{grid-column:1/-1;display:flex;gap:4px 12px;flex-wrap:wrap}
@media(max-width:600px){.access-grid{grid-template-columns:minmax(70px,1fr) repeat(3,48px);gap:4px}.access-grid>strong{font-size:11px}.access-grid>div{overflow-wrap:anywhere}}
.sum-options{display:flex;flex-wrap:wrap;gap:4px 12px}.sum-sources{padding:4px 8px;border-bottom:1px solid var(--line)}.sum-sources summary{font-size:13px;color:var(--a)}
.order-heading small{margin-left:auto;padding-right:10px}
.order-item .check{flex:1;flex-wrap:wrap;column-gap:9px;row-gap:0}
.order-item .check small{font-size:11px;width:100%;margin-left:27px}
.order-item .check span{flex:1}
.order-handle{border:0;background:transparent;display:grid;grid-template-columns:repeat(2,4px);gap:3px;place-content:center;cursor:grab;touch-action:none;width:36px;min-height:40px;padding:0;flex:none;color:var(--muted);user-select:none}
.order-handle:disabled{opacity:.15;cursor:default}
.order-handle i{display:block;width:4px;height:4px;background:currentColor;border-radius:50%}
.order-list{display:grid;gap:12px}

dialog.display-editor{width:min(1020px,96vw)}
.display-editor .body{gap:10px;padding:12px}
.display-editor .order-room{padding:5px;min-width:0}
.display-editor .order-list{grid-template-columns:minmax(0,1fr)}
.display-editor .order-heading{display:flex;align-items:center;padding-right:6px}
.display-editor .order-heading h3{margin:0;padding:0}
.display-editor .order-heading small{margin-left:auto}
.display-editor .order-item{display:grid;grid-template-columns:32px minmax(110px,1fr) repeat(4,54px) repeat(3,62px) 57px 58px 42px;gap:2px;align-items:center;min-height:44px}
.display-editor .order-item+.order-item{border-top:1px solid var(--line)}
.display-editor .order-item:hover{background:var(--soft)}
.display-editor .order-item .check{justify-content:center;flex-wrap:nowrap;min-height:36px;margin:0;padding:4px;gap:4px}
.display-editor .order-item .check span{display:none}
.display-editor .order-item .order-handle{width:32px;min-height:36px}
.display-editor .channel-name{font-weight:550;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}
.display-editor .column,.display-editor .empty-cell,.display-editor .scene-mark{font-size:12px;text-align:center;color:var(--muted)}
.display-editor .scene-mark.granted{color:var(--a);font-weight:650}
.display-editor .order-item.column-head{min-height:30px}
.display-editor .column-head .column:nth-child(2){text-align:left}
.display-editor .profile-actions{gap:6px;flex-wrap:wrap}
.display-editor .profile-actions select{width:auto;max-width:175px}
.display-editor .profile-actions button,.display-editor .profile-actions select,.display-editor .order-item button{min-height:34px;padding:4px 8px;font-size:13px}
.display-editor .sum-options{padding:6px 0}
.display-editor .order-item .icon{min-width:32px;width:34px}
.display-editor .column[title]{cursor:help}
.display-editor .profile-tools{background:var(--soft);border-radius:10px;padding:8px 10px}
.display-editor .profile-tools summary{cursor:pointer;font-weight:550}
.display-editor .order-item .check.locked{opacity:.6}
.display-editor .order-item .check.locked::after{content:'·';font-weight:bold}
@media(max-width:850px){
 .display-editor .order-item{grid-template-columns:26px minmax(106px,1fr) repeat(4,43px) repeat(3,50px) 45px 47px 34px}
 .display-editor .column,.display-editor .scene-mark{font-size:11px}
}
@media(max-width:695px){
 .display-editor .order-item{grid-template-columns:24px minmax(64px,1fr) repeat(4,32px) 32px}
 .display-editor .order-item .wide-cell{display:none}
 .display-editor .order-item .order-handle{width:24px}
 .display-editor .order-item .check{padding:2px}
 .display-editor .body{padding:7px}
 .display-editor .channel-name{font-size:13px}
 .display-editor .order-heading small{display:none}
 .display-editor .order-item .icon{margin:0}
 .display-editor .order-item .channel-name.granted::before{content:'★ ';color:var(--a)}
}
.order-list.moving{cursor:grabbing;user-select:none}
.moving .order-handle{cursor:grabbing}
.order-source{background:var(--soft);outline:1px dashed var(--a);border-radius:9px}
.order-before{box-shadow:0 -3px var(--a)}
.order-after{box-shadow:0 3px var(--a)}
.paired-head,.paired-row{display:flex;align-items:center;gap:8px;padding:6px 12px}
.paired-head{font-size:13px;font-weight:600;color:var(--muted);background:var(--soft)}
.paired-row{flex-wrap:wrap;border-bottom:1px solid var(--line)}
.paired-row .grow{min-width:100px;overflow-wrap:anywhere}
.paired-row small{display:block}
.paired-row button{font-size:13px;padding:5px 8px;min-height:36px}
@media(max-width:680px){.paired-row{padding:6px;gap:4px}.paired-row button{font-size:12px;padding:5px}}
`;
const E = (tag, text, cls) => {
  const n = document.createElement(tag);
  if (text !== undefined) n.textContent = text;
  if (cls) n.className = cls;
  return n
};
const div = cls => E('div', undefined, cls);
const add = (n, ...children) => {
  n.append(...children);
  return n
};
const icon = name => {
  const n = E('ha-icon');
  n.setAttribute('icon', 'mdi:' + name);
  n.setAttribute('aria-hidden', 'true');
  return n
};
function btn(text, fn, cls = '', symbol) {
  const n = E('button', undefined, cls);
  n.type = 'button';
  if (symbol) n.append(icon(symbol));
  if (text) n.append(document.createTextNode(text));
  n.onclick = fn;
  return n
}
function ib(symbol, title, fn) {
  const n = btn('', fn, 'icon', symbol);
  n.title = title;
  n.setAttribute('aria-label', title);
  return n
}
function input(value = '', placeholder = '') {
  const n = E('input');
  n.value = value;
  n.placeholder = placeholder;
  n.maxLength = 100;
  return n
}
function select(entries, value, label) {
  const n = E('select');
  n.setAttribute('aria-label', label);
  for (const [v, t] of entries) {
    const o = E('option', t);
    o.value = v;
    n.append(o)
  }
  if (value !== undefined) n.value = value;
  return n
}
const field = (label, n) => add(E('label', undefined, 'field'), E('span', label), n);
const clone = x => structuredClone(x);
const eq = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const supports = (t, s) => t.scope === 'both' || t.scope === s;
const scopes =
    [['iot', 'Nur IoT-Geräte'], ['display', 'Nur Anzeigegeräte'], ['both', 'Beide']];
const scopeName = s => scopes.find(x => x[0] === s)?.[1];
const compare = (a, b) => a.localeCompare(b, 'de', {numeric: true, sensitivity: 'base'});
const valid = s => s.length > 0 && [...s].length <= 100 && s === s.trim() &&
    !/[\u0000-\u001f\u007f-\u009f]/u.test(s);
const rid = () => 'i' +
    Array.from(crypto.getRandomValues(new Uint8Array(12)), v => v.toString(16).padStart(2, '0'))
        .join('');
const ruleKey = r => JSON.stringify(r);
function resolve(model) {
  const tags = new Map(model.tags.map(t => [t.id, t])), cache = new Map(), active = new Set(),
        out = new Map();
  let work = 0;
  function expand(ref, side, depth = 0) {
    if (!ref.startsWith('t:'))
      return new Set(ref.startsWith(side === 'iot' ? 'e:' : 'd:') ? [ref.slice(2)] : []);
    const t = tags.get(ref.slice(2)), k = side + ref;
    if (!t) throw Error('Unbekanntes Tag.');
    if (!supports(t, side)) return new Set();
    if (active.has(k) || depth > 64) throw Error('Zyklische oder zu tief verschachtelte Metatags.');
    if (cache.has(k)) return cache.get(k);
    active.add(k);
    const result = new Set();
    for (const m of t.members)
      for (const id of expand(m, side, depth + 1)) result.add(id);
    active.delete(k);
    cache.set(k, result);
    return result;
  }
  const visiting = new Set(), done = new Set();
  function check(t, depth = 0) {
    if (visiting.has(t.id) || depth > 64)
      throw Error('Zyklische oder zu tief verschachtelte Metatags.');
    if (done.has(t.id)) return;
    visiting.add(t.id);
    for (const m of t.members)
      if (m.startsWith('t:')) {
        const child = tags.get(m.slice(2));
        if (!child) throw Error('Unbekanntes Tag.');
        check(child, depth + 1)
      }
    visiting.delete(t.id);
    done.add(t.id)
  }
  for (const t of model.tags) check(t);
  for (const rule of model.rules) {
    const left = expand(rule[0], 'iot'), right = expand(rule[1], 'display');
    work += left.size * right.size;
    if (work > 262144) throw Error('Zu viele aufgelöste Regelzuordnungen.');
    for (const d of right) {
      if (!out.has(d)) out.set(d, new Map());
      const map = out.get(d);
      for (const e of left) {
        if (!map.has(e)) map.set(e, []);
        map.get(e).push(rule)
      }
    }
  }
  return out;
}
function material(layout, map) {
  const pages = clone(layout), seen = new Set();
  for (const p of pages)
    p.items = p.items.filter(i => {
      if (!map?.has(i.entity_id)) return false;
      seen.add(i.entity_id);
      return true
    });
  for (const eid of map?.keys() || []) {
    if (seen.has(eid)) continue;
    let p = pages.find(p => p.name === 'Übersicht');
    if (!p) {
      p = {name: 'Übersicht', items: []};
      pages.push(p)
    }
    p.items.push({entity_id: eid})
  }
  return pages.filter(p => p.items.length)
}
// A standalone REST reading has no HA device identity. Never merge by name or IP.
const REST_GROUP = 'iris:standalone-rest';
const isRestReading = item =>
  !item.areaId && item.key.startsWith('e:sensor.') && item.family === 'rest';

class IrisMatrix extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({mode: 'open'});
    this.busy = false;
    this.dirty = false;
    this.paired = [];
    this.opened = new Set();
    this.folded = new Set([JSON.stringify([0, 'area', REST_GROUP])]);
    this.displayMode = 'family';
    this.tab = '';
    this.side = 0;
    this.dialogs = [];
    this.leave = e => {
      if (this.dirty || this.dialogs.length) {
        e.preventDefault();
        e.returnValue = true
      }
    };
    this.refresh = () => {
      if (this.isConnected && this.ha && !document.hidden && !this.busy && !this.dirty &&
          !this.dialogs.length)
        this.request()
    };
    this.main = E('main');
    const head = div('head');
    this.tagButton = btn('Tags bearbeiten', () => this.tags(), 'tagBtn', 'tag-outline');
    const menu =
        ib('menu', 'Menü öffnen',
           () => this.dispatchEvent(
               new CustomEvent('hass-toggle-menu', {bubbles: true, composed: true})));
    menu.classList.add('nav');
    this.pair = btn('Koppeln', () => this.pairDialog(), 'pairBtn', 'link-variant');
    this.pair.setAttribute('aria-label', 'Gerät koppeln');
    head.append(menu, E('h1', 'Iris'), this.tagButton, this.pair);
    this.search = input('', 'Gerät, Raum, ID oder Tag suchen');
    this.search.type = 'search';
    this.search.setAttribute('aria-label', 'Geräte suchen');
    this.search.oninput = () => this.draw();
    this.reload = ib('refresh', 'Neu laden', () => this.request());
    const tools = add(div('bar'), add(div('search'), icon('magnify'), this.search), this.reload);
    this.mobile = div('mobile bar');
    this.boxes = [];
    this.lists = [];
    this.headers = [];
    const grid = div('grid');
    for (let i = 0; i < 2; i++) {
      const name = i ? 'Anzeigegeräte' : 'Smart-Home-Geräte';
      this.mobile.append(btn(i ? 'Anzeigen' : 'Smart Home', () => {
        this.side = i;
        this.switchSide()
      }));
      const box = E('section', undefined, 'box'), header = div('bar'), list = div('list');
      list.tabIndex = 0;
      list.setAttribute('role', 'region');
      list.setAttribute('aria-label', name);
      header.append(E('h2', name, 'grow'), E('small'));
      box.append(header);
      if (i) {
        const modes = div('display-mode');
        modes.setAttribute('role','group');
        modes.setAttribute('aria-label','Anzeigegeräte gruppieren');
        for (const [mode, title] of [['family','Familie'],['group','Gruppe']]) {
          const choice = btn(title, () => {
            this.displayMode = mode;
            for (const b of modes.children) {
              b.classList.toggle('on',b===choice);
              b.setAttribute('aria-pressed',String(b===choice))
            }
            this.tab = '';
            this.draw()
          }, mode===this.displayMode?'on':'');
          choice.setAttribute('aria-pressed',String(mode===this.displayMode));
          modes.append(choice)
        }
        header.append(modes);
        this.tabs = div('tabs');
        this.tabs.setAttribute('aria-label', 'Gerätefamilien');
        box.append(this.tabs)
      }
      box.append(list);
      grid.append(box);
      this.boxes.push(box);
      this.lists.push(list);
      this.headers.push(header.querySelector('small'));
      header.prepend(icon(i ? 'monitor-multiple' : 'home-automation'))
    }
    this.status = div('status');
    this.status.setAttribute('role', 'status');
    this.error = div('error');
    this.error.setAttribute('role', 'alert');
    this.discard = btn('Verwerfen', () => this.reset());
    this.save = btn('Speichern', () => this.review(), 'primary', 'content-save-outline');
    const foot = add(div('foot'), this.status, this.discard, this.save);
    this.main.append(head, tools, this.mobile, grid, this.error, foot);
    this.shadowRoot.append(E('style', CSS), this.main);
    this.switchSide();
    this.actions();
  }
  set hass(v) {
    const first = !this.ha;
    const changed = !first && (this.ha.areas !== v.areas || this.ha.entities !== v.entities || this.ha.devices !== v.devices);
    this.ha = v;
    if (changed) this.registryPending = true;
    if (first || changed) this.refresh()
  }
  connectedCallback() {
    window.addEventListener('beforeunload', this.leave);
    window.addEventListener('focus', this.refresh);
    document.addEventListener('visibilitychange', this.refresh);
    this.refresh()
  }
  disconnectedCallback() {
    window.removeEventListener('beforeunload', this.leave);
    window.removeEventListener('focus', this.refresh);
    document.removeEventListener('visibilitychange', this.refresh)
  }
  switchSide() {
    this.boxes.forEach((b, i) => {
      b.classList.toggle('off', i !== this.side);
      const n = this.mobile.children[i];
      n.classList.toggle('on', i === this.side);
      n.setAttribute('aria-pressed', String(i === this.side))
    })
  }
  actions() {
    this.save.disabled = this.discard.disabled = this.busy || !this.dirty;
    this.pair.disabled = this.tagButton.disabled = this.busy || !this.data?.displays.length;
    this.reload.disabled = this.busy || this.dirty;
    this.main.inert = this.busy;
    this.main.setAttribute('aria-busy', String(this.busy))
  }
  async request(save = false) {
    if (this.busy || !this.ha || (!save && this.dirty)) return;
    this.busy = true;
    this.registryPending = false;
    this.actions();
    this.error.textContent = '';
    this.status.textContent = save ? 'Wird gespeichert …' : 'Wird geladen …';
    try {
      const msg = {type: 'irispico/matrix/' + (save ? 'save' : 'get')};
      if (save)
        Object.assign(
            msg,
            {revision: this.data.revision, iris: this.lightPayload(), profiles: this.profiles()});
      const data = await this.ha.callWS(msg);
      this.install(data);
      this.refreshPaired();
      if (!save && new URLSearchParams(location.search).get('koppeln') === '1' && !this.autoPair &&
          data.displays.length) {
        this.autoPair = true;
        this.pairDialog();
      }
      if (save) this.status.textContent = 'Änderungen gespeichert.'
    } catch (e) {
      this.error.textContent = e?.message || 'Verbindung fehlgeschlagen. Bitte erneut versuchen.';
      this.status.textContent = this.dirty ? 'Entwurf erhalten.' : ''
    } finally {
      this.busy = false;
      this.actions();
      if (this.registryPending) this.refresh()
    }
  }
  install(data) {
    this.data = data;
    this.model = clone(data.iris);
    this.layout = new Map(data.displays.map(d => [d.id, clone(d.pages)]));
    this.displays = new Map(data.displays.map(d => [d.id, d]));
    this.entities = new Map(data.entities.map(e => [e.id, e]));
    this.devices = new Map();
    for (const e of data.entities) {
      if (!this.devices.has(e.device))
        this.devices.set(
            e.device, {key: e.device, name: e.device_name, family: e.family, items: []});
      this.devices.get(e.device).items.push(e)
    }
    this.base = new Map(data.displays.map(
        d => [d.id, new Map(d.pages.flatMap(p => p.items.map(i => [i.entity_id, []])))]));
    this.change()
  }
  reset() {
    if (!this.data || this.busy) return;
    this.install(this.data);
    this.dirty = false;
    this.request()
  }
  displayAreas(d,all=false) {
    const ids=material(this.layout.get(d.id),this.effective.get(d.id))
      .flatMap(p=>p.items.map(i=>i.entity_id));
    const visible=new Set(ids);
    const entries=ids.map(id=>this.entities.get(id));
    if(all) entries.push(...this.data.entities.filter(e=>!visible.has(e.id)));
    const groups=this.byArea(entries,false);
    return groups.map(area=>({...area,selected:area.items.filter(e=>visible.has(e.id))}))
      .sort((a,b)=>Number(!a.selected.length)-Number(!b.selected.length)||Number(!a.id)-Number(!b.id))
  }
  reordered() {
    return this.data.displays.filter(d=>!eq(this.layout.get(d.id),d.pages))
  }
  profiles() {
    return Object.fromEntries(this.data.displays.map(
        d => [d.id, material(this.layout.get(d.id), this.effective.get(d.id))]))
  }
  change() {
    this.effective = resolve(this.model);
    const profiles = this.profiles();
    this.dirty = !eq(this.model, this.data.iris) ||
        this.data.displays.some(d => !eq(profiles[d.id], d.pages));
    const [a, r] = this.count(this.base, this.effective);
    this.status.textContent = this.dirty ?
        !a && !r ?
        (!eq(this.model.meters,this.data.iris.meters) ? 'Entwurf · Verbrauchsanzeige geändert' : !eq(this.model.lights, this.data.iris.lights) ? 'Entwurf · Lichtfreigaben geändert' :
                                                         this.reordered().length ? 'Entwurf · Reihenfolge geändert' : 'Entwurf · Belegung unverändert') :
        `Entwurf · ${a} hinzugefügt · ${r} entfernt` :
        'Keine offenen Änderungen';
    this.error.textContent = '';
    this.actions();
    this.draw()
  }
  count(before, after) {
    let a = 0, r = 0;
    for (const d of this.data.displays) {
      const x = before.get(d.id), y = after.get(d.id);
      for (const k of x?.keys() || [])
        if (!y?.has(k)) r++;
      for (const k of y?.keys() || [])
        if (!x?.has(k)) a++
    }
    return [a, r]
  }
  target(d) {
    return this.data.displays.some(x => x.id !== d.id && x.name === d.name) ?
        `${d.name} · ${d.display_id}` :
        d.name
  }
  label(ref, m = this.model) {
    const id = ref.slice(2);
    if (ref.startsWith('t:')) return m.tags.find(t => t.id === id)?.name || 'Unbekanntes Tag';
    if (ref.startsWith('d:')) {
      const d = this.displays.get(id);
      return d ? this.target(d) : id
    }
    const e = this.entities.get(id);
    return e ? `${e.name} · ${id}` : id
  }
  origin(rule, m = this.model) {
    const [s, d] = rule;
    return [
      s.startsWith('t:') ? this.label(s, m) : 'Direkt', d.startsWith('t:') ? this.label(d, m) : ''
    ].filter(Boolean)
        .join(' → ')
  }
  ruleText(r, m = this.model) {
    return this.label(r[0], m) + ' → ' + this.label(r[1], m)
  }
  diff(before, after, oldModel = this.model, newModel = this.model, remaining = true) {
    const node = div('stack');
    let changes = 0;
    for (const d of this.data.displays) {
      const x = before.get(d.id) || new Map(), y = after.get(d.id) || new Map(),
            lines = div('delta');
      for (const e of new Set([...x.keys(), ...y.keys()])) {
        const prev = x.get(e), next = y.get(e), label = this.label('e:' + e);
        if (!prev)
          lines.append(
              E('div', '+ ' + label + ' · ' + next.map(r => this.origin(r, newModel)).join(', '),
                'plus'));
        else if (!next)
          lines.append(E('div', '− ' + label, 'minus'));
        else if (
            remaining && prev.length &&
            (!eq(prev, next) ||
             prev.some(r => this.origin(r, oldModel) !== this.origin(r, newModel))))
          lines.append(
              E('div',
                'Bleibt · ' + label + ' · ' + next.map(r => this.origin(r, newModel)).join(', ')))
      }
      if (lines.childElementCount) {
        changes++;
        node.append(add(div('card'), E('strong', this.target(d)), lines))
      }
    }
    if (!changes) node.append(E('p', 'Keine wirksamen Hinzufügungen oder Entfernungen.'));
    return node
  }
  modal(title, origin = this.shadowRoot.activeElement) {
    const dialog = E('dialog'), body = div('body'), foot = div('foot'), error = div('error'),
          heading = E('h2', title, 'grow');
    error.setAttribute('role', 'alert');
    dialog.setAttribute('aria-label', title);
    const key = origin?.closest('[data-key]')?.dataset.key;
    const close = () => {
      if (!dialog.open) return;
      dialog.close();
      dialog.remove();
      this.dialogs = this.dialogs.filter(x => x !== dialog);
      if (this.registryPending) queueMicrotask(this.refresh);
      let back = origin;
      if (!back?.isConnected && key)
        back = [...this.shadowRoot.querySelectorAll('[data-key]')]
                   .find(x => x.dataset.key === key)
                   ?.querySelector('.title');
      (back?.isConnected ? back : this.dialogs.at(-1)?.querySelector('button') || this.search)
          .focus({preventScroll: true})
    };
    dialog.oncancel = e => {
      e.preventDefault();
      close()
    };
    const fail = msg => {
      error.textContent = msg;
      error.scrollIntoView({block: 'nearest'})
    };
    const header = add(div('bar'), heading, ib('close', 'Schließen', close));
    dialog.append(header, body, error, foot);
    this.shadowRoot.append(dialog);
    this.dialogs.push(dialog);
    dialog.showModal();
    return {
      dialog, body, foot, close, fail, heading, error
    }
  }
  review() {
    const m = this.modal('Änderungen prüfen');
    this.lightReview(m.body);
    for(const d of this.data.displays) {
      const meter=this.model.meters[d.id];
      if(eq(meter,this.data.iris.meters[d.id])) continue;
      const active=Object.keys(meter.sources||{}).length;
      const desc=[meter.home && 'Gesamt',meter.rooms && 'Räume',meter.power && 'W',meter.today && 'kWh heute'].filter(Boolean).join(' · ');
      m.body.append(add(div('card'),E('strong',this.target(d)+' · Verbrauch'),
        E('p',active && (meter.home || meter.rooms) && (meter.power || meter.today)?desc+' · '+active+(active===1?' Messkanal':' Messkanäle'):'Keine Summen')))
    }
    const old = resolve(this.data.iris);
    for (const [d, items] of this.base)
      for (const e of items.keys()) items.set(e, old.get(d)?.get(e) || []);
    m.body.append(
        E('p', 'Wirksame Änderungen je Anzeigegerät.'),
        this.diff(this.base, this.effective, this.data.iris, this.model));
    for (const d of this.reordered()) {
      const card=add(div('card'),E('strong',this.target(d)+' · Reihenfolge im Pico-Menü'));
      for(const area of this.displayAreas(d))
        card.append(E('p',area.name+' · '+area.items.map(e=>e.name).join(' → ')));
      m.body.append(card)
    }
    if (['tags', 'groups', 'rules'].some(k => !eq(this.model[k], this.data.iris[k])))
      m.body.append(E('p', 'Tags, Regeln oder eigene Gruppierungen werden ebenfalls gespeichert.'));
    m.foot.append(btn('Zurück', m.close), btn('Jetzt speichern', () => {
                    m.close();
                    this.request(true)
                  }, 'primary'))
  }
  byArea(entities,alphabetical=true) {
    const groups = new Map();
    for (const e of entities) {
      const id=e.area_id || '';
      if (!groups.has(id)) groups.set(id,{id,name:e.area || 'Ohne Raum',items:[]});
      groups.get(id).items.push(e)
    }
    return alphabetical ? [...groups.values()].sort((a,b)=>compare(a.name,b.name)) : [...groups.values()]
  }
  draw() {
    if (!this.data) return;
    const q = this.search.value.trim().toLocaleLowerCase('de');
    const match = values => values.join(' ').toLocaleLowerCase('de').includes(q);
    const parents = new Map();
    if (q)
      for (const tag of this.model.tags)
        for (const member of tag.members) {
          if (!parents.has(member)) parents.set(member, []);
          parents.get(member).push(tag);
        }
    const tagsFor = refs => {
      const seen = new Set(refs), names = [];
      for (const ref of seen)
        for (const t of parents.get(ref) || []) {
          if (seen.has('t:' + t.id)) continue;
          seen.add('t:' + t.id);
          names.push(t.name);
        }
      return names;
    };
    const left = [...this.devices.values()].flatMap(item=>
      this.byArea(item.items).map(area=>({...item,area:area.name,areaId:area.id,items:area.items}))
    ).sort((a,b)=>compare(a.name,b.name));
    const right = this.data.displays.map(d => ({...d, key: 'd:' + d.id}));
    for (let side = 0; side < 2; side++) {
      const list = this.lists[side], scroll = list.scrollTop, groups = new Map(),
            mode = side ? this.displayMode : 'area', all = side ? right : left;
      let count = 0, readings = 0;
      for (const item of all) {
        const refs = side ? [item.key] : item.items.map(e => 'e:' + e.id);
        const group = side ? this.model.groups[item.key] || '' : '';
        const rest = !side && isRestReading(item);
        const name = rest ? 'REST-Sensoren' : mode === 'area' ? item.area || 'Ohne Raum' : mode === 'family' ? (item.family === 'template' ? 'Vorlagen' : item.family) :
                                         group || 'Ohne Gruppe';
        const values = [item.name, item.key, item.family, name, group, ...tagsFor(refs)];
        if (side)
          values.push(
              ...this.paired.filter(p=>p.entry_id===item.id).map(p=>p.label),
              item.display_id,
              ...[...(this.effective.get(item.id)?.keys() || [])].map(e => this.label('e:' + e)));
        else {
          for (const e of item.items)
            values.push(
                e.id, e.name, e.area,
                ...this.data.displays.filter(d => this.effective.get(d.id)?.has(e.id))
                    .map(d => d.name))
        }
        if (!match(values)) continue;
        if (rest) readings++;
        else count++;
        const bucket = side ? name : rest ? REST_GROUP : item.areaId;
        if (!groups.has(bucket)) groups.set(bucket, []);
        groups.get(bucket).push(item)
      }
      list.replaceChildren();
      this.headers[side].textContent = side ? String(count) :
        count+(count===1?' Gerät':' Geräte')+' · HA';
      const caption = key=>side ? key : key === REST_GROUP ? 'REST-Sensoren' : groups.get(key)[0].area;
      let names = [...groups.keys()].sort((a,b)=>compare(caption(a),caption(b)));
      if (!side && readings) names = [...names.filter(n=>n!==REST_GROUP), REST_GROUP];
      if (side && mode === 'family' && names.includes('Pico'))
        names = ['Pico', ...names.filter(n => n !== 'Pico')];
      if (side) {
        this.tabs.setAttribute('aria-label',mode==='family'?'Gerätefamilien':'Eigene Gruppen');
        this.tabs.replaceChildren();
        if (!names.includes(this.tab)) this.tab = names[0] || '';
        for (const name of names) {
          const key = JSON.stringify([side, mode, name]);
          const active = name === this.tab, folded = this.folded.has(key);
          const b = btn(name + ' · ' + groups.get(name).length, () => {
            if (active && !folded)
              this.folded.add(key);
            else
              this.folded.delete(key);
            this.tab = name;
            this.draw();
            [...this.tabs.children].find(x => x.dataset.group === key)?.focus();
          }, active ? 'on' : '', active && !folded ? 'chevron-down' : 'chevron-right');
          b.dataset.group = key;
          b.setAttribute('aria-pressed', String(active));
          b.setAttribute('aria-expanded', String(active && !folded));
          this.tabs.append(b);
        }
        this.tabs.hidden = !names.length;
        names = names.filter(n => n === this.tab)
      }
      for (const name of names) {
        const searchRest = !side && name === REST_GROUP && q;
        const key = JSON.stringify([side, searchRest ? 'search' : mode, name]), fold = this.folded.has(key);
        const group = groups.get(name);
        const b = btn(`${caption(name)} · ${group.length}`, () => {
          if (fold)
            this.folded.delete(key);
          else
            this.folded.add(key);
          this.draw();
          [...list.querySelectorAll('.section')].find(x => x.dataset.group === key)?.focus()
        }, 'section', fold ? 'chevron-right' : 'chevron-down');
        b.dataset.group = key;
        b.setAttribute('aria-expanded', String(!fold));
        if (!side && name && name!==REST_GROUP)
          list.append(add(div('area-header'),b,ib('cog-outline','Raumschaltung · '+caption(name),()=>this.areaRights(name,caption(name)))));
        else if(!side)list.append(b);
        if(side && !fold) this.drawPaired(list,group,match);
        if (!fold)
          for (const item of group) this.row(list, item, side)
      }
      if (!count && !readings)
        list.append(
            E('div',
              q ? 'Keine Treffer.' :
                  side ? 'Noch kein Display eingerichtet.' :
                         'Keine Lichter oder Sensoren vorhanden.',
              'empty'));
      list.scrollTop = scroll;
    }
  }
  row(list, item, side) {
    const key = item.areaId ? JSON.stringify([item.key,item.areaId]) : item.key, open = this.opened.has(key), row = div('row' + (open ? ' open' : ''));
    row.dataset.key = key;
    const toggle = () => {
      if (open)
        this.opened.delete(key);
      else
        this.opened.add(key);
      this.draw();
      const next = [...list.querySelectorAll('.row')].find(n => n.dataset.key === key);
      next?.firstChild.focus({preventScroll: true});
      next?.scrollIntoView({block: 'nearest'})
    };
    const arrow =
        ib(open ? 'chevron-down' : 'chevron-right',
           item.name + (open ? ' schließen' : ' aufklappen'), toggle);
    arrow.setAttribute('aria-expanded', String(open));
    const edit = () => side ? this.profile(item) : this.sourceDialog(item);
    const title = btn(item.name, edit, 'title');
    title.title = item.name;
    const info = side ?
        `${this.effective.get(item.id)?.size || 0} ${
            this.effective.get(item.id)?.size === 1 ? 'Eintrag' : 'Einträge'}` :
        this.data.displays.filter(d => item.items.some(e => this.effective.get(d.id)?.has(e.id)))
                .map(d => this.target(d))
                .join(', ') ||
            'Kein Ziel';
    const summary = E('span', info, 'summary');
    summary.title = info;
    if (!side && info !== 'Kein Ziel') {
      summary.classList.add('has');
      const num =
          this.data.displays.filter(d => item.items.some(e => this.effective.get(d.id)?.has(e.id)))
              .length;
      if (num > 1) {
        summary.append(E('span', num + ' Ziele', 'narrow'));
        summary.firstChild.replaceWith(E('span', info, 'full'))
      }
    }
    const symbol = icon(
        side                                                ? 'monitor-dashboard' :
            item.items.some(e => e.id.startsWith('light.')) ? 'lightbulb-outline' :
            item.items.some(e => e.id.includes('energie'))  ? 'lightning-bolt-outline' :
                                                              'gauge');
    symbol.classList.add('device');
    row.append(
        arrow, symbol, title, summary,
        ib('cog-outline', 'Einstellungen für ' + item.name, () => this.settings(item, side)),
        ib('pencil-outline', 'Bearbeiten · ' + item.name, edit));
    list.append(row);
    if (!open) return;
    const inside = div('inside');
    if (side) {
      inside.append(
          add(div('line'), E('small', item.display_id + ' · ' + item.family, 'grow'),
              btn('Räume', () => this.roomsDialog(item), '', 'floor-plan'),
              btn('Anzeigewerte', () => this.catalogView(item), '', 'eye-outline')));
      const areas = this.displayAreas(item);
      for (const area of areas) {
        inside.append(E('h3', area.name));
        for (const group of this.deviceRows(area)) {
          const primary=group.values.output;
          const values=group.items.map(e=>({power:'W',energy:'kWh',energy_returned:'Rückspeisung'})[e.row_kind]||
            (e===primary?e.light?'Licht':'Ein/Aus':e.name));
          const n=add(div('line'),E('strong',group.name,'grow'),E('small',values.join(' · ')),
            primary?.light?btn('Lichtwerte',()=>this.functions(item,primary)):btn('Sichtbarkeit',()=>this.profile(item)));
          inside.append(n)
        }
      }
      if (!areas.length) inside.append(E('p', 'Noch keine zugeordneten Entitäten.'))
    } else
      for (const e of item.items) inside.append(this.entityEditor(e));
    list.append(inside)
  }
  async refreshPaired() {
    const data=this.data;
    try {
      const result=await this.ha.callWS({type:'irispico/pair/list'});
      if(this.data!==data)return;
      this.paired=result.devices;
      this.pairError=false
    } catch {
      if(this.data!==data)return;
      this.paired=[];
      this.pairError=true
    }
    this.draw()
  }
  drawPaired(list,group,match) {
    const rows=this.paired.filter(p=>group.some(d=>d.id===p.entry_id && match([p.label,d.name,d.family,this.model.groups[d.key]||''])));
    list.append(add(div('paired-head'),E('span','Gekoppelte Geräte','grow'),
      ib('refresh','Kopplungen aktualisieren',()=>this.refreshPaired())));
    for (const device of rows) {
      const d=this.displays.get(device.entry_id);
      const info=add(div('grow'),E('strong',device.label),E('small',this.target(d)));
      list.append(add(div('paired-row'),info,btn('Schreibrechte',()=>this.access(device)),btn('Szenen',()=>this.sceneDialog(device)),btn('Verwalten',()=>this.pairDialog())))
    }
    if(!rows.length) list.append(E('small',this.pairError?'Kopplungen nicht erreichbar.':this.search.value?'Keine passenden Kopplungen.':'Noch keine Geräte gekoppelt.','paired-row'));
    list.append(E('div','Displays','paired-head'))
  }
  async sceneDialog(device) {
    const m=this.modal('Szenen · '+device.label);
    if(this.dirty)return m.fail('Bitte erst Deine Änderungen speichern oder verwerfen.');
    const call=request=>this.ha.callWS({type:'irispico/pair/scenes',device_id:device.id,request});
    let data,slots,number=1,timer,waiting=false,dirty=false;
    const tabs=div('scene-tabs'),editor=div('stack'),runbox=div('card'),note=E('small','');
    note.setAttribute('role','status');
    const fast=E('input');fast.type='checkbox';
    const short=v=>{
      const chars=Array.from(v.normalize('NFC').trim());
      return chars.length>5?chars.slice(0,4).join('')+'.':chars.join('')
    };
    const selected=()=>slots.find(s=>s.slot===number);
    const running=()=>data.run?.status==='running';
    const updateTabs=()=>{
      tabs.replaceChildren();
      for(const i of [1,2,3]){
        const s=slots.find(v=>v.slot===i), active=running() && data.run.slot===i;
        const b=btn(i+'  '+(s?short(s.name)||'…':'–')+(s && data.problems?.[i]?' ⚠':''),()=>{number=i;draw()},number===i?'on':'',active?'play':null);
        b.title=s?.name || 'Freier Platz';
        b.setAttribute('aria-pressed',String(number===i));
        tabs.append(b)
      }
    };
    const apply=async fn=>{
      if(waiting)return;
      waiting=true;
      m.body.inert=m.foot.inert=true;
      try{await fn()}catch(e){m.fail(e.message || 'Stand nicht bestätigt. Bitte erneut öffnen.')}
      finally{waiting=false;m.body.inert=m.foot.inert=false}
    };
    const rename=()=>{dirty=true;updateTabs();updateRun()};
    const save=btn('Speichern',()=>apply(async()=>{
      const next=slots.map(s=>({...s,name:s.name.trim().normalize('NFC')}));
      data=await call({action:'save',revision:data.revision,scenes:next});
      slots=clone(data.scenes);dirty=false;this.registryPending=true;note.textContent='Gespeichert.';m.fail('');draw()
    }),'primary','content-save-outline');
    const play=btn('Starten',()=>apply(async()=>{
      if(running()){
        data=await call({action:'stop',run_id:data.run.run_id})
      }else{
        if(fast.checked && !window.confirm('Alle Schritte werden beschleunigt ausgeführt. Auch angeschlossene Verbraucher schalten. Jetzt starten?'))return;
        data=await call({action:'start',slot:number,fast:fast.checked,revision:data.revision})
      }
      note.textContent='';m.fail('');draw()
    }),'','play');
    const status=E('strong','');
    const speed=add(E('label',undefined,'check'),fast,E('span','Schnelltest · 15 Minuten in 5 Sekunden · schaltet die gewählten Geräte'));
    const updateRun=()=>{
      const run=data.run, active=running();
      const names={completed:'Fertig',stopped:'Gestoppt',running:'Läuft',manual:'Manuell geändert',changed:'Zuordnung geändert',locked:'Gesperrt',unconfirmed:'Nicht bestätigt',revoked:'Widerrufen',busy:'Belegt'};
      status.textContent=run?'Taste '+run.slot+' · '+names[run.status]+' · '+run.completed+' / '+run.total:'Keine Szene aktiv';
      save.disabled=(!dirty && !Object.keys(data.problems||{}).length) || active;
      editor.inert=active;
      if(active && play.parentElement!==m.foot) m.foot.prepend(play);
      if(!active && play.parentElement===m.foot) status.parentElement.append(play);
      fast.disabled=active;
      play.disabled=!active && (dirty || !data.slots.some(s=>s.slot===number));
      play.replaceChildren(icon(active?'stop':'play'),document.createTextNode(active?'Stopp':fast.checked?'Schnelltest starten':'Starten'));
      play.classList.toggle('danger',active);
      if(dirty)note.textContent='Vor dem Start Änderungen speichern.'
    };
    fast.onchange=updateRun;
    const preset=(morning)=>{
      const eid=
        Object.keys(data.options).find(id=>!morning || data.options[id].includes('helligkeit'));
      if(!eid)return;
      slots.push({slot:number,name:morning?'Morgenroutine':'Szene '+number,
        steps:morning?[10,30,75,100].map((value,i)=>({minute:i*15,entity_id:eid,function:'helligkeit',value})):
          [{minute:0,entity_id:eid,function:'ein_aus',value:true}]});
      dirty=true;draw()
    };
    const draw=()=>{
      editor.replaceChildren();
      updateTabs();
      const s=selected(), targets=Object.keys(data.options);
      const access=btn('Schreibrechte öffnen',()=>{
        if(dirty)return m.fail('Bitte erst speichern oder den Entwurf schließen.');
        m.close();this.access(device)
      });
      if(s && data.problems?.[number]){
        const warn=add(div('note'),E('strong','Diese Taste ist auf dem Pico ausgeblendet.'));
        for(const issue of data.problems[number])warn.append(E('p',issue));
        warn.append(access);editor.append(warn)
      }
      if(!s){
        const presets=div('line');
        if(!targets.length)presets.append(access);
        if(targets.length)presets.append(btn('Szene anlegen',()=>preset(false),'','plus'));
        if(targets.some(id=>data.options[id].includes('helligkeit')))
          presets.append(btn('Morgenroutine',()=>preset(true),'','weather-sunset-up'));
        editor.append(E('p',targets.length?'Dieser Platz ist frei. Unbelegte Tasten bleiben auf dem Pico ausgeblendet.':'Erteile unter Schreibrechte für das Ziel Ein/Aus und Szene. Die Morgenroutine braucht zusätzlich Helligkeit.'),presets);
        updateRun();return
      }
      const name=input(s.name);name.maxLength=80;
      const preview=E('strong',short(s.name),'scene-key');
      name.oninput=()=>{s.name=name.value;preview.textContent=short(s.name);rename()};
      editor.append(add(div('line'),add(E('label',undefined,'field grow'),E('span','Szenenname'),name),field('Pico',preview)));
      editor.append(E('small','Minuten ab Start in aufsteigender Folge. Gleiche Zeiten laufen nacheinander. Stopp lässt erreichte Werte bestehen.'));
      for(const [index,step] of s.steps.entries()){
        const minute=input(String(step.minute));minute.type='number';minute.min='0';minute.max='1440';minute.step='1';
        minute.oninput=()=>{step.minute=minute.valueAsNumber;rename()};
        const choices=targets.map(id=>[id,(this.entities.get(id)?.name||id)+" · "+id]);
        if(!targets.includes(step.entity_id))choices.push([step.entity_id,'Nicht freigegeben']);
        const target=select(choices,step.entity_id,'Gerät '+(index+1));
        target.onchange=()=>{step.entity_id=target.value;step.function='ein_aus';step.value=true;dirty=true;draw()};
        const opts=[['on','Ein'],['off','Aus']];
        if(data.options[step.entity_id]?.includes('helligkeit'))opts.push(['dim','Helligkeit']);
        const dim=step.function==='helligkeit';
        if(dim && opts.length===2)opts.push(['dim','Gesperrt']);
        const op=select(opts,dim?'dim':step.value?'on':'off','Aktion '+(index+1));
        op.onchange=()=>{step.function=op.value==='dim'?'helligkeit':'ein_aus';step.value=op.value==='dim'?50:op.value==='on';dirty=true;draw()};
        const val=input(dim?String(step.value):'');val.type='number';val.min='1';val.max='100';val.disabled=!dim;
        val.oninput=()=>{step.value=val.valueAsNumber;rename()};
        const del=ib('minus-circle-outline','Schritt '+(index+1)+' entfernen',()=>{s.steps.splice(index,1);dirty=true;draw()});
        del.disabled=s.steps.length===1;
        editor.append(add(div('scene-step'),field('Min.',minute),field('Gerät',target),field('Aktion',op),field('%',val),del))
      }
      const plus=btn('Schritt hinzufügen',()=>{s.steps.push({...s.steps.at(-1)});dirty=true;draw()},'','plus');
      plus.disabled=s.steps.length>=24;
      const clear=btn('Taste leeren',()=>{slots=slots.filter(v=>v!==s);dirty=true;draw()},'danger','delete-outline');
      editor.append(add(div('line'),plus,clear));
      updateRun()
    };
    m.body.append(E('p','Die drei Tasten gelten nur für diese Kopplung. Helligkeit kann Licht einschalten. Ein erneuter Tastendruck stoppt die noch ausstehenden Schritte.'),tabs,editor,runbox,note);
    runbox.append(add(div('line'),status,play),speed);
    m.foot.append(btn('Schließen',m.close),save);
    try{
      data=await call({action:'get'});slots=clone(data.scenes);
      number=data.run?.status==='running'?data.run.slot:slots[0]?.slot||1;
      draw()
    }catch(e){return m.fail(e.message||'Szenen nicht verfügbar.')}
    const poll=async()=>{
      if(!m.dialog.open)return;
      if(!waiting && !document.hidden && this.dialogs.at(-1)===m.dialog){
        const prior=data;
        try{
          const fresh=await call({action:'get'});
          if(!waiting && prior===data && m.dialog.open){
            if(fresh.revision!==data.revision){
              if(dirty) m.fail('Rechte oder Szenen geändert. Bitte neu öffnen.');
              else {data=fresh;slots=clone(data.scenes);draw()}
            } else if(!eq(fresh.run,data.run)){
              data.run=fresh.run;updateRun();updateTabs()
            }
          }
        }catch(e){play.disabled=true;note.textContent='Status nicht verfügbar. Bitte erneut öffnen.'}
      }
      if(m.dialog.open)timer=setTimeout(poll,running()?1000:3500)
    };
    timer=setTimeout(poll,1000);
    m.dialog.addEventListener('close',()=>clearTimeout(timer),{once:true})
  }
  async areaRights(aid,name){
    const m=this.modal('Raumschaltung · '+name);
    if(this.dirty)return m.fail('Bitte erst Deine Änderungen speichern oder verwerfen.');
    const body=div('stack');
    m.body.append(E('p','Pro gekoppeltem Gerät aktivieren. Nur Ziele mit Ein/Aus und Raum folgen dem Raumschalter. Die Auswahl wird sofort gespeichert.'),body);
    m.foot.append(btn('Fertig',m.close));
    const refresh=async()=>{
      body.replaceChildren();
      try{
        const {devices}=await this.ha.callWS({type:'irispico/pair/list'});
        for(const device of devices){
          const call=(action,extra={})=>this.ha.callWS({type:'irispico/access',device_id:device.id,action,...extra});
          const {revision,targets,areas}=await call('get');
          const items=Object.entries(targets).filter(([,t])=>t.area_id===aid);
          if(!items.length)continue;
          const box=E('input');box.type='checkbox';box.checked=areas.includes(aid);
          const details=items.filter(([,t])=>t.room && !t.missing).map(([id,t])=>t.name+' · '+id);
          const card=add(div('card'),add(E('label',undefined,'check'),box,E('strong',device.label)),
            E('small',details.length?'Mit dem Raum schalten':'Keine Ziele ausgewählt. Unter Schreibrechte den Haken Raum setzen.'));
          for(const text of details)card.append(E('small',text,'wrap'));
          body.append(card);
          box.onchange=async()=>{
            body.inert=true;
            try{
              await call('area',{area_id:aid,revision,enabled:box.checked});
              this.registryPending=true;
              m.fail('');await refresh()
            }catch(e){box.checked=!box.checked;m.fail(e.message||'Speichern fehlgeschlagen.')}
            finally{body.inert=false}
          }
        }
        if(!body.children.length)body.append(E('p','Diesem Raum ist noch kein schaltbares Gerät eines gekoppelten Displays zugeordnet.'))
      }catch(err){m.fail(err.message||'Raumrechte nicht verfügbar.')}
    };
    await refresh()
  }
  async access(device) {
    const m=this.modal('Schreibrechte · '+device.label);
    const ws=(action,extra={})=>this.ha.callWS({type:'irispico/access',device_id:device.id,action,...extra});
    let busy=false;
    const commit=async(action,extra)=>{
      if(busy)return;
      busy=true;
      try{
        await ws(action,extra);
        m.close();
        if(!this.dirty)await this.request();
        this.status.textContent=action==='lock'?'Schreibzugriff gesperrt.':'Schreibrechte gespeichert.'
      }catch(err){
        m.fail(err?.message||'Speichern fehlgeschlagen.')
      }finally{busy=false}
    };
    m.foot.append(btn('Alles sperren',()=>commit('lock')),btn('Abbrechen',m.close));
    if(this.dirty)return m.fail('Bitte erst den Entwurf speichern oder verwerfen. Du kannst sofort sperren.');
    m.body.append(E('p','Ein/Aus erlaubt die Einzelsteuerung. Raum und Szene sind getrennte Freigaben. Aktiviere den Raum zusätzlich links am Zahnrad. „Alles sperren“ erhält den Lesezugriff.'));
    try {
      const {revision,targets,areas}=await ws('get');
      if(!m.dialog.open)return;
      const names=this.lightNames(),boxes=[],extras=[];
      const selectAll=btn('Alle Einzelrechte auswählen',()=>{
        for(const b of boxes)b.box.checked=true;
        for(const b of extras)b.sync()
      });
      m.body.append(add(div('line'),selectAll,E('small','Raum und Szene bleiben bei der Sammelauswahl unverändert.')));
      const groups=new Map();
      for(const [eid,t] of Object.entries(targets)){
        const key=t.area_id||'';
        if(!groups.has(key))groups.set(key,[]);
        groups.get(key).push([eid,t])
      }
      for(const [key,items] of groups){
        const heading=add(div('access-grid'),E('b',(items[0][1].area||'Ohne Raum')+(key?(areas.includes(key)?' · aktiv':' · inaktiv'):'')));
        for(const text of ['Ein/Aus','Raum','Szene'])heading.append(E('strong',text));
        m.body.append(heading);
        for(const [eid,t] of items){
          const title=add(div(''),E('strong',t.name),E('small',eid));
          const row=add(div('card access-grid'),title);
          const check=(name,selected)=>{
            const box=E('input');box.type='checkbox';box.checked=!!selected;
            box.setAttribute('aria-label',t.name+' · '+name);
            return box
          };
          if(t.missing)title.append(E('small','Fehlt. Speichern entfernt die Rechte.'));
          else if(!Object.keys(t.specs).length)title.append(E('small','Erst am Display Lichtwerte freigeben.'));
          if(!t.missing && t.specs.ein_aus){
            const power=check('Ein/Aus',t.allow.includes('ein_aus')),room=check('Raum',t.room),scene=check('Szene',t.scene);
            boxes.push({eid,f:'ein_aus',box:power});
            const sync=()=>{
              room.disabled=!power.checked||!key;scene.disabled=!power.checked;
              if(room.disabled)room.checked=false;
              if(scene.disabled)scene.checked=false
            };
            power.onchange=sync;sync();extras.push({eid,room,scene,sync});
            for(const box of [power,room,scene])row.append(add(E('label',undefined,'check'),box))
          }else for(let i=0;i<3;i++)row.append(E('strong','–'));
          const more=div('access-perms');
          if(!t.missing)for(const f of Object.keys(t.specs)){
            if(f==='ein_aus')continue;
            const box=check(names[f],t.allow.includes(f));
            boxes.push({eid,f,box});
            more.append(add(E('label',undefined,'check'),box,E('span',names[f])))
          }
          if(more.children.length)row.append(more);
          m.body.append(row)
        }
      }
      selectAll.disabled=!boxes.length;
      if(boxes.length)m.foot.append(btn('Schreibrechte speichern',()=>{
        const grants={};
        for(const {eid,f,box} of boxes)if(box.checked)(grants[eid]||=[]).push(f);
        const selected=k=>extras.filter(b=>b[k].checked).map(b=>b.eid);
        commit('save',{revision,grants,rooms:selected('room'),scenes:selected('scene')})
      },'primary'))
    }catch(err){m.fail(err?.message||'Schreibrechte nicht verfügbar.')}
  }
  pairDialog() {
    const m = this.modal('Gerät koppeln');
    const ws = (verb, args = {}) => this.ha.callWS({type: 'irispico/pair/' + verb, ...args});
    const code = input('', 'XXXX-XXXX');
    code.autocomplete = 'off';
    code.spellcheck = false;
    code.maxLength = 9;
    code.className = 'pair-code';
    code.autocapitalize = 'characters';
    const target = select(
        [['', 'Display wählen'], ...this.data.displays.map(d => [d.id, this.target(d)])], '',
        'Display');
    const label = input('', 'z. B. Lesegerät');
    label.maxLength = 40;
    label.autocomplete = 'off';
    const notice = E('p', '', 'pair-status');
    notice.setAttribute('role', 'status');
    const devices = div('stack');
    const refresh = async () => {
      try {
        const data = await ws('list');
        if(!eq(this.paired,data.devices)||this.pairError){
          this.paired=data.devices;
          this.pairError=false;
          this.draw()
        }
        devices.replaceChildren();
        for (const device of data.devices) {
          const d = this.displays.get(device.entry_id);
          const info =
              add(div('grow'), E('strong', device.label),
                  E('p', d ? this.target(d) : 'Display entfernt'));
          const revoke = btn('Widerrufen', () => {
            const confirm = this.modal('Zugriff widerrufen');
            confirm.body.append(
                E('strong', device.label),
                E('p',
                  'Dieses Gerät kann danach keine Werte mehr abrufen. Eine erneute Verbindung erfordert einen neuen Code.'));
            const ok = btn('Zugriff widerrufen', async () => {
              ok.disabled = true;
              try {
                await ws('revoke', {device_id: device.id});
                confirm.close();
                notice.textContent = 'Zugriff widerrufen.';
                await refresh();
              } catch (err) {
                ok.disabled = false;
                confirm.fail(err?.message || 'Widerruf fehlgeschlagen.')
              }
            }, 'danger');
            confirm.foot.append(btn('Abbrechen', confirm.close), ok);
          }, 'danger');
          devices.append(add(div('line'), info, revoke));
        }
        if (!data.devices.length) devices.append(E('p', 'Noch keine Geräte gekoppelt.'));
      } catch (err) {
        devices.replaceChildren(E('p', 'Geräteliste konnte nicht geladen werden.', 'error'))
      }
    };
    let busy = false;
    const decide = async accept => {
      if (busy) return;
      const clean = code.value.toUpperCase().replace(/[- ]/g, '');
      if (!/^[A-Z0-9]{8}$/.test(clean)) {
        code.focus();
        return m.fail('Bitte den achtstelligen Code vom Gerät eingeben.')
      }
      if (accept && !target.value) {
        target.focus();
        return m.fail('Bitte das freizugebende Display wählen.')
      }
      if (accept && !label.value.trim()) {
        label.focus();
        return m.fail('Bitte dem Gerät einen Namen geben.')
      }
      const req = {user_code: clean.slice(0, 4) + '-' + clean.slice(4)};
      if (accept) Object.assign(req, {entry_id: target.value, label: label.value.trim()});
      busy = true;
      m.error.textContent = '';
      notice.textContent = '';
      for (const field of [code, target, label, approve, deny]) field.disabled = true;
      try {
        await ws(accept ? 'approve' : 'deny', req);
        code.value = '';
        target.value = '';
        label.value = '';
        notice.textContent = accept ?
            'Bestätigt. Das Gerät holt den Zugang beim nächsten Abruf ab.' :
            'Anfrage abgelehnt.';
        await refresh();
      } catch (err) {
        m.fail(err?.message || 'Code konnte nicht geprüft werden.')
      } finally {
        busy = false;
        for (const field of [code, target, label, approve, deny]) field.disabled = false;
      }
    };
    const approve = btn('Kopplung bestätigen', () => decide(true), 'primary', 'link-variant');
    const deny = btn('Ablehnen', () => decide(false), 'danger');
    m.body.append(
        E('p',
          'Starte die Kopplung auf einem lokalen Iris-Client. Bestätige nur einen Code, den Du selbst am Gerät siehst.',
          'note'),
        field('Gerätecode', code),
        add(div('line'), field('Display', target), field('Gerätename', label)),
        E('small',
          'Neue Kopplungen dürfen zunächst nur lesen. Für die Steuerung nutze „Schreibrechte“ direkt an der Kopplung.'),
        add(div('foot'), deny, approve), notice,
        add(div('line'), E('h3', 'Gekoppelte Geräte', 'grow'),
            ib('refresh', 'Geräteliste aktualisieren', refresh)),
        devices);
    m.foot.append(btn('Fertig', m.close));
    code.focus();
    let count = 0;
    const timer = setInterval(() => {
      if (m.dialog.open && !busy && !document.hidden && this.dialogs.at(-1) === m.dialog &&
          ++count <= 120)
        refresh()
    }, 3000);
    m.dialog.addEventListener('close', () => {
      code.value = '';
      clearInterval(timer)
    }, {once: true});
    refresh();
  }
  async roomsDialog(display) {
    const m=this.modal('Räume · '+this.target(display));
    if (this.dirty) return m.fail('Bitte erst Deine Änderungen speichern oder verwerfen.');
    const content=div('stack'), status=E('small','Bereiche werden geladen …');
    const link=E('a','Bereiche in Home Assistant öffnen','ha-areas');
    link.href='/config/areas/dashboard';
    link.target='_blank';
    link.rel='noopener';
    m.body.append(E('p','Home Assistant bestimmt die Räume. Hier siehst Du die für dieses Display freigegebenen Geräte.'),status,content);
    m.foot.append(link,btn('Schließen',m.close,'primary'));
    let timer;
    const update=async()=>{
      if (!m.dialog.open) return;
      if (!document.hidden && this.dialogs.at(-1)===m.dialog) {
        try {
          const {preview:v}=await this.ha.callWS({type:'irispico/home',entry_id:display.id});
          if (!m.dialog.open) return;
          const nodes=[];
          const values=x=>[ ['power_w','W'],['today_kwh','kWh heute'] ].map(([k,u])=>{
            const metric=x[k];
            const partial=metric?.status==='unbekannt' && metric.value===null && Number.isFinite(metric.partial?.value);
            const f=partial?metric.partial:metric;
            const value=Number.isFinite(f?.value)?f.value.toLocaleString('de-DE',{maximumFractionDigits:3}):'–';
            return value+' '+u+(partial?'*':'')+(f?.status==='veraltet'?' (alt)':'')
          }).join(' · ');
          nodes.push(add(div('card'),E('strong','Gesamt · '+values(v.home))));
          for(const room of v.rooms) {
            nodes.push(add(div('card'),E('h3',room.name+' · '+values(room)),E('span',room.devices.map(e=>e.name).join(' · '),'wrap')))
          }
          content.replaceChildren(...nodes);
          status.textContent=v.rooms.length?'':'Noch keine Geräte für dieses Display.';
          status.hidden=!!v.rooms.length
        } catch(e) {
          content.replaceChildren();
          status.hidden=false;
          status.textContent='Bereiche nicht verfügbar. Neuer Versuch in fünf Sekunden.'
        }
      }
      if(m.dialog.open)timer=setTimeout(update,5000)
    };
    m.dialog.addEventListener('close',()=>clearTimeout(timer),{once:true});
    await update()
  }
  catalogView(d) {
    const m = this.modal('Anzeigewerte · ' + this.target(d));
    const status = E('small', 'Werte werden geladen …'), content = div('stack');
    status.setAttribute('role', 'status');
    m.body.append(status, content);
    let running = false, timer = null, failures = 0;
    const update = async () => {
      if (running || !m.dialog.open) return;
      clearTimeout(timer);
      running = true;
      refresh.disabled = true;
      try {
        const data = await this.ha.callWS({type: 'irispico/catalog/get', entry_id: d.id});
        if (!m.dialog.open) return;
        const rows = document.createDocumentFragment();
        let page = '';
        for (const v of [...data.items].sort((a,b)=>compare(a.seite,b.seite))) {
          if (v.seite !== page) {
            page = v.seite;
            rows.append(E('h3', page))
          }
          const card = div('card');
          card.append(E('strong', v.anzeige));
          const parts = Object.values(v.werte);
          const ages = parts.map(x => x.alter_s).filter(Number.isFinite);
          const notes = [];
          if (ages.length) notes.push('Meldung vor ' + Math.max(...ages) + ' s');
          if (parts.some(x => x.status === 'unbekannt')) notes.push('Wert unbekannt');
          if (notes.length) card.append(E('small', notes.join(' · ')));
          rows.append(card);
        }
        if (!data.items.length) rows.append(E('p', 'Keine gespeicherten Zuordnungen.'));
        content.replaceChildren(rows);
        failures = 0;
        status.textContent = 'Gespeicherte Ansicht · Abruf ' +
            new Date(data.erstellt).toLocaleTimeString('de-DE') + ' · Alter zum Abrufzeitpunkt';
      } catch (err) {
        if (!m.dialog.open) return;
        if (err?.code &&
            !['connection_lost', 'not_connected', 'timeout', 1, 2, 3].includes(err.code)) {
          content.replaceChildren();
          status.textContent = err.message || 'Keine Anzeige verfügbar.';
        } else {
          status.textContent = content.childElementCount ?
              'Letzter Stand · Verbindung wird erneut geprüft …' :
              'Verbindung wird erneut geprüft …';
          timer = setTimeout(update, Math.min(15000, 1500 * 2 ** Math.min(4, failures++)));
        }
      } finally {
        running = false;
        refresh.disabled = false;
      }
    };
    const refresh = btn('Aktualisieren', update, 'primary', 'refresh');
    m.foot.append(btn('Schließen', m.close), refresh);
    m.dialog.addEventListener('close', () => clearTimeout(timer), {once: true});
    update();
  }
  functions(d, e) {
    const m = this.modal('Funktionsfreigaben');
    m.body.append(add(div('light-title'), E('h3', this.target(d)+' · '+e.name), E('small', e.id)));
    const stop = text => {
      m.body.append(E('p', text, 'note'));
      m.foot.append(btn('Schließen', m.close))
    };
    if (!e.id.startsWith('light.')) {
      stop(e.id.startsWith('switch.')?'Ein/Aus erlaubst Du unter Gekoppelte Geräte → Schreibrechte.':'Messwerte sind nur lesbar.');
      return
    }
    if (!this.effective.get(d.id)?.has(e.id)) {
      stop('Bitte die Lampe diesem Display zuerst zuweisen.');
      return
    }
    if (e.missing) {
      stop('Die Lampe ist nicht verfügbar. Gespeicherte Freigaben bleiben geschützt.');
      return
    }
    const caps = e.light, available = caps?.functions || [];
    if (!available.length) {
      stop('Für diese Lampe sind keine unterstützten Lichtfunktionen bekannt.');
      return
    }
    const names = this.lightNames();
    const empty = () => ({anzeigen: [], pruefen: []});
    const draft = clone(this.model.lights?.[d.id]?.[e.id] || empty());
    const revision = this.data.revision;
    const range = `${caps.min_kelvin}–${caps.max_kelvin} K`;
    const grid = div('light-grid');
    grid.append(E('strong', 'Funktion'), E('strong', 'Anzeigen'));
    const preview = div('light-preview');
    preview.setAttribute('aria-live', 'polite');
    m.body.append(E(
        'p',
        'Die Auswahl bestimmt, welche Lichtwerte das Display lesen darf.',
        'note'));
    const paint = () => {
      preview.replaceChildren(E('strong', label));
      for (const id of available) {
        if (!draft.anzeigen.includes(id)) continue;
        const line = div('');
        Object.assign(line.style, {
          display: 'flex',
          flexWrap: 'wrap',
          gap: '5px 12px',
          justifyContent: 'space-between',
          alignItems: 'center'
        });
        line.append(E('span', names[id]));
        if (id === 'ein_aus') line.append(E('span', '○  /  ●'));
        if (id === 'helligkeit') line.append(E('span', '0–100 %'));
        if (id === 'weisslicht') {
          const scale = div('');
          scale.style.flexBasis = '100%';
          const bar = div('');
          Object.assign(bar.style, {
            height: '8px',
            borderRadius: '4px',
            background: 'linear-gradient(90deg,#ffac55,#fff4d8,#bcdcff)'
          });
          scale.append(bar, E('small', `Warm ${caps.min_kelvin} K – kalt ${caps.max_kelvin} K`));
          line.append(scale)
        }
        if (id === 'rgb') {
          const swatch = E('span', 'Rot · Grün · Blau');
          Object.assign(swatch.style, {
            borderBottom: '5px solid transparent',
            borderImage: 'linear-gradient(90deg,#d64040,#36a65b,#3978dc) 1'
          });
          line.append(swatch)
        }
        preview.append(line)
      }
      if (!draft.anzeigen.length) preview.append(E('small', 'Nur Status'))
    };
    for (const id of available) {
      const label = div('');
      label.append(E('span', names[id]));
      if (id === 'weisslicht') label.append(E('br'), E('small', range + ' · warm bis kalt'));
      grid.append(label);
      for (const key of ['anzeigen']) {
        const box = E('input');
        box.type = 'checkbox';
        box.checked = draft[key].includes(id);
        box.style.justifySelf = 'center';
        box.setAttribute(
            'aria-label', names[id] + ' anzeigen');
        box.onchange = () => {
          draft[key] = available.filter(v => v === id ? box.checked : draft[key].includes(v));
          paint()
        };
        grid.append(box)
      }
    }
    paint();
    const demo = div('light-demo');
    demo.append(E('small', 'Displayvorschau'), preview);
    m.body.append(grid, demo);
    m.foot.append(btn('Abbrechen', m.close), btn('In Entwurf übernehmen', () => {
                    if (this.busy || this.data.revision !== revision ||
                        !this.effective.get(d.id)?.has(e.id)) {
                      m.fail('Der Stand hat sich geändert. Bitte das Fenster erneut öffnen.');
                      return
                    }
                    const lights = this.model.lights ||= {};
                    if (draft.anzeigen.length || draft.pruefen.length) {
                      (lights[d.id] ||= {})[e.id] = clone(draft)
                    } else if (lights[d.id]) {
                      delete lights[d.id][e.id];
                      if (!Object.keys(lights[d.id]).length) delete lights[d.id]
                    }
                    m.close();
                    this.change()
                  }, 'primary'))
  }
  lightNames() {
    return {
      ein_aus: 'Ein/Aus', helligkeit: 'Helligkeit', weisslicht: 'Weißtemperatur', rgb: 'RGB-Farbe'
    }
  }
  lightPayload() {
    const payload = clone(this.model);
    const lights = {};
    for (const [did, items] of Object.entries(payload.lights || {})) {
      const assigned = this.effective.get(did);
      if (!assigned) continue;
      for (const [eid, grant] of Object.entries(items)) {
        if (!assigned.has(eid) || !eid.startsWith('light.')) continue;
        if (!grant.anzeigen.length && !grant.pruefen.length) continue;
        (lights[did] ||= {})[eid] = grant
      }
    }
    payload.lights = lights;
    return payload
  }
  lightReview(body) {
    const before = this.data.iris.lights || {}, after = this.lightPayload().lights;
    const names = this.lightNames();
    const list = values => values?.length ? values.map(id => names[id]).join(', ') : 'keine';
    const section = div('');
    let count = 0;
    for (const d of this.data.displays) {
      const old = before[d.id] || {}, next = after[d.id] || {};
      const ids = new Set([...Object.keys(old), ...Object.keys(next)]);
      for (const eid of ids) {
        const a = old[eid], b = next[eid];
        if (eq(a, b)) continue;
        count++;
        const item = E('details');
        item.open = true;
        item.append(
            E('summary', this.target(d) + ' · ' + (this.entities.get(eid)?.name || eid)),
            E('small', eid));
        if (!this.effective.get(d.id)?.has(eid)) {
          item.append(E('p', 'Letzte Zuordnung entfernt. Alle Lichtfreigaben entfallen.'))
        }
        for (const [key, title] of [['anzeigen', 'Anzeige']]) {
          if (!eq(a?.[key] || [], b?.[key] || []))
            item.append(E('p', `${title} · ${list(a?.[key])} → ${list(b?.[key])}`))
        }
        section.append(item)
      }
    }
    if (count)
      body.append(
          E('h3', 'Vorgemerkte Lichtfreigaben'),
          E('p', 'Die Freigabe betrifft ausschließlich die Anzeige.',
            'note'),
          section)
  }
  focusEditor(e) {
    const area = this.dialogs.at(-1) || this.main;
    const box = [...area.querySelectorAll('[data-entity]')].find(x => x.dataset.entity === e.id);
    box?.querySelector('select:enabled,button:enabled')?.focus({preventScroll: true})
  }
  visibility(d,e,refresh,byDisplay=false) {
    const src='e:'+e.id, dest='d:'+d.id;
    const rules=this.effective.get(d.id)?.get(e.id) || [];
    const inherited=rules.some(([a,b])=>a!==src || b!==dest);
    const c=E('input');
    c.type='checkbox';
    c.checked=!!rules.length;
    c.disabled=e.missing || inherited;
    const name=byDisplay ? e.name : this.target(d);
    c.setAttribute('aria-label',e.name+' auf '+this.target(d)+' anzeigen');
    c.onchange=()=>{
      if (c.checked) this.model.rules.push([src,dest]);
      else this.model.rules=this.model.rules.filter(([a,b])=>a!==src || b!==dest);
      refresh();
      const scope=this.dialogs.at(-1) || this.main;
      [...scope.querySelectorAll('input')].find(input=>input.getAttribute('aria-label')===c.getAttribute('aria-label'))?.focus({preventScroll:true})
    };
    return add(E('label',undefined,'check'),c,E('span',name+(inherited?' · über Tag':'')))
  }
  entityEditor(e, refresh = () => this.change()) {
    const box = div('entity'), src = 'e:' + e.id;
    box.dataset.entity = e.id;
    box.append(E('strong', e.name), E('small', [e.area, e.id].filter(Boolean).join(' · ')));
    if (e.missing) box.append(E('small', 'Fehlt · Belegung geschützt', 'error'));
    const targets = div('visible-targets');
    for (const d of this.data.displays) targets.append(this.visibility(d,e,refresh));
    box.append(targets);
    const chips = div('chips');
    for (const r of this.model.rules.filter(r => r[0] === src && r[1].startsWith('t:'))) {
      const b = btn(this.label(r[1]), () => {
        this.model.rules = this.model.rules.filter(x => !eq(x, r));
        refresh();
        this.focusEditor(e)
      }, 'chip', 'close');
      b.disabled = e.missing;
      b.title = 'Direkte Regel entfernen · ' + this.ruleText(r);
      b.setAttribute('aria-label', this.label(r[1]) + ' entfernen');
      chips.append(b)
    }
    const options = [
      ...this.model.tags.filter(t => supports(t, 'display'))
          .map(t => ['t:' + t.id, 'Benutzergruppe · ' + t.name])
    ].filter(([id]) => !this.model.rules.some(r => r[0] === src && r[1] === id));
    const pick =
        select([['', '+ Ziel hinzufügen'], ...options], '', 'Ziel hinzufügen für ' + e.name);
    pick.disabled = e.missing || !options.length;
    pick.onchange = () => {
      if (pick.value) {
        this.model.rules.push([src, pick.value]);
        refresh();
        this.focusEditor(e)
      }
    };
    if (options.length) chips.append(pick);
    if (chips.childElementCount) box.append(chips);
    for (const d of this.data.displays) {
      const rules = this.effective.get(d.id)?.get(e.id);
      if (rules?.some(r=>r[0]!==src || r[1].startsWith('t:')))
        box.append(E('small', this.target(d) + ' · ' + rules.map(r => this.origin(r)).join(', ')))
    }
    return box;
  }
  sourceDialog(item) {
    const m = this.modal(item.name);
    const render = () => {
      m.body.replaceChildren(E(
          'p', 'Wähle die Displays für diese Geräte. Geerbte Ziele änderst Du unter „Tags bearbeiten“.'));
      for (const e of item.items)
        m.body.append(this.entityEditor(e, () => {
          this.change();
          render()
        }))
    };
    render();
    m.foot.append(btn('Fertig', m.close, 'primary'))
  }
  settings(item, side) {
    const m = this.modal('Einstellungen · ' + item.name);
    const group = side ? input(this.model.groups[item.key] || '', 'z. B. Familie') : null;
    if (side) {
      m.body.append(E('p','Gerätefamilie · '+item.family),field('Eigene Gruppe',group));
      const picks = div('chips');
      for (const name of [...new Set(Object.values(this.model.groups))].sort(compare))
        picks.append(btn(name, () => {group.value = name}, 'chip'));
      if (picks.childElementCount) m.body.append(picks)
    } else {
      m.body.append(E('strong','HA-Bereich · '+item.area),
        E('p','Gerätenamen und Bereiche änderst Du in Home Assistant. Tags regeln nur die Sichtbarkeit.'));
      if (!this.model.tags.some(t=>supports(t,'iot'))) {
        for (const e of item.items) m.body.append(E('small',e.name+' · '+e.id));
        m.foot.append(btn('Schließen',m.close,'primary'));
        return
      }
    }
    const refs = side ? [item.key] : item.items.map(e => 'e:' + e.id);
    const checks = [];
    if (this.model.tags.some(t => supports(t, side ? 'display' : 'iot')))
      m.body.append(E('h3', 'Mitglied in'));
    for (const t of this.model.tags.filter(t => supports(t, side ? 'display' : 'iot'))) {
      const line = E('label', undefined, 'check'), c = E('input');
      c.type = 'checkbox';
      const n = refs.filter(r => t.members.includes(r)).length;
      c.checked = n === refs.length;
      c.indeterminate = n > 0 && n < refs.length;
      c.disabled = !side && item.items.some(e => e.missing);
      line.append(c, E('span', t.name + (c.indeterminate ? ' · teilweise' : '')));
      checks.push([t.id, c]);
      m.body.append(line)
    }
    m.foot.append(btn('Abbrechen', m.close), btn('Übernehmen', () => {
                    const v = group?.value.trim();
                    if (v && !valid(v)) return m.fail('Ungültiger Gruppenname.');
                    const next = clone(this.model);
                    if (v)
                      next.groups[item.key] = v;
                    else if (side)
                      delete next.groups[item.key];
                    for (const [id, c] of checks) {
                      if (c.indeterminate || c.disabled) continue;
                      const t = next.tags.find(t => t.id === id);
                      t.members = c.checked ? [...new Set([...t.members, ...refs])] :
                                              t.members.filter(r => !refs.includes(r))
                    }
                    this.propose(next, m)
                  }, 'primary'))
  }
  propose(next, m, uses = [], after) {
    try {
      const eff = resolve(next);
      if (eq(next, this.model)) {
        m.close();
        after?.();
        return
      }
      const apply = () => {
        this.model = next;
        this.change();
        m.close();
        after?.()
      };
      const changed = this.data.displays.some(d => {
        const a = this.effective.get(d.id) || new Map(), b = eff.get(d.id) || new Map();
        return a.size !== b.size || [...a].some(([k, r]) => !eq(r, b.get(k)))
      });
      if (!changed && !uses.length) {
        apply();
        return
      }
      const p = this.modal('Auswirkungen prüfen');
      if (uses.length) {
        p.body.append(E('h3', 'Betroffene Verwendungen'));
        for (const s of uses) p.body.append(E('div', s, 'wrap'))
      }
      p.body.append(this.diff(this.effective, eff, this.model, next));
      p.foot.append(btn('Zurück', p.close), btn('In Entwurf übernehmen', () => {
                      p.close();
                      apply()
                    }, 'primary'))
    } catch (e) {
      m.fail(e.message)
    }
  }
  tags() {
    const m = this.modal('Tags bearbeiten');
    const render = () => {
      m.body.replaceChildren();
      const presets = div('presets');
      for (const [title, ico, help] of [
               ['Benutzergruppe', 'account-group-outline', 'Displays bündeln'],
               ['Tag', 'tag-outline', 'Bereich wählen']]) {
        const b = btn('', () => this.tagEdit(null, render, title), '', ico);
        b.append(add(div('stack'), E('strong', title), E('small', help)));
        b.setAttribute('aria-label', title + ' anlegen');
        presets.append(b)
      }
      m.body.append(E('h3', 'Neu anlegen'), presets);
      if (this.model.tags.length) m.body.append(E('h3', 'Meine Tags'));
      for (const t of this.model.tags) {
        const line = div('line');
        line.append(
            add(div('grow'), E('strong', t.name),
                E('p',
                  scopeName(t.scope) + ' · ' + t.members.length +
                      (t.members.length === 1 ? ' Mitglied' : ' Mitglieder'))),
            ib('pencil-outline', 'Tag bearbeiten · ' + t.name, () => this.tagEdit(t, render)),
            ib('delete-outline', 'Tag entfernen · ' + t.name, () => this.deleteTag(t, render)));
        m.body.append(line)
      }
      m.body.append(
          E('h3', 'Zuordnungsregeln'),
          E('p',
            'Verbinde Geräte oder Tags mit einem Display oder einer Benutzergruppe. Die Räume übernimmt Iris aus Home Assistant.'),
          btn('Regel hinzufügen', () => this.ruleEdit(null, render), 'primary', 'plus'));
      for (const r of this.model.rules) {
        const line = div('line');
        line.append(
            E('span', this.ruleText(r), 'grow wrap'),
            ib('pencil-outline', 'Regel bearbeiten', () => this.ruleEdit(r, render)),
            ib('delete-outline', 'Regel entfernen', () => {
              const next = clone(this.model);
              next.rules = next.rules.filter(x => !eq(x, r));
              const p = this.modal('Regel entfernen');
              p.body.append(
                  E('p', this.ruleText(r)),
                  this.diff(this.effective, resolve(next), this.model, next));
              p.foot.append(btn('Abbrechen', p.close), btn('Entfernen', () => {
                              this.model = next;
                              this.change();
                              p.close();
                              render()
                            }, 'danger'))
            }));
        m.body.append(line)
      }
    };
    render();
    m.foot.append(btn('Fertig', m.close, 'primary'))
  }
  uses(t) {
    const ref = 't:' + t.id;
    return [
      ...t.members.map(r => 'Mitglied · ' + this.label(r)),
      ...this.model.tags.filter(x => x.members.includes(ref)).map(x => 'Enthalten in · ' + x.name),
      ...this.model.rules.filter(r => r.includes(ref)).map(r => this.ruleText(r))
    ]
  }
  deleteTag(t, render) {
    const next = clone(this.model), ref = 't:' + t.id;
    next.tags = next.tags.filter(x => x.id !== t.id);
    for (const x of next.tags) x.members = x.members.filter(r => r !== ref);
    next.rules = next.rules.filter(r => !r.includes(ref));
    const m = this.modal('Tag entfernen · ' + t.name), uses = this.uses(t);
    m.body.append(E('h3', 'Betroffene Verwendungen'));
    for (const s of uses) m.body.append(E('div', s, 'wrap'));
    if (!uses.length) m.body.append(E('p', 'Keine Verwendungen.'));
    m.body.append(this.diff(this.effective, resolve(next), this.model, next));
    m.foot.append(btn('Abbrechen', m.close), btn('Tag entfernen', () => {
                    this.model = next;
                    this.change();
                    m.close();
                    render()
                  }, 'danger'))
  }
  tagEdit(old, render, kind = 'Tag') {
    const
        m = this.modal(old ? 'Tag bearbeiten' : kind + ' anlegen'),
        name = input(
            old?.name || '',
            ({Benutzergruppe: 'Familie', Tag: 'Name'})[kind]),
        scope = select(
            scopes,
            old?.scope ||
                (kind === 'Benutzergruppe' ? 'display' :
                     kind === 'Tag'        ? 'both' :
                                             'iot'),
            'Geltungsbereich'),
        query = input('', 'Mitglieder suchen'), pick = div('pick'),
        members = new Set(old?.members || []), id = old?.id || rid();
    query.type = 'search';
    query.setAttribute('aria-label', 'Mitglieder suchen');
    const candidates = () => {
      const entries = [];
      if (scope.value !== 'display')
        for (const e of this.data.entities)
          entries.push(
              ['e:' + e.id, [...new Set([e.device_name, e.name, e.id])].join(' · '), e.missing]);
      if (scope.value !== 'iot')
        for (const d of this.data.displays)
          entries.push(['d:' + d.id, 'Anzeige · ' + this.target(d), false]);
      for (const t of this.model.tags)
        if (t.id !== id && (scope.value === 'both' || supports(t, scope.value)))
          entries.push(['t:' + t.id, 'Tag · ' + t.name, false]);
      return entries
    };
    const update = () => {
      pick.replaceChildren();
      for (const [ref, label, missing] of candidates()) {
        if (!label.toLocaleLowerCase('de').includes(query.value.toLocaleLowerCase('de'))) continue;
        const c = E('input');
        c.type = 'checkbox';
        c.checked = members.has(ref);
        c.disabled = missing;
        c.onchange = () => c.checked ? members.add(ref) : members.delete(ref);
        pick.append(
            add(E('label', undefined, 'check'), c, E('span', label + (missing ? ' · fehlt' : ''))))
      }
      if (!pick.childElementCount) pick.append(E('p', 'Keine passenden Mitglieder.'))
    };
    query.oninput = scope.onchange = update;
    update();
    m.body.append(
        field('Name', name), field('Geltungsbereich', scope), E('h3', 'Mitglieder'), query, pick,
        E('p',
          'Für ganze Geräte unter „Einstellungen“ alle zugehörigen Entitäten gemeinsam aufnehmen. Verschachtelte Tags bleiben dynamisch.'));
    m.foot.append(btn('Abbrechen', m.close), btn('Übernehmen', () => {
                    const value = name.value.trim();
                    if (!valid(value) ||
                        this.model.tags.some(
                            t => t.id !== id &&
                                t.name.toLocaleLowerCase('de') === value.toLocaleLowerCase('de')))
                      return m.fail('Bitte einen eindeutigen Namen mit 1 bis 100 Zeichen wählen.');
                    const allowed = new Set(candidates().map(x => x[0]));
                    const tag = {
                      id,
                      name: value,
                      scope: scope.value,
                      members: [...members].filter(r => allowed.has(r))
                    };
                    const next = clone(this.model);
                    if (old)
                      next.tags[next.tags.findIndex(t => t.id === id)] = tag;
                    else
                      next.tags.push(tag);
                    const ref = 't:' + id;
                    for (const t of next.tags)
                      if (t.scope !== 'both' && !supports(tag, t.scope))
                        t.members = t.members.filter(r => r !== ref);
                    next.rules = next.rules.filter(
                        ([s, d]) => (s !== ref || supports(tag, 'iot')) &&
                            (d !== ref || supports(tag, 'display')));
                    const uses = old && old.scope !== tag.scope ? this.uses(old) : [];
                    this.propose(next, m, uses, render)
                  }, 'primary'));
    name.focus()
  }
  ruleEdit(old, render) {
    const m = this.modal(old ? 'Regel bearbeiten' : 'Regel hinzufügen');
    const sources = [
      ...this.model.tags.filter(t => supports(t, 'iot')).map(t => ['t:' + t.id, 'Tag · ' + t.name]),
      ...this.data.entities.filter(e => !e.missing || old?.[0] === 'e:' + e.id)
          .map(e => ['e:' + e.id, this.label('e:' + e.id)])
    ];
    const targets = [
      ...this.model.tags.filter(t => supports(t, 'display'))
          .map(t => ['t:' + t.id, 'Benutzergruppe · ' + t.name])
    ];
    const s = select(sources, old?.[0], 'Quelle'), d = select(targets, old?.[1], 'Ziel');
    m.body.append(
        field('Quelle · Entität oder Gruppe', s), field('Ziel · Display oder Benutzergruppe', d),
        E('p',
          'Änderungen an den Mitgliedern wirken auf diese Regel. Überschneidungen erzeugen nur einen Eintrag.'));
    m.foot.append(btn('Abbrechen', m.close), btn('Übernehmen', () => {
                    const r = [s.value, d.value], next = clone(this.model);
                    if (!s.value || !d.value) return m.fail('Quelle und Ziel wählen.');
                    if (old) next.rules = next.rules.filter(x => !eq(x, old));
                    if (next.rules.some(x => eq(x, r)))
                      return m.fail('Diese Regel existiert bereits.');
                    next.rules.push(r);
                    this.propose(next, m, [], render)
                  }, 'primary'))
  }
  deviceRows(area) {
    const groups=new Map(),outputs=new Map();
    const seen=new Set(area.selected.map(e=>e.id));
    for(const e of area.items){
      if(!e.row_kind && !e.id.startsWith('light.') && !e.id.startsWith('switch.'))continue;
      if(!outputs.has(e.device))outputs.set(e.device,new Set());
      outputs.get(e.device).add(e.row_id)
    }
    for(const e of area.items){
      const main=e.id.startsWith('light.')||e.id.startsWith('switch.');
      const ids=outputs.get(e.device);
      let key=e.row_id;
      if(!e.row_kind && !main){
        if(ids?.size===1)key=[...ids][0];
        else if(e.device.startsWith('v:'))key=e.device;
        else if(!area.id && e.family==='rest')key=REST_GROUP
      }
      if(!groups.has(key))groups.set(key,{id:key,name:key===REST_GROUP?'REST-Sensoren':e.device_name||e.name,
        items:[],selected:[],values:{},others:[]});
      const g=groups.get(key);
      g.items.push(e);
      if(seen.has(e.id))g.selected.push(e);
      if(e.row_kind||main){
        g.name=e.row_name||e.name;
        g.values[main?'output':e.row_kind]=e
      }else g.others.push(e)
    }
    for(const group of groups.values()){
      if(group.items.length===1 && !group.values.output)group.name=group.items[0].name
    }
    return [...groups.values()]
  }
  profile(d) {
    const m=this.modal('Sichtbarkeit · '+this.target(d));
    m.dialog.classList.add('display-editor');
    const note=E('small','','grow');
    note.setAttribute('role','status');
    const list=div('order-list');
    const config=this.model.meters[d.id];
    const meter=Object.keys(config).length?clone(config):{home:true,rooms:true,power:true,today:true,sources:{}};
    const updateMeter=()=>{this.model.meters[d.id]=clone(meter);this.change()};
    const toggle=(label,checked,change)=>{
      const box=E('input');box.type='checkbox';box.checked=checked;
      box.onchange=()=>{change(box.checked);updateMeter()};
      return add(E('label',undefined,'check'),box,E('span',label))
    };
    const options=div('sum-options');
    for(const [k,name] of Object.entries({home:'Gesamtverbrauch',rooms:'Raumverbrauch',power:'Leistung (W)',today:'Heute (kWh)'}))
      options.append(toggle(name,meter[k],on=>meter[k]=on));
    const reset=btn('Messauswahl löschen',()=>{meter.sources={};updateMeter();render()});
    const settings=add(E('details'),E('summary','Verbrauchsanzeige und Sammelauswahl'),options,
      E('small','Wähle unten je Raum die Messkanäle. Auch ausgeblendete Geräte können zur Summe beitragen. Bei hintereinander angeschlossenen Zählern nur einen auswählen.'),reset);
    settings.classList.add('profile-tools');
    const allMeters=btn('Alle Messkanäle auswählen',()=>{
      meter.sources={};
      for(const e of this.data.entities)if(e.channel && e.area_id)meter.sources[e.channel]=e.area_id;
      updateMeter();render()
    });
    settings.append(allMeters);
    const showAll=btn('Alle Shelly-Lampen und Schaltausgänge anzeigen',()=>{
      for(const e of this.data.entities){
        if(!e.output || e.missing)continue;
        if(!this.effective.get(d.id)?.has(e.id))this.model.rules.push(['e:'+e.id,'d:'+d.id]);
        if(e.light?.functions.length){
          const lights=(this.model.lights[d.id]||={});
          lights[e.id]={anzeigen:[...e.light.functions],pruefen:lights[e.id]?.pruefen||[]}
        }
      }
      this.change();render();
      note.textContent='Anzeige im Entwurf. Nach dem Speichern Schreibrechte an der Kopplung wählen.'
    });
    settings.append(showAll);
    const clients=this.paired.filter(c=>c.entry_id===d.id);
    let device=clients[0],sceneStatus=null;
    const actions=div('line profile-actions'),summary=E('small','','grow');
    const open=fn=>{
      if(this.dirty)return m.fail('Bitte zuerst über Fertig und Speichern den Entwurf übernehmen.');
      m.close();fn()
    };
    const shortcuts=async()=>{
      if(!device)return;
      const selected=device;
      sceneStatus=null;
      summary.textContent='Szenen werden geladen …';
      try{
        const data=await this.ha.callWS({type:'irispico/pair/scenes',device_id:selected.id,request:{action:'get'}});
        if(device!==selected || !m.dialog.open)return;
        sceneStatus=data;
        const count=data.slots.length,blocked=data.scenes.length-count;
        summary.textContent=count+' von 3 Tasten sichtbar'+(blocked?' · '+blocked+' gesperrt':
          Object.keys(data.options).length?'':' · Noch kein Gerät für Szenen freigegeben');
        render()
      }catch(err){if(device===selected)summary.textContent='Szenenstatus nicht verfügbar.'}
    };
    if(device){
      const picker=select(clients.map(v=>[v.id,v.label]),device.id,'Kopplung für Szenen');
      picker.onchange=()=>{device=clients.find(v=>v.id===picker.value);shortcuts();render()};
      actions.append(picker,summary,btn('Schreibrechte',()=>open(()=>this.access(device))),
        btn('Szenen bearbeiten',()=>open(()=>this.sceneDialog(device)),'primary'))
    }else actions.append(E('small','Für die Szenentasten zuerst ein Gerät mit diesem Display koppeln.'));
    m.body.append(actions,settings,E('small','Pro Ausgang eine Zeile. W und kWh zeigen Leistung und Zählerstand. R steht für Rückspeisung. Weitere Werte und HA-Kennungen findest Du über die drei Punkte.'),list);
    m.foot.append(note,btn('Fertig',m.close,'primary'));
    let cancel=null;
    m.dialog.addEventListener('close',()=>cancel?.(),{once:true});
    const render=()=>{
      cancel?.();
      const scroll=m.body.scrollTop;
      list.replaceChildren();
      const stale=Object.entries(meter.sources).filter(([key,area])=>!this.data.entities.some(e=>e.channel===key && e.area_id===area));
      if(stale.length)list.append(add(div('card'),E('span','Einige Messquellen lassen sich keinem Bereich zuordnen.'),
        btn('Fehlende Quellen entfernen',()=>{for(const [key] of stale)delete meter.sources[key];updateMeter();render()})));
      const areas=this.displayAreas(d,true);
      for(const area of areas){
        area.groups=this.deviceRows(area);
        area.selected=area.groups.flatMap(g=>g.selected)
      }
      const movable=areas.filter(a=>a.id && a.selected.length);
      const blocked=areas.some(a=>a.selected.some(e=>e.missing));
      if(blocked) note.textContent='Fehlende Geräte schützen die gespeicherte Reihenfolge.';
      const move=(items,from,to,room)=>{
        if(from===to || to<0 || to>=items.length || blocked)return;
        const [item]=items.splice(from,1);
        items.splice(to,0,item);
        const pages=clone(this.layout.get(d.id));
        const oldIds=new Set(pages.flatMap(p=>p.items.map(v=>v.entity_id)));
        for (const e of areas.flatMap(a=>a.selected)) {
          if(oldIds.has(e.id)) continue;
          let page=pages.find(p=>p.name==='Übersicht');
          if(!page){page={name:'Übersicht',items:[]};pages.push(page)}
          page.items.push({entity_id:e.id})
        }
        // Keep aliases, hidden rows and page boundaries. Only permute visible positions.
        const ordered=items.flatMap(a=>a.selected);
        const byId=new Map(pages.flatMap(p=>p.items.map(v=>[v.entity_id,v])));
        const keys=new Set(ordered.map(e=>e.id));
        let next=0;
        for(const page of pages) page.items=page.items.map(v=>
          keys.has(v.entity_id) ? byId.get(ordered[next++].id) : v);
        this.layout.set(d.id,pages);
        this.change();
        render();
        note.textContent=item.name+' · Position '+(to+1);
        const focus=[...list.querySelectorAll('.order-handle')].find(h=>h.dataset.order===(room?'area:':'device:')+item.id);
        focus?.focus({preventScroll:true});
        focus?.scrollIntoView({block:'nearest'})
      };
      const handle=(node,item,items,nodes,room)=>{
        const grip=E('button',undefined,'order-handle');
        grip.type='button';
        grip.dataset.order=(room?'area:':'device:')+item.id;
        grip.title=item.name+' verschieben';
        grip.setAttribute('aria-label',grip.title);
        for(let i=0;i<6;i++)grip.append(E('i'));
        const index=items.indexOf(item);
        grip.disabled=blocked || index<0 || items.length<2;
        if(index>=0) nodes.push(node);
        grip.onkeydown=e=>{
          if(!['ArrowUp','ArrowDown','Home','End'].includes(e.key))return;
          e.preventDefault();
          move(items,index,e.key==='Home'?0:e.key==='End'?items.length-1:index+(e.key==='ArrowUp'?-1:1),room)
        };
        grip.onpointerdown=e=>{
          if(e.button!==0 || !e.isPrimary || cancel || grip.disabled)return;
          e.preventDefault();
          const pid=e.pointerId;
          grip.setPointerCapture(pid);
          let target=index,y=e.clientY,frame=0,started=false;
          const clear=()=>nodes.forEach(n=>n.classList.remove('order-before','order-after'));
          const update=()=>{
            const bounds=m.body.getBoundingClientRect();
            const speed=Math.max(-16,Math.min(16,Math.max(0,y-bounds.bottom+36)-Math.max(0,bounds.top+36-y)));
            if(speed)m.body.scrollTop+=speed;
            let position=0;
            nodes.forEach((n,i)=>{
              const rect=(room?n.firstElementChild:n).getBoundingClientRect();
              if(i!==index && y>rect.top+rect.height/2)position++
            });
            if(position!==target){
              target=position;clear();
              if(target!==index)nodes[target].classList.add(target<index?'order-before':'order-after')
            }
          };
          const tick=()=>{update();frame=requestAnimationFrame(tick)};
          grip.onpointermove=event=>{
            if(event.pointerId!==pid)return;
            y=event.clientY;
            if(!started && Math.abs(y-e.clientY)>4){
              started=true;
              list.classList.add('moving');node.classList.add('order-source');tick()
            }
          };
          cancel=()=>{
            cancelAnimationFrame(frame);
            grip.onpointermove=grip.onpointerup=grip.onpointercancel=grip.onlostpointercapture=null;
            if(grip.hasPointerCapture(pid))grip.releasePointerCapture(pid);
            list.classList.remove('moving');node.classList.remove('order-source');clear();cancel=null
          };
          grip.onpointercancel=grip.onlostpointercapture=cancel;
          grip.onpointerup=event=>{
            if(event.pointerId!==pid)return;
            if(started){y=event.clientY;update()}
            cancel();
            if(started)move(items,index,target,room)
          }
        };
        return grip
      };
      const cards=[];
      for(const area of areas) {
        const card=div('card order-room'), heading=div('order-heading');
        heading.append(handle(card,area,movable,cards,true),E('h3',area.name),E('small',area.groups.filter(g=>g.selected.length).length+' sichtbar'));
        card.append(heading);
        const channels=new Map();
        for(const e of area.items) if(e.channel && (!channels.has(e.channel)||e.quantity==='power')) channels.set(e.channel,e);
        if(area.id && channels.size){
          const selected=()=>[...channels.keys()].filter(k=>meter.sources[k]===area.id);
          const choices=add(E('details',undefined,'sum-sources'),E('summary','Messquellen'));
          const all=toggle('Raumsumme',selected().length>0,on=>{
            for(const k of channels.keys()) if(on)meter.sources[k]=area.id;else delete meter.sources[k];
            render()
          });
          all.firstChild.setAttribute('aria-label',area.name+' · Raumsumme');
          heading.append(all);
          const sync=()=>{
            const n=selected().length;
            choices.firstChild.textContent='Messquellen · '+n+' von '+channels.size;
            all.firstChild.checked=n>0;all.firstChild.indeterminate=n>0&&n<channels.size
          };
          for(const [key,e] of channels)choices.append(toggle(e.name,meter.sources[key]===area.id,on=>{
            if(on)meter.sources[key]=area.id;else delete meter.sources[key];sync()
          }));
          sync();card.append(choices)
        }
        const rows=[],visible=area.groups.filter(g=>g.selected.length);
        const headers=[['',''],['Gerät','Eine Zeile pro Gerät oder Ausgang'],['Gerät','Lampe, Schalter oder einzelnen Sensor anzeigen'],['W','Leistung'],['kWh','Energiebezug'],['R','Rückspeisung in kWh'],['Dimmen','Helligkeit'],['Weiß','Gelb links, Weiß rechts'],['RGB','RGB-Farbe'],['Summe','In die Verbrauchssumme aufnehmen'],['Szene','Freigabe der gewählten Kopplung'],['','Weitere Werte']];
        const columns=div('order-item column-head');
        for(const [i,[text,title]] of headers.entries()){
          const cell=E('span',i===1?'Name':text,'column'+(i>=6&&i<=10?' wide-cell':''));
          cell.title=title;columns.append(cell)
        }
        card.append(columns);
        const refresh=()=>{this.change();render()};
        const empty=()=>E('span','–','empty-cell');
        for(const group of area.groups){
          const {values:v}=group,primary=v.output;
          const name=group.name;
          const label=E('span',name,'channel-name');
          const line=div('order-item');
          line.dataset.channel=group.id;
          label.title=[name,...group.items.map(e=>e.id)].join(' · ');
          line.append(handle(line,group,visible,rows,false),label);
          const permissions=primary&&sceneStatus?.options[primary.id];
          if(permissions){label.classList.add('granted');label.title+=' · Szene freigegeben'}
          const assigned=primary && !!this.effective.get(d.id)?.has(primary.id);
          const valueCell=(e,title,full=false)=>{
            if(!e)return empty();
            const check=this.visibility(d,e,refresh,true);
            const c=check.firstChild;
            c.setAttribute('aria-label',name+' · '+title);
            if(e.light && !c.disabled) c.addEventListener('change',()=>{
              if(c.checked && e.light.functions.includes('ein_aus') && !this.model.lights[d.id]?.[e.id]){
                const lights=this.model.lights[d.id]||={};
                lights[e.id]={anzeigen:['ein_aus'],pruefen:[]};
                refresh()
              }
            });
            check.lastChild.textContent=title;
            check.title=e.id+(c.disabled?e.missing?' · Nicht verfügbar':' · Über Tag zugeordnet':'');
            if(c.disabled) check.classList.add('locked');
            if(full)check.append(E('small',e.id));
            return check
          };
          const lightCell=(f,title)=>{
            if(!primary?.light?.functions.includes(f))return empty();
            const c=E('input');c.type='checkbox';
            c.checked=assigned && !!this.model.lights[d.id]?.[primary.id]?.anzeigen.includes(f);
            c.disabled=!assigned||primary.missing;
            c.setAttribute('aria-label',name+' · '+title);
            c.onchange=()=>{
              const lights=(this.model.lights[d.id]||={});
              const grant=(lights[primary.id]||={anzeigen:[],pruefen:[]});
              grant.anzeigen=primary.light.functions.filter(k=>k===f?c.checked:grant.anzeigen.includes(k));
              if(!grant.anzeigen.length&&!grant.pruefen.length)delete lights[primary.id];
              if(!Object.keys(lights).length)delete this.model.lights[d.id];
              refresh()
            };
            const cell=add(E('label',undefined,'check'),c,E('span',title));
            cell.title=assigned?title+' anzeigen':'Erst die Lampe auswählen';
            return cell
          };
          const channel=v.power?.channel||v.energy?.channel;
          const sumCell=()=>{
            if(!channel)return empty();
            const cell=toggle('In Summe aufnehmen',meter.sources[channel]===area.id,on=>{
              if(on)meter.sources[channel]=area.id;else delete meter.sources[channel];render()
            });
            cell.firstChild.setAttribute('aria-label',name+' · Summe');
            cell.title='In die Verbrauchssumme aufnehmen';
            return cell
          };
          const mark=E('span',!primary||!device?'–':!sceneStatus?'…':permissions?'Ja':'Nein','scene-mark'+(permissions?' granted':''));
          mark.title='Szenenfreigabe der gespeicherten Kopplung';
          const more=()=>{
            const detail=this.modal(name);
            const draw=()=>{
              detail.body.replaceChildren();
              const extra=(e,title)=>{
                if(!e)return;
                const cell=valueCell(e,title,true);
                cell.firstChild.addEventListener('change',draw);
                detail.body.append(cell)
              };
              extra(primary,'Gerät anzeigen');
              extra(v.power,'Leistung · W');extra(v.energy,'Energie · kWh');extra(v.energy_returned,'Rückspeisung · kWh');
              if(primary?.light){
                for(const [f,title] of Object.entries(this.lightNames())){
                  if(!primary.light.functions.includes(f))continue;
                  const cell=lightCell(f,title);
                  cell.firstChild.disabled=primary.missing||!this.effective.get(d.id)?.has(primary.id);
                  cell.firstChild.checked=!cell.firstChild.disabled && !!this.model.lights[d.id]?.[primary.id]?.anzeigen.includes(f);
                  cell.firstChild.addEventListener('change',draw);
                  detail.body.append(cell)
                }
              }
              if(channel)detail.body.append(sumCell());
              if(primary)detail.body.append(E('small',permissions?'Für Szenen freigegeben.':'Für Szenen unter Schreibrechte Ein/Aus und Szene aktivieren.'));
              for(const e of group.others)extra(e,e.name)
            };
            draw();detail.foot.append(btn('Fertig',detail.close,'primary'))
          };
          line.append(valueCell(primary||(group.items.length===1 && group.others[0]),'Gerät'),valueCell(v.power,'Leistung'),valueCell(v.energy,'Energie'),valueCell(v.energy_returned,'Rückspeisung'));
          for(const cell of [lightCell('helligkeit','Dimmen'),lightCell('weisslicht','Weiß'),lightCell('rgb','RGB'),sumCell(),mark]){
            cell.classList.add('wide-cell');line.append(cell)
          }
          const extraButton=ib('dots-horizontal','Weitere Werte · '+name,more);
          if(group.others.some(e=>this.effective.get(d.id)?.has(e.id)))extraButton.classList.add('primary');
          line.append(extraButton);
          card.append(line)
        }
        list.append(card)
      }
      m.body.scrollTop=scroll
    };
    render();shortcuts()
  }
}
if (!customElements.get('irispico-matrix')) customElements.define('irispico-matrix', IrisMatrix);
