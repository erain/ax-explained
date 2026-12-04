"""CSS stylesheet for AX Explained (all 3 modes: Wire Studio, Code Deep Dive, GKE Lab)."""

CSS = r"""
:root{
  --bg:#F5F3EF; --fg:#191615; --rgb:25,22,21;
  --green:#047857; --amber:#B45309; --red:#B42318; --pink:#C83E6F; --blue:#1D4ED8;
  --syn-kw:#9D174D; --syn-str:#047857; --syn-cmt:#6B6560; --syn-num:#B45309; --syn-type:#1D4ED8; --syn-fn:#6D28D9;
  --sans:'Geist','Inter',system-ui,-apple-system,sans-serif;
  --mono:'Geist Mono',ui-monospace,monospace;
  --over:'Fragment Mono','Geist Mono',ui-monospace,monospace;
}
[data-theme="dark"]{
  --bg:#191615; --fg:#F5F3EF; --rgb:245,243,239;
  --green:#34D399; --amber:#FBBF24; --red:#F97066; --pink:#EEA0BB; --blue:#60A5FA;
  --syn-kw:#F472B6; --syn-str:#34D399; --syn-cmt:#8C857F; --syn-num:#FBBF24; --syn-type:#60A5FA; --syn-fn:#C4B5FD;
}
:root{
  --f70:rgba(var(--rgb),.72); --f55:rgba(var(--rgb),.62); --f40:rgba(var(--rgb),.46);
  --f30:rgba(var(--rgb),.30); --f15:rgba(var(--rgb),.14); --f08:rgba(var(--rgb),.07); --f04:rgba(var(--rgb),.035);
}
*{box-sizing:border-box}
html,body{margin:0;height:100%}
body{background:var(--bg);color:var(--fg);font:14px/1.55 var(--sans);-webkit-font-smoothing:antialiased;overflow:hidden}
button{font:inherit;color:inherit;background:none;border:0;padding:0;cursor:pointer}
button:focus-visible,tr:focus-visible,a:focus-visible{outline:1.5px solid var(--fg);outline-offset:2px}
.ov{font:500 12px/1.2 var(--sans);color:var(--f55);font-variant-numeric:tabular-nums}
.dim{color:var(--f40)}
.mono{font-family:var(--mono)}
svg{display:block}
a{color:inherit}

/* ── App Shell & Header ── */
.app{display:grid;grid-template-rows:64px 1fr;grid-template-columns:minmax(0,1fr);height:100vh;width:100%;overflow:hidden}
header{display:flex;align-items:center;justify-content:space-between;gap:12px;border-bottom:1px solid var(--f15);padding:0 20px;min-width:0;background:var(--bg);z-index:20}
.brand{display:flex;align-items:center;gap:11px;min-width:0;flex:0 0 auto}
.brand-link{display:inline-flex;align-items:center;gap:10px;text-decoration:none;color:var(--fg)}
.axel-logo{height:30px;width:28px;flex:none;filter:drop-shadow(0 1px 2px rgba(0,0,0,.18))}
.brand h1{margin:0;font-weight:500;font-size:19px;letter-spacing:-.015em;line-height:1;white-space:nowrap}
.brand .by{display:inline-flex;align-items:center;gap:6px;color:var(--f55);text-decoration:none;font:11.5px/1 var(--mono);padding:4px 8px;border-radius:5px;border:1px solid var(--f15);opacity:.92;transition:opacity .15s,border-color .15s;white-space:nowrap}
.brand .by:hover{opacity:1;border-color:var(--f40);color:var(--fg)}
.brand .by svg{width:13px;height:13px;fill:currentColor}
.spec-pill{font:10.5px/1 var(--mono);color:var(--green);padding:2px 5px;border-radius:4px;background:color-mix(in srgb,var(--green) 13%,transparent)}

/* Top 3-mode workspace switcher */
.mode-nav{display:flex;align-items:center;gap:2px;padding:3px;border-radius:9px;background:var(--f08);border:1px solid var(--f15);flex:0 0 auto}
.mode-nav button{display:inline-flex;align-items:center;gap:6px;padding:6px 12px;border-radius:6px;font:500 12.5px/1.1 var(--sans);color:var(--f55);white-space:nowrap;transition:background .15s,color .15s}
.mode-nav button:hover{color:var(--fg)}
.mode-nav button[aria-pressed="true"]{background:var(--bg);color:var(--fg);box-shadow:0 0 0 1px var(--f15),0 1px 3px rgba(0,0,0,.1)}
.mode-nav .m-num{font:600 10px/1 var(--mono);padding:2px 5px;border-radius:4px;background:var(--f08);color:var(--f70)}
.mode-nav button[aria-pressed="true"] .m-num.b{background:color-mix(in srgb,var(--blue) 16%,transparent);color:var(--blue)}
.mode-nav button[aria-pressed="true"] .m-num.p{background:color-mix(in srgb,var(--pink) 16%,transparent);color:var(--pink)}
.mode-nav button[aria-pressed="true"] .m-num.g{background:color-mix(in srgb,var(--green) 16%,transparent);color:var(--green)}

.header-right{display:flex;align-items:center;gap:12px;min-width:0;flex:0 1 auto}
.hver{display:flex;align-items:center;border-left:1px solid var(--f15);padding-left:14px}
.hver:empty{display:none}
body:not(.mode-wire) .hver,body.intro .hver{display:none!important}
.theme{display:flex;gap:2px;align-items:center;border-left:1px solid var(--f15);padding-left:10px}
.theme button{width:32px;height:32px;border-radius:6px;display:grid;place-items:center;color:var(--f55)}
.theme button:hover{background:var(--f08);color:var(--fg)}
.theme button[aria-pressed="true"]{background:var(--f08);color:var(--fg)}
.theme svg{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:1.6}

/* Mode visibility */
.mode-pane{display:none;min-height:0;min-width:0;height:100%}
body.mode-wire #wire-view{display:grid}
body.mode-deep-dive #deep-dive-view{display:grid}
body.mode-gke-lab #gke-lab-view{display:grid}
body:not(.mode-wire) #mbar{display:none!important}

/* ── Mode 1: Wire Studio ── */
#wire-view{grid-template-columns:316px minmax(0,1fr) 384px;min-height:0;min-width:0;transition:grid-template-columns .45s cubic-bezier(.2,.7,.2,1)}
.panel{min-height:0;min-width:0;display:flex;flex-direction:column}
.ph{display:flex;align-items:baseline;justify-content:space-between;padding:16px 20px 10px}
.ph h2{margin:0;font-weight:500;font-size:17px;letter-spacing:-.01em;line-height:1.1}
.ph .subtag{font:11px var(--mono);color:var(--f55)}

#left{border-right:1px solid var(--f15);transition:opacity .3s}
#list{overflow-y:auto;overflow-x:hidden;flex:1;padding:6px 0 24px;border-top:1px solid var(--f08);scroll-padding-top:12px}
.li{border-bottom:1px solid var(--f08)}
.lh{width:100%;display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px;align-items:center;padding:10px 20px;text-align:left}
.lh:hover{background:var(--f04)}
.li.open>.lh{background:var(--f08)}
.lt{min-width:0}
.lt b{display:block;font-weight:450;font-size:13.5px;overflow-wrap:anywhere}
.lt b small{display:inline-block;font:10.5px var(--mono);color:var(--pink);margin-left:6px;padding:1px 5px;border-radius:4px;background:color-mix(in srgb,var(--pink) 13%,transparent);white-space:nowrap}
.lt em{display:block;font-style:normal;font-size:12px;color:var(--f55);overflow-wrap:anywhere}
.ring{width:12px;height:12px;border-radius:50%;border:1.5px solid var(--f30);flex:none}
.ring.part{border-color:var(--fg);background:conic-gradient(var(--fg) 0 50%,transparent 50%)}
.ring.done{border-color:var(--green);background:var(--green);box-shadow:inset 0 0 0 2px var(--bg)}
.steps{list-style:none;margin:0;padding:4px 12px 12px 20px;position:relative}
.stp{display:grid;grid-template-columns:20px 1fr;gap:12px;text-align:left;padding:6px 8px;border-radius:6px;width:100%;position:relative}
.stp:hover{background:var(--f04)}
.stp .num{width:20px;height:20px;border-radius:50%;display:grid;place-items:center;font:10px var(--mono);border:1px solid var(--f30);color:var(--f55);margin-top:1px;background:var(--bg)}
.stp.past .num{border-color:var(--fg);color:var(--fg)}
.stp.cur .num{background:var(--fg);color:var(--bg);border-color:var(--fg)}
.stp b{display:block;font-weight:400;font-size:12.5px}
.stp.cur b{color:var(--fg);font-weight:500}

/* Center stage */
#center{display:grid;grid-template-rows:minmax(0,1fr) 288px;grid-template-columns:minmax(0,1fr);min-width:0;min-height:0;overflow:hidden}
.stage{position:relative;min-height:0;border-bottom:1px solid var(--f15);overflow:hidden;display:grid;grid-template-rows:auto minmax(0,1fr)}
.stagebar{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-start;gap:8px 14px;padding:14px 20px 0;min-width:0}
.stagebody{position:relative;min-height:0}
.views{display:flex;flex:none;gap:2px;padding:3px;border-radius:8px;background:var(--f08);max-width:100%}
.views button{font-size:11.5px;padding:4px 8px;border-radius:5px;color:var(--f55);white-space:nowrap}
.views button:hover{color:var(--fg)}
.views button[aria-pressed="true"]{background:var(--bg);color:var(--fg);box-shadow:0 0 0 1px var(--f15),0 1px 2px rgba(0,0,0,.08)}
#variants[hidden]{display:none}
.sbr{display:flex;flex:0 1 auto;flex-wrap:wrap;justify-content:flex-end;gap:6px;margin-left:auto;max-width:100%}
#viewnet{position:absolute;inset:0}
#net{width:100%;height:100%}
#caption{flex:1 1 220px;min-width:200px;max-width:650px;min-height:66px}
#caption .ct{font-size:19px;font-weight:500;letter-spacing:-.015em;margin:3px 0 2px;line-height:1.2}
#caption p{margin:0;font-size:13px;color:var(--f70);text-wrap:pretty}
#caption p.plain{color:var(--fg);opacity:.88;font-size:13.5px}
.jump-era{margin-top:6px;padding:4px 10px;border-radius:5px;border:1px solid var(--pink);color:var(--pink);font:500 11.5px var(--mono);display:inline-flex;align-items:center;gap:5px}
.jump-era:hover{background:color-mix(in srgb,var(--pink) 14%,transparent)}
.gdot{fill:var(--f15)}
.edge{stroke:var(--f30);stroke-width:1}
.edge.used{stroke:var(--f40)}
.edge.on{stroke:var(--fg);stroke-width:1.6}
.edge.hostedge{stroke-dasharray:2 4}
.node .nb{fill:var(--bg);stroke:var(--f30);stroke-width:1}
.node.on .nb{stroke:var(--fg);stroke-width:1.5}
.nl{font:18px var(--sans);fill:var(--fg)}
#seq .nl{font-size:14.5px}
.ns{font:13px var(--mono);fill:var(--f55)}
.node{transition:opacity .2s;cursor:pointer}
.ahp{fill:var(--f55)}
.trail{stroke-width:1.7}
.pkt .pb{fill:var(--bg);stroke-width:1.6}
.pkt .pt{font:13px var(--mono);fill:var(--fg)}
.pkt .pd{stroke:none}
.k-req .pb,.trail.k-req{stroke:var(--fg)} .k-req .pd{fill:var(--fg)}
.k-res .pb,.trail.k-res{stroke:var(--f70)} .k-res .pd{fill:none;stroke:var(--fg);stroke-width:1.6}
.k-sql .pb,.trail.k-sql{stroke:var(--blue)} .k-sql .pd{fill:var(--blue)}
.k-sub .pb,.trail.k-sub{stroke:var(--green)} .k-sub .pd{fill:var(--green)}
.k-err .pb,.trail.k-err{stroke:var(--amber)} .k-err .pd{fill:var(--amber)}
.k-note .pb,.trail.k-note{stroke:var(--pink);stroke-dasharray:3 3} .k-note .pd{fill:var(--pink)}
.k-http .pb,.trail.k-http{stroke:var(--f70)} .k-http .pd{fill:var(--f55)}
.k-host .pb,.trail.k-host{stroke:var(--f40);stroke-dasharray:1 3} .k-host .pd{fill:var(--f40)}
.pkt.arrived{opacity:.92}

/* Isometric 3D models */
.iso .bx polygon,.iso>.mdl>path,.iso>.mdl>ellipse.ft,.iso>.mdl>circle.ft{stroke:var(--f55);stroke-width:.85;stroke-linejoin:round}
.iso .ft{fill:color-mix(in srgb,var(--fg) 4%,var(--bg))}
.iso .fl{fill:color-mix(in srgb,var(--fg) 11%,var(--bg))}
.iso .fr{fill:color-mix(in srgb,var(--fg) 20%,var(--bg))}
.iso .shd{fill:rgba(var(--rgb),.07)}
.iso .led{fill:var(--f40)} .iso .led2{fill:var(--f15)}
.iso .ln{fill:none;stroke:var(--f40);stroke-width:1.2;stroke-linecap:round}
.iso .ln2{fill:none;stroke:var(--f40);stroke-width:1.1}
.iso .scr{fill:color-mix(in srgb,var(--fg) 82%,var(--bg))}
.iso .code{fill:none;stroke:var(--bg);stroke-width:2;stroke-linecap:round;opacity:.75}
.iso .kbd{fill:var(--f08);stroke:var(--f30);stroke-width:.8}
.iso .spark{fill:var(--f55)}
.iso .core{fill:var(--f08);stroke:var(--f40);stroke-width:1}
.iso .pit{fill:color-mix(in srgb,var(--fg) 24%,var(--bg))}
.iso .hl{fill:none;stroke:var(--bg);stroke-width:1.6;stroke-linecap:round;opacity:.9}
.iso .mono3{font:600 11.5px var(--mono);fill:var(--fg)}
.iso.on .bx polygon,.iso.on>.mdl>path,.iso.on>.mdl>ellipse.ft,.iso.on>.mdl>circle.ft{stroke:var(--fg);stroke-width:1.45}
.iso.on .led,.iso.on .spark{fill:var(--green)}
.iso.on .code{stroke:var(--green);opacity:1}
.iso.on .lit .ft{fill:color-mix(in srgb,var(--green) 16%,var(--bg))}
.iso.on .shd{fill:rgba(var(--rgb),.14)}
.halo{paint-order:stroke;stroke:var(--bg);stroke-width:5px;stroke-linejoin:round}
.iso .nl{font-size:18.5px}
.iso .ns{font-size:13px}

/* Zones */
.zone .zb{fill:color-mix(in srgb,var(--fg) 2.5%,var(--bg));stroke:var(--f30);stroke-width:1}
.zone.z-control .zb{stroke:var(--pink);stroke-opacity:.55}
.zone.z-substrate .zb{stroke:var(--green);stroke-opacity:.55}
.zone.z-sandbox .zb{fill:color-mix(in srgb,var(--green) 3%,var(--bg));stroke:var(--green);stroke-dasharray:6 4;stroke-opacity:.75}
.zone.z-remote .zb,.zone.z-external .zb{fill:var(--bg);stroke-dasharray:6 5;stroke:var(--f40)}
.zl{font:11.5px var(--over);letter-spacing:.11em;fill:var(--fg)}
.zone.z-control .zl,.sz-control{fill:var(--pink)}
.zone.z-substrate .zl,.sz-substrate,.zone.z-sandbox .zl,.sz-sandbox{fill:var(--green)}
.zsub{font:12px var(--mono);fill:var(--f55)}
#seq .zl{font-size:9px;fill:var(--f55)}
.wire rect{fill:var(--bg);stroke:var(--f30)}
.wire text{font:12.5px var(--mono);fill:var(--f70)}

/* Deprecated / historical */
.deptag{display:inline-block;font:11px/1.4 var(--mono);font-style:normal;color:var(--amber);padding:0 5px;border-radius:4px;background:color-mix(in srgb,var(--amber) 12%,transparent);vertical-align:1px;white-space:nowrap}
.depnote{margin:6px 0 0!important;font-size:12px!important;color:var(--amber)!important;opacity:.95}
.depbox{border:1px dashed color-mix(in srgb,var(--amber) 60%,transparent);border-radius:6px;padding:8px 10px;margin:0 0 10px}
.depbox p{margin:5px 0 0;font-size:12px;color:var(--f70);line-height:1.45}
#flowt tbody tr.dep s{text-decoration-color:var(--amber)}
.pkt.dep .pb{stroke-dasharray:5 3}
.pdep{font:9.5px var(--over);letter-spacing:.12em;fill:var(--amber);paint-order:stroke;stroke:var(--bg);stroke-width:4px}

#seqwrap{position:absolute;inset:0;overflow:auto}
#seq{width:100%}
.life{stroke:var(--f15);stroke-dasharray:3 4}
#seq .nb{fill:var(--bg);stroke:var(--f30)}
.sm line{stroke-width:1.4;marker-end:url(#sah)}
.sm text{font:12.5px var(--mono);fill:var(--f70)}
.sm.k-req line{stroke:var(--fg)} .sm.k-res line{stroke:var(--f70)} .sm.k-err line{stroke:var(--amber)}
.sm.k-sql line{stroke:var(--blue)} .sm.k-sub line{stroke:var(--green)}
.sm.k-note line{stroke:var(--pink);stroke-dasharray:3 3} .sm.k-http line{stroke:var(--f70)} .sm.k-host line{stroke:var(--f40);stroke-dasharray:1 3}
.sm{cursor:pointer}
.sm.fut{opacity:.18}
.sm.cur text{fill:var(--fg);font-weight:500}
.sm.cur line{stroke-width:2.3}
.sstep{font:10px var(--mono);fill:var(--f40)}
.sm.dep line{stroke-dasharray:6 3}
.sm .sdep{font:9.5px var(--over);letter-spacing:.1em;fill:var(--amber)}

/* Flow table */
.flow{display:flex;flex-direction:column;min-height:0;min-width:0}
.fh{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:10px 16px 10px 20px;border-bottom:1px solid var(--f15)}
.fh h2{margin:0;font-weight:500;font-size:15px;white-space:nowrap}
#flowcount{font-size:12px;color:var(--f55);margin-left:6px;font-variant-numeric:tabular-nums;font-weight:400}
#legend{display:flex;gap:4px 10px;flex-wrap:wrap;font-size:11px;color:var(--f55);flex:1;justify-content:flex-end;margin-right:4px}
#legend span{display:inline-flex;align-items:center;gap:5px;white-space:nowrap}
.ctrl{display:flex;gap:5px;flex:none}
.ctrl button{height:30px;padding:0 10px;border:1px solid var(--f15);border-radius:6px;font-size:12px;display:inline-flex;align-items:center;gap:5px}
.ctrl button:hover:not(:disabled){border-color:var(--f55)}
.ctrl button:active:not(:disabled){transform:translateY(1px)}
.ctrl button:disabled{opacity:.35;cursor:default}
.ctrl svg{width:13px;height:13px;fill:currentColor}
.ctrl #btn-play{background:var(--fg);color:var(--bg);border-color:var(--fg);min-width:82px;justify-content:center}
.ctrl #btn-prev{padding:0 7px}
.ctrl #btn-speed{font-family:var(--mono);min-width:38px;justify-content:center}
#tablewrap{overflow:auto;flex:1}
#flowt{width:100%;border-collapse:collapse;table-layout:fixed}
#flowt thead th{position:sticky;top:0;z-index:1;background:var(--bg);font:500 11px var(--sans);text-align:left;padding:8px 10px;border-bottom:1px solid var(--f15);color:var(--fg);white-space:nowrap}
#flowt tbody td{padding:6px 10px;font-size:12.5px;color:var(--f70);border-bottom:1px solid var(--f08);white-space:nowrap;max-width:340px;overflow:hidden;text-overflow:ellipsis}
#flowt thead th:first-child,#flowt tbody td:first-child{padding-left:20px;width:46px}
#flowt tbody tr{cursor:pointer}
#flowt tbody tr:hover td{background:var(--f04)}
#flowt tbody tr.fut td{color:var(--f30)}
#flowt tbody tr.fut .dot{opacity:.55}
#flowt tbody tr.cur td,#flowt tbody tr.sel td{background:var(--f08);color:var(--fg)}
.dot{display:inline-grid;place-items:center;width:20px;height:20px;border-radius:50%;font:10px var(--mono);color:var(--bg)}
#legend .dot{width:8px;height:8px}
.dot.k-req{background:var(--fg)}
.dot.k-res{background:transparent;border:1.4px solid var(--fg);color:var(--fg)}
.dot.k-sql{background:var(--blue);color:#fff}
.dot.k-sub{background:var(--green);color:#06281E}
.dot.k-err{background:var(--amber);color:#191615}
.dot.k-note{background:transparent;border:1.4px dashed var(--pink);color:var(--pink)}
.dot.k-http{background:var(--f55);border-radius:4px}
.dot.k-host{background:transparent;border:1.4px dotted var(--f55);color:var(--f70)}

/* Right inspector */
#right{border-left:1px solid var(--f15);overflow-y:auto;overflow-x:hidden;background:var(--bg);position:relative;z-index:1;min-width:0;transition:opacity .3s}
.ovw{padding:18px 20px 14px;border-bottom:1px solid var(--f15)}
.ovh{display:flex;justify-content:space-between;align-items:flex-start;gap:12px}
#ov-title{margin:0;font-weight:450;font-size:28px;letter-spacing:-.02em;line-height:1.05}
#ov-name{font-size:13px;color:var(--f70);margin:5px 0 9px}
#ov-sum{margin:0 0 10px;font-size:12.8px;line-height:1.52;color:var(--f70);text-wrap:pretty}
#ov-deep{display:flex;flex-wrap:wrap;gap:6px;margin:2px 0 10px}
#ov-deep:empty{display:none}
.ov-deep-btn,.ov-lab-btn{display:inline-flex;align-items:center;gap:5px;padding:5px 9px;border-radius:6px;font:500 11px var(--mono);color:var(--fg);text-decoration:none;transition:background .15s,border-color .15s}
.ov-deep-btn{border:1px solid color-mix(in srgb,var(--pink) 48%,var(--f15));background:color-mix(in srgb,var(--pink) 9%,transparent)}
.ov-deep-btn:hover{background:color-mix(in srgb,var(--pink) 17%,transparent);border-color:var(--pink)}
.ov-lab-btn{border:1px solid color-mix(in srgb,var(--green) 48%,var(--f15));background:color-mix(in srgb,var(--green) 9%,transparent)}
.ov-lab-btn:hover{background:color-mix(in srgb,var(--green) 17%,transparent);border-color:var(--green)}
.facts-wrap{margin:8px 0 10px;border:1px solid var(--f15);border-radius:6px;background:var(--f04)}
.facts-wrap summary{cursor:pointer;padding:6px 10px;font:500 11.5px var(--mono);color:var(--fg);user-select:none;list-style:none;display:flex;justify-content:space-between;align-items:center}
.facts-wrap summary::-webkit-details-marker{display:none}
.facts-wrap summary::after{content:"+";color:var(--f55);font-size:13px}
.facts-wrap[open] summary::after{content:"−"}
.facts-dl{margin:0;padding:8px 10px 10px;border-top:1px solid var(--f08);display:grid;grid-template-columns:minmax(78px,auto) minmax(0,1fr);gap:5px 10px;font-size:11.8px}
.facts-dl dt{font-family:var(--mono);font-size:11px;color:var(--fg);font-weight:500}
.facts-dl dd{margin:0;color:var(--f70);line-height:1.4;min-width:0;overflow-wrap:anywhere}
.insp-h{padding:14px 20px 8px;display:flex;justify-content:space-between;align-items:center}
.insp-h h2{margin:0;font-weight:500;font-size:15px}
.copy-btn{font:11px var(--mono);color:var(--f55);padding:3px 8px;border:1px solid var(--f15);border-radius:5px;transition:border-color .15s,color .15s}
.copy-btn:hover{color:var(--fg);border-color:var(--f40)}
#insp{padding:0 20px 22px}
.empty{color:var(--f55);font-size:13px}
.ih{display:flex;align-items:center;gap:10px}
.ih .dot{width:10px;height:10px}
.im{font:13.5px var(--mono);flex:1;word-break:break-all;color:var(--fg)}
.isz{font:11px var(--mono);color:var(--f55)}
.ir{font-size:12px;color:var(--f55);margin:3px 0 10px}
.json{margin:0;font:11.5px/1.55 var(--mono);background:var(--f04);border:1px solid var(--f08);border-radius:6px;padding:12px;overflow:auto;max-height:330px;white-space:pre-wrap;word-break:break-word;color:var(--f70)}
.json .k{color:var(--fg)} .json .s{color:var(--f70)} .json .n,.json .l{color:var(--green)}
.notes{margin:12px 0 0;display:grid;grid-template-columns:minmax(72px,auto) minmax(0,1fr);gap:6px 12px;font-size:12px}
.notes dt{font-family:var(--mono);font-size:11px;color:var(--fg);padding-top:1px}
.notes dd{margin:0;color:var(--f70);line-height:1.45;min-width:0;overflow-wrap:anywhere}
.gh{padding:16px 20px 6px;font:500 11px var(--over);letter-spacing:.06em;text-transform:uppercase;color:var(--f55)}
.gh.ns{border-top:1px solid var(--f15);margin-top:8px}
.nstag{display:inline-block;font:500 12px/1.4 var(--sans);color:var(--pink)}
.nsbox{margin:10px 0 6px;padding:0 0 0 12px;border-left:2px solid var(--pink)}
.nsbox p{margin:4px 0 0;font-size:12.5px;line-height:1.45;color:var(--f70)}
.nsbox code{font:11.5px var(--mono)}
.wire-pager{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;padding:12px 20px;border-top:1px solid var(--f15)}
.wire-pager:empty{display:none}
.wp-btn{display:flex;flex-direction:column;gap:2px;padding:8px 10px;border-radius:7px;border:1px solid var(--f15);background:var(--f04);text-align:left;text-decoration:none;min-width:0;transition:border-color .15s,background .15s}
.wp-btn:hover{border-color:var(--f40);background:var(--f08)}
.wp-btn.next{text-align:right;grid-column:2}
.wp-btn.stage-next{border-color:color-mix(in srgb,var(--pink) 55%,var(--f15));background:color-mix(in srgb,var(--pink) 9%,transparent)}
.wp-btn.stage-next:hover{border-color:var(--pink);background:color-mix(in srgb,var(--pink) 16%,transparent)}
.wp-btn small{font:10.5px var(--mono);color:var(--f55)}
.wp-btn strong{font-weight:500;font-size:12px;color:var(--fg);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.foot{padding:14px 20px 20px;border-top:1px solid var(--f15);font-size:12px;color:var(--f55);line-height:1.55}
.foot a{color:var(--fg);text-underline-offset:2px}
.foot kbd{font:10px var(--mono);border:1px solid var(--f15);border-radius:3px;padding:0 4px}

/* Architecture Era Timeline */
#btn-lessons,#btn-ver{display:none}
header .tm{margin:0;display:flex;align-items:center;gap:10px}
header .tmh{display:none}
header .tml{width:264px}
header .tml button{min-height:42px;font-size:10.5px;gap:3px;white-space:nowrap}
header .tml::before{top:11px}
.tm{margin:0 14px 12px;overflow:hidden}
.tmh{display:flex;justify-content:space-between;align-items:baseline;font-size:12px;color:var(--f55);margin-bottom:8px;padding:0 4px}
.tmh b{font:500 12px var(--mono);color:var(--fg)}
.tml{position:relative;display:grid;grid-template-columns:repeat(4,minmax(0,1fr))}
.tml::before{content:"";position:absolute;left:12%;right:12%;top:11px;height:1px;background:var(--f30)}
.tml button{position:relative;display:flex;flex-direction:column;align-items:center;gap:4px;padding:2px 2px;font-size:10px;line-height:1.25;color:var(--f55);min-height:42px;font-family:var(--mono);text-align:center}
.tml button span{white-space:pre-line}
.tml button i{width:10px;height:10px;margin-top:4px;border-radius:50%;background:var(--bg);border:1.5px solid var(--f40);transition:transform .15s}
.tml button:hover{color:var(--fg)} .tml button:hover i{border-color:var(--fg)}
.tml button[aria-pressed="true"]{color:var(--fg);font-weight:500}
.tml button[aria-pressed="true"] i{transform:scale(1.38);background:var(--pink);border-color:var(--pink);box-shadow:0 0 0 3px var(--bg)}
.li.gone .lt b,.li.gone .lt em{opacity:.55}
.stage.absent #net,.stage.absent #seq{opacity:.25;filter:grayscale(1)}
#mbar{display:none}
.srcs a,.nextbox a,.wipbox a{color:var(--fg);text-underline-offset:2px;text-decoration-color:var(--f30)}
.srcs a:hover,.nextbox a:hover,.wipbox a:hover{text-decoration-color:var(--fg)}
#ov-more{margin-top:4px;display:flex;flex-direction:column;gap:12px}
#ov-more:empty{display:none}
.srcs{display:grid;grid-template-columns:auto 1fr;column-gap:12px;font-size:12px;align-items:baseline}
.srcs .lnk{display:flex;flex-wrap:wrap;gap:4px 10px;font-family:var(--mono);font-size:11.5px}
.srcs .lbl{font:500 11px var(--sans);color:var(--fg);margin-right:2px}
.nextbox,.wipbox{padding:12px 0 0;border-top:1px solid var(--f08)}
.nexttag,.wiptag{display:block;font:500 12.5px var(--sans);color:var(--fg)}
.nextbox ul,.wipbox ul{margin:6px 0 6px;padding-left:16px;font-size:12px;line-height:1.5;color:var(--f70)}
.nextbox li,.wipbox li{margin:3px 0;text-wrap:pretty}
.wipbox em{font-style:normal;font-size:11px;color:var(--pink);white-space:nowrap;font-family:var(--mono)}
.gh.wn{border-top:1px solid var(--f15);margin-top:8px}
.wnl{display:block;padding:8px 20px;text-decoration:none;color:var(--fg);border-bottom:1px solid var(--f08)}
.wnl:hover{background:var(--f04)}
.wnl b{display:block;font-weight:500;font-size:13px}
.wnl em{display:block;font-style:normal;font-size:12px;color:var(--f55)}

/* Focus mode */
body.focus #wire-view{grid-template-columns:0px minmax(0,1fr) 0px}
body.focus #left,body.focus #right{opacity:0;overflow:hidden;pointer-events:none}

/* Intro split-pane inside Wire Studio */
#intro{display:none}
#btn-intro{font-size:12px;color:var(--f55);padding:4px 9px;border-radius:6px;border:1px solid var(--f15);white-space:nowrap}
#btn-intro:hover{color:var(--fg);background:var(--f08)}
body.intro #btn-intro{display:none}
body.mode-wire.intro #wire-view{grid-template-columns:minmax(400px,540px) minmax(0,1fr) 0px}
body.mode-wire.intro #intro{display:flex;align-items:flex-start;border-right:1px solid var(--f15);overflow-y:auto;overflow-x:hidden}
body.mode-wire.intro #left,body.mode-wire.intro #right{display:none}
body.mode-wire.intro #center{grid-template-rows:minmax(0,1fr) 0}
body.mode-wire.intro .flow,body.mode-wire.intro .sbr{display:none}
.intro-inner{width:100%;margin:auto 0;padding:28px 36px}
.intro-kicker{margin:0 0 8px;font:11.5px var(--mono);color:var(--pink);display:inline-flex;align-items:center;gap:8px}
#intro h2{margin:0 0 10px;font-weight:450;font-size:40px;letter-spacing:-.03em;line-height:1.02}
.intro-lead{margin:0 0 16px;font-size:14.5px;line-height:1.52;color:var(--f70);text-wrap:pretty}
.intro-facts{display:grid;grid-template-columns:auto 1fr;gap:6px 12px;margin:0 0 18px;font-size:12.5px}
.intro-facts dt{font-weight:500;font-family:var(--mono);font-size:11.5px;color:var(--fg)}
.intro-facts dd{margin:0;color:var(--f70);line-height:1.42}
.intro-path{display:flex;flex-direction:column;gap:8px;margin:0}
.path-card{display:grid;grid-template-columns:auto minmax(0,1fr) auto;align-items:center;gap:12px;width:100%;padding:11px 14px;border-radius:10px;border:1px solid var(--f15);background:var(--f04);color:var(--fg);text-align:left;text-decoration:none;transition:border-color .15s,background .15s,transform .12s}
.path-card:hover{border-color:var(--f40);background:var(--f08);transform:translateX(2px)}
.path-card.primary{background:var(--fg);color:var(--bg);border-color:var(--fg)}
.path-card.primary:hover{opacity:.94;background:var(--fg)}
.path-num{width:28px;height:28px;border-radius:7px;display:grid;place-items:center;font:600 11.5px var(--mono);flex:none;background:var(--f08);color:var(--fg)}
.path-num.b{background:color-mix(in srgb,var(--blue) 18%,transparent);color:var(--blue)}
.path-num.p{background:color-mix(in srgb,var(--pink) 18%,transparent);color:var(--pink)}
.path-num.g{background:color-mix(in srgb,var(--green) 18%,transparent);color:var(--green)}
.path-card.primary .path-num{background:color-mix(in srgb,var(--bg) 16%,transparent);color:var(--bg)}
.path-body{min-width:0}
.path-body strong{display:flex;align-items:baseline;flex-wrap:wrap;gap:6px;font-weight:550;font-size:14px;line-height:1.25}
.path-body strong small{font:11px var(--mono);font-weight:400;color:var(--f55)}
.path-body em{display:block;font-style:normal;font-size:12px;color:var(--f70);margin-top:2px;line-height:1.35}
.path-card.primary .path-body strong small,.path-card.primary .path-body em{color:color-mix(in srgb,var(--bg) 76%,transparent)}
.path-arr{font:15px var(--mono);color:var(--f55);flex:none}
.path-card.primary .path-arr{color:var(--bg)}
.intro-jump{margin:14px 0 0;font-size:12px;color:var(--f55);line-height:1.6}
.intro-jump a{color:var(--fg);text-underline-offset:2px;text-decoration-color:var(--f30)}

/* Risk popover */
.risk{display:inline-grid;place-items:center;width:18px;height:18px;margin:-2px 0 0 2px;vertical-align:middle;border-radius:4px;color:var(--amber);transition:color .15s}
.risk svg{width:12px;height:12px;fill:none;stroke:currentColor;stroke-width:1.5;stroke-linejoin:round;stroke-linecap:round}
.risk:hover,.risk:focus-visible,.risk[aria-expanded="true"]{color:var(--red)}
tr.fut .risk{opacity:.5}
#riskpop{position:fixed;z-index:60;padding:12px 14px;border-radius:10px;background:var(--bg);border:1px solid var(--f15);box-shadow:0 8px 28px rgba(0,0,0,.22);font-size:13px;line-height:1.45;color:var(--f70)}
#riskpop b{display:block;color:var(--fg);font-weight:500;margin-bottom:4px}
#riskpop p{margin:0 0 8px}
#riskpop a,.riskline a{color:var(--fg);text-underline-offset:2px;text-decoration-color:var(--f30)}
.riskline{display:grid;grid-template-columns:auto 1fr;gap:6px;margin-top:14px;padding-top:12px;border-top:1px solid var(--f08);font-size:12.5px;line-height:1.5;color:var(--f55)}
.riskline p{margin:0}.riskline b{font-weight:500;color:var(--amber)}

/* ── Modes 2 & 3: Editorial Deep Dive & GKE Lab (2-Pane Workspace) ── */
.reader-layout{grid-template-columns:292px minmax(0,1fr);min-height:0;min-width:0;overflow:hidden}
.reader-rail{border-right:1px solid var(--f15);display:flex;flex-direction:column;min-height:0;background:var(--bg)}
.rail-head{padding:18px 20px 14px;border-bottom:1px solid var(--f08)}
.rail-head h2{margin:0;font-weight:500;font-size:17px;letter-spacing:-.01em}
.rail-head p{margin:4px 0 0;font-size:12px;color:var(--f55);line-height:1.4}
.rail-list{overflow-y:auto;flex:1;padding:10px 10px 24px;display:flex;flex-direction:column;gap:4px}
.rail-item{width:100%;display:grid;grid-template-columns:24px minmax(0,1fr) auto;align-items:center;gap:10px;padding:10px 12px;border-radius:8px;text-align:left;color:var(--f70);transition:background .15s,color .15s}
.rail-item:hover{background:var(--f04);color:var(--fg)}
.rail-item[aria-current="true"]{background:var(--f08);color:var(--fg);font-weight:500}
.rail-num{width:22px;height:22px;border-radius:6px;display:grid;place-items:center;font:500 11px var(--mono);border:1px solid var(--f15);color:var(--f55);background:var(--bg)}
.rail-item[aria-current="true"] .rail-num{background:var(--fg);color:var(--bg);border-color:var(--fg)}
.rail-item.is-done .rail-num{background:var(--green);color:#06281E;border-color:var(--green)}
.rail-text{min-width:0}
.rail-text strong{display:block;font-weight:inherit;font-size:13px;line-height:1.3;overflow-wrap:anywhere}
.rail-text small{display:block;font:11px var(--mono);color:var(--f55);margin-top:2px}
.rail-badge{font:600 9.5px var(--mono);letter-spacing:.04em;padding:2px 6px;border-radius:4px;background:color-mix(in srgb,var(--pink) 16%,transparent);color:var(--pink);white-space:nowrap}
.rail-badge.g{background:color-mix(in srgb,var(--green) 16%,transparent);color:var(--green)}

.lab-progress{margin-top:12px}
.lab-prog-meta{display:flex;justify-content:space-between;font:11px var(--mono);color:var(--f55);margin-bottom:6px}
.lab-prog-track{height:5px;border-radius:99px;background:var(--f08);overflow:hidden}
.lab-prog-bar{height:100%;background:var(--green);border-radius:99px;transition:width .25s ease}

/* Reader Canvas */
.reader-canvas{overflow-y:auto;min-height:0;min-width:0;padding:34px 44px 72px;scroll-behavior:smooth}
.article{max-width:880px;margin:0 auto}
.art-kicker{font:500 12px var(--mono);color:var(--pink);margin:0 0 8px;display:flex;align-items:center;gap:8px}
.art-kicker.g{color:var(--green)}
.art-title{margin:0 0 12px;font-weight:500;font-size:33px;letter-spacing:-.025em;line-height:1.12}
.art-lead{margin:0 0 20px;font-size:15.5px;line-height:1.6;color:var(--f70);text-wrap:pretty}
.art-actions{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 20px;padding-bottom:18px;border-bottom:1px solid var(--f15)}
.toc-pills{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:-6px 0 22px}
.toc-lbl{font:600 10.5px var(--over);letter-spacing:.08em;text-transform:uppercase;color:var(--f70);margin-right:2px}
.toc-pill{padding:5px 10px;border-radius:8px;border:1px solid var(--f15);background:var(--f04);font:11.5px/1.35 var(--mono);color:var(--f70);text-align:left;transition:border-color .15s,color .15s,background .15s}
.toc-pill:hover{border-color:var(--f40);background:var(--f08);color:var(--fg)}
.art-btn{display:inline-flex;align-items:center;gap:7px;padding:7px 12px;border-radius:7px;border:1px solid var(--f15);background:var(--f04);font:500 12px var(--mono);color:var(--fg);text-decoration:none;transition:border-color .15s,background .15s}
.art-btn:hover{border-color:var(--f40);background:var(--f08)}
.art-btn.primary{background:var(--fg);color:var(--bg);border-color:var(--fg)}
.art-btn.done-btn{border-color:var(--green);color:var(--green);background:color-mix(in srgb,var(--green) 11%,transparent)}

.art-h3{margin:28px 0 10px;font-weight:500;font-size:19px;letter-spacing:-.015em;line-height:1.25;scroll-margin-top:18px}
.art-p{margin:0 0 16px;font-size:14.5px;line-height:1.68;color:var(--f70);white-space:pre-line}
.art-p code,.art-lead code,.callout-body code,.callout-title code,.art-title code,.art-table-cap code,.art-h3 code,.art-table code,#caption code,#ov-sum code,.facts-dl dd code,.notes dd code{font:12.5px var(--mono);padding:1px 5px;border-radius:4px;background:var(--f08);color:var(--fg)}
.art-title code{font-size:26px;padding:1px 7px}
.art-table-cap code{font-size:11.5px}
.facts-dl dd code,.notes dd code{font-size:11px}
.art-h3 code{font-size:16px}
.callout-title code{font-size:12px}
.art-lead code{font-size:13.5px}
.art-p strong,.art-lead strong,.callout-body strong{color:var(--fg);font-weight:600}
.art-p em,.art-lead em,.callout-body em{font-style:italic;color:var(--f70)}

/* Callouts */
.callout{margin:18px 0 22px;padding:14px 16px;border-radius:10px;border:1px solid var(--f15);border-left:3px solid var(--blue);background:var(--f04)}
.callout.tone-warn{border-left-color:var(--amber);background:color-mix(in srgb,var(--amber) 6%,var(--bg))}
.callout.tone-tip{border-left-color:var(--green);background:color-mix(in srgb,var(--green) 6%,var(--bg))}
.callout.tone-inflight{border:1px dashed color-mix(in srgb,var(--pink) 65%,transparent);border-left:3px solid var(--pink);background:color-mix(in srgb,var(--pink) 6%,var(--bg))}
.callout-title{font:600 13px/1.4 var(--sans);color:var(--fg);margin:0 0 6px}
.callout.tone-warn .callout-title{color:var(--amber)}
.callout.tone-tip .callout-title{color:var(--green)}
.callout.tone-inflight .callout-title{color:var(--pink)}
.callout-body{margin:0;font-size:13.5px;line-height:1.6;color:var(--f70);white-space:pre-line}

/* Code Cards */
.code-card{margin:18px 0 24px;border:1px solid var(--f15);border-radius:10px;overflow:hidden;background:var(--f04)}
.code-head{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:9px 14px;border-bottom:1px solid var(--f15);background:var(--f08);flex-wrap:wrap}
.code-meta{display:flex;align-items:center;gap:8px;min-width:0;flex-wrap:wrap}
.code-title{font:500 12.5px var(--sans);color:var(--fg)}
.code-file{font:11.5px var(--mono);color:var(--f55)}
.lang-pill{font:600 10px var(--mono);text-transform:uppercase;padding:2px 6px;border-radius:4px;background:var(--bg);border:1px solid var(--f15);color:var(--f70)}
.code-actions{display:flex;align-items:center;gap:8px;flex:none}
.code-src{font:11.5px var(--mono);color:var(--f55);text-decoration:none}
.code-src:hover{color:var(--fg);text-decoration:underline}
.code-pre{margin:0;padding:14px 16px;overflow-x:auto;font:12.5px/1.62 var(--mono);color:var(--fg);tab-size:4}
.syn-kw{color:var(--syn-kw);font-weight:500}
.syn-str{color:var(--syn-str)}
.syn-cmt{color:var(--syn-cmt);font-style:italic}
.syn-num{color:var(--syn-num)}
.syn-type{color:var(--syn-type)}
.syn-fn{color:var(--syn-fn)}

/* Tables in Deep Dive & GKE Lab */
.art-table-wrap{margin:18px 0 24px;border:1px solid var(--f15);border-radius:10px;overflow-x:auto;background:var(--bg)}
.art-table-cap{padding:10px 14px;font:500 12.5px var(--sans);border-bottom:1px solid var(--f15);background:var(--f08);color:var(--fg)}
.art-table{width:100%;border-collapse:collapse;font-size:13px}
.art-table th{text-align:left;padding:9px 12px;font:500 11.5px var(--mono);color:var(--f55);border-bottom:1px solid var(--f15);white-space:nowrap}
.art-table td{padding:9px 12px;border-bottom:1px solid var(--f08);color:var(--f70);vertical-align:top;line-height:1.48}
.art-table tr:last-child td{border-bottom:0}
.art-table td:first-child{font-family:var(--mono);font-size:12px;color:var(--fg);font-weight:500;white-space:nowrap}

/* Telemetry Architecture SVG */
.svg-card{margin:18px 0 24px;border:1px solid var(--f15);border-radius:10px;overflow:hidden;background:var(--f04)}
.svg-card-head{padding:10px 14px;font:500 12.5px var(--sans);border-bottom:1px solid var(--f15);background:var(--f08)}
.svg-card-body{padding:16px 14px;overflow-x:auto}
.svg-card-body svg{width:100%;height:auto}
.svg-card-cap{padding:8px 14px 12px;font-size:12px;color:var(--f55);border-top:1px solid var(--f08)}
.td-zone{fill:color-mix(in srgb,var(--fg) 2%,var(--bg));stroke:var(--f30);stroke-width:1.2}
.td-z-pink{stroke:var(--pink);stroke-opacity:.6}
.td-z-green{stroke:var(--green);stroke-opacity:.6}
.td-z-blue{stroke:var(--blue);stroke-opacity:.6}
.td-z-amber{stroke:var(--amber);stroke-dasharray:5 4;stroke-opacity:.75}
.td-zlabel{font:600 10px var(--over);letter-spacing:.1em;fill:var(--f55)}
.td-pink{fill:var(--pink)} .td-green{fill:var(--green)} .td-blue{fill:var(--blue)} .td-amber{fill:var(--amber)}
.td-box{fill:var(--bg);stroke:var(--f30);stroke-width:1.2}
.td-box.td-warn{stroke:var(--amber);stroke-dasharray:4 3}
.td-box.td-accent{stroke:var(--pink);stroke-opacity:.75}
.td-title{font:600 13px var(--sans);fill:var(--fg)}
.td-sub{font:11px var(--mono);fill:var(--f70)}
.td-edge{stroke:var(--f40);stroke-width:1.4}
.td-edge-hi{stroke:var(--fg);stroke-width:1.7}
.td-edge-dash{stroke:var(--green);stroke-dasharray:4 3}
.td-ah{fill:var(--f55)}
.td-lbl{font:600 10px var(--mono);fill:var(--f55);paint-order:stroke;stroke:var(--bg);stroke-width:4px;stroke-linejoin:round}

/* Article Footer Prev/Next */
.art-pager{display:flex;justify-content:space-between;gap:12px;margin-top:36px;padding-top:20px;border-top:1px solid var(--f15)}
.pager-btn{display:flex;flex-direction:column;gap:3px;padding:12px 16px;border-radius:9px;border:1px solid var(--f15);background:var(--f04);min-width:180px;text-align:left;transition:border-color .15s,background .15s}
.pager-btn:hover{border-color:var(--f40);background:var(--f08)}
.pager-btn.next{text-align:right;margin-left:auto}
.pager-btn small{font:11px var(--mono);color:var(--f55)}
.pager-btn strong{font-weight:500;font-size:13.5px;color:var(--fg)}

/* ── Responsive Breakpoints ── */
@media (max-width:1540px){
  #legend{display:none}
}
@media (max-width:1380px){
  #flowcount{display:none}
  .brand .by{display:none}
}
@media (max-width:1240px){
  #wire-view{grid-template-columns:256px minmax(0,1fr) 326px}
  .hver{display:none!important}
  .reader-layout{grid-template-columns:248px minmax(0,1fr)}
  .reader-canvas{padding:28px 28px 64px}
}
@media (max-width:980px){
  body{overflow:auto}
  .app{height:auto;min-height:100vh;overflow:visible;grid-template-rows:auto minmax(0,1fr)}
  header{flex-wrap:wrap;padding:10px 14px;height:auto;gap:8px}
  .mode-nav{order:3;width:100%}
  .mode-nav button{flex:1;justify-content:center}
  .header-right{margin-left:auto}
  .theme{border-left:0;padding-left:0}
  #wire-view{grid-template-columns:minmax(0,1fr)}
  body.mode-wire.intro #wire-view{grid-template-columns:minmax(0,1fr)}
  body.mode-wire.intro #intro{border-right:0;border-bottom:1px solid var(--f15)}
  body.mode-wire.intro #center{grid-template-rows:520px 0}
  #center{grid-template-rows:540px 320px}
  #left,#right{border:0;border-bottom:1px solid var(--f15)}
  #list{max-height:360px}
  .reader-layout{grid-template-columns:minmax(0,1fr)}
  .reader-rail{border-right:0;border-bottom:1px solid var(--f15);min-width:0;max-width:100vw}
  .rail-list{flex-direction:row;overflow-x:auto;padding:8px 12px 12px}
  .rail-item{flex:0 0 auto;width:auto;min-width:185px}
  .reader-canvas{padding:20px 16px 56px;overflow:visible;min-width:0;max-width:100vw}
  .reader-canvas svg{max-width:100%;height:auto}
  .art-actions{flex-wrap:wrap}
  .art-btn{max-width:100%;white-space:normal;text-align:left}
}
@media (max-width:640px){
  body.mode-wire{padding-bottom:calc(72px + env(safe-area-inset-bottom))}
  body.mode-wire.intro #wire-view{grid-template-columns:minmax(0,1fr)!important}
  body.mode-wire.intro #intro{border-right:0;border-bottom:1px solid var(--f15)}
  .intro-inner{padding:24px 16px}
  #intro h2{font-size:34px}
  body.intro #mbar{display:none}
  body.intro{padding-bottom:0}
  body.mode-wire.intro #center{grid-template-rows:auto 0!important}
  .mode-nav button{padding:5px 9px;font-size:11.5px}
  #mbar{display:grid;grid-template-columns:40px 52px 40px auto minmax(0,1fr);gap:6px;align-items:center;position:fixed;left:0;right:0;bottom:0;z-index:50;padding:10px 12px calc(10px + env(safe-area-inset-bottom));background:var(--bg);border-top:1px solid var(--f15)}
  #mbar button{height:48px;border-radius:10px;display:inline-flex;align-items:center;justify-content:center;gap:6px;font-size:13.5px;color:var(--fg);border:1px solid var(--f15)}
  #mbar button:disabled{opacity:.35}
  #mbar svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;flex:none}
  #mb-play{background:var(--fg);color:var(--bg)!important;border-color:var(--fg)!important}
  #mb-play svg{fill:currentColor;stroke:none}
  #mb-log{padding:0 10px;gap:5px;white-space:nowrap}
  #mb-log[aria-expanded="true"]{background:var(--f08)}
  #mb-count{font:11.5px var(--mono);color:var(--f55)}
  #mb-lesson{padding:0 10px;min-width:0}
  #mb-lname{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
  .fh .ctrl{display:none}
  body.log-open .flow{position:fixed;left:0;right:0;bottom:calc(68px + env(safe-area-inset-bottom));height:min(62vh,520px);z-index:45;background:var(--bg);border-top:1px solid var(--f15);border-radius:14px 14px 0 0;box-shadow:0 -12px 32px rgba(0,0,0,.25)}
  .ph h2,.ph .subtag{display:none}
  .ph{padding:12px 16px}
  .mpick{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px;width:100%}
  #btn-lessons,#btn-ver{display:inline-flex;align-items:center;justify-content:space-between;gap:8px;height:42px;padding:0 14px;border:1px solid var(--f15);border-radius:10px;font-size:14px;color:var(--fg);min-width:0}
  #btn-ver{font:12.5px var(--mono);color:var(--f70)}
  #left:not(.ver-open) .tm{display:none}
  #left:not(.expanded) #list{display:none}
  #center{grid-template-rows:auto auto!important;overflow:visible}
  .stage{overflow:visible}
  .stagebar{flex-direction:column;align-items:stretch;gap:12px;padding:14px 16px 0}
  .sbr{justify-content:flex-start;order:-1;margin-left:0}
  #caption{max-width:none}
  .stagebody{height:auto}
  #viewnet,#seqwrap{position:relative;inset:auto}
  #seqwrap{overflow-x:auto}
  #net{width:100%;height:auto;display:block;padding:4px 0 8px}
  #seq{width:760px;display:block}
  .flow{height:340px}
  .art-title{font-size:26px}
  .art-pager{flex-direction:column}
}
@media (prefers-reduced-motion:reduce){ *{transition:none!important;scroll-behavior:auto!important} }
"""
