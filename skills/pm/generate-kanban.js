#!/usr/bin/env node
/**
 * PM Kanban — US 分组看板 + 日历热力图时间线。所有条目全部展开，不折叠不隐藏。
 */

const fs = require('fs');
const path = require('path');

const pmPath = path.resolve(process.argv[2] || 'PM.md');
const outPath = path.resolve(process.argv[3] || 'kanban.html');

if (!fs.existsSync(pmPath)) { console.error('PM.md not found'); process.exit(1); }
const md = fs.readFileSync(pmPath, 'utf-8');

function esc(s) { return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
function escJS(s) { return String(s).replace(/\\/g,'\\\\').replace(/'/g,"\\'").replace(/\n/g,'\\n'); }

function extractListItems(block, sectionName) {
  const hre = new RegExp('^- ' + sectionName + ':\\s*$', 'm');
  const hm = block.match(hre);
  if (!hm) return [];
  const lines = block.slice(hm.index + hm[0].length).split('\n');
  const items = [];
  const stoppers = /^\s*-\s*(功能|异常|参考资料):\s*$/;
  for (const l of lines) {
    if (stoppers.test(l)) break;
    if (/^\s*---\s*$/.test(l)) break;
    if (/^\s*- /.test(l)) {
      const it = l.replace(/^\s*-\s*/, '').trim();
      if (it && it !== '（无）') items.push(it);
    }
  }
  return items;
}

const titleMatch = md.match(/^#\s*PM\.md\s*[-–—]\s*(.+)/m);
const projectName = titleMatch ? titleMatch[1] : 'Project';
const updatedMatch = md.match(/最后更新[：:]\s*(.+)/);
const lastUpdated = updatedMatch ? updatedMatch[1] : '';

// ── Parse PM.md ────────────────────────────────────────────

// L2
const usBlocks = [];
const l2S = md.indexOf('## L2'), l3S = md.indexOf('## L3');
const l2 = l2S >= 0 && l3S > l2S ? md.slice(l2S, l3S) : '';
for (const m of l2.matchAll(/### (US-\d+):\s*(.+)\n([\s\S]*?)(?=\n### US-|\n## L3|$)/g)) {
  usBlocks.push({ id: m[1], label: m[2].trim(), story: (m[3].match(/^>\s*(.+)/m) || [])[1] || '', reqs: [] });
}

// L3
const allItems = [];
for (const block of md.split(/\n(?=### REQ-)/).slice(1).filter(b => b.trim())) {
  const hm = block.match(/###\s*(REQ-\d+):?\s*(.+)/);
  if (!hm) continue;
  const id = hm[1], name = hm[2].trim();
  const us = (block.match(/\*\*归属\*\*:\s*(.+)/) || [])[1] || '';
  const desc = (block.match(/\*\*描述\*\*:\s*(.+)/) || [])[1] || '';
  const progress = (block.match(/\*\*进度\*\*:\s*(.+)/) || [])[1] || '';
  const current = (block.match(/\*\*当前\*\*:\s*(.+)/) || [])[1] || '';
  const feat = extractListItems(block, '功能');
  const exc = extractListItems(block, '异常');
  const ref = extractListItems(block, '参考资料');

  const featD = feat.map(f => {
    let t = f.replace(/^`?features\//,'').replace(/^`?docs\/[^`]*\//,'').replace(/`/g,'').trim();
    t = t.replace(/\s*[✅🔄📝🔍🛠️🚀⏸️❌]+\s*\S*\s*$/u, '').trim();
    const st = f.includes('✅') ? 'done' : /[\u{1F504}\u{1F6A7}]/u.test(f) ? 'wip' : f.includes('\u{1F4DD}') ? 'plan' : f.includes('\u{1F50D}') ? 'verify' : '';
    return { t, s: st };
  });
  const excD = exc.map(x => {
    const m = x.match(/`exception_deal\/([^`]+)`/);
    let t = m ? m[1] : x.slice(0,55); t = t.replace(/\s+[✅🔄\u{1F504}]/gu,'').trim();
    const st = x.includes('✅') ? 'done' : /[\u{1F504}\u{1F6A7}]/u.test(x) ? 'wip' : '';
    return { t, s: st };
  });
  const refD = ref.map(rf => {
    const u = rf.match(/^(https?:\/\/[^\s]+)/);
    if (u) return { t: u[1].slice(0,55), l: u[1] };
    const p = rf.match(/`([^`]+)`/);
    if (p) return { t: p[1].slice(0,55), l: '' };
    return { t: rf.slice(0,55), l: '' };
  });

  const plabel = progress === '✅完成' ? 'Done' : /[\u{1F504}\u{1F6A7}]/u.test(progress) ? 'In progress' : progress;
  const pcls = progress === '✅完成' ? 'done' : /[\u{1F504}\u{1F6A7}]/u.test(progress) ? 'wip' : 'other';

  // Parse progress into numeric % and stage label
  let pct=0, stageLabel='';
  if(progress==='✅完成'){pct=100;stageLabel='已完成';}
  else if(progress.includes('🔍')||progress.includes('验证')){pct=85;stageLabel='验证中';}
  else if(progress.includes('🛠️')){
    const parts=progress.match(/P\d+/g)||[];
    const doneP=progress.match(/P\d+✅/g)||[];
    pct=Math.round((doneP.length/Math.max(1,parts.length))*70+10);
    stageLabel='实施中';
  }
  else if(progress.includes('🎨')){pct=25;stageLabel='设计中';}
  else if(progress.includes('💡')){pct=5;stageLabel='想法';}
  else{pct=50;stageLabel=progress.slice(0,12);}

  const parent = usBlocks.find(u => u.id === (us.match(/^(US-\d+)/) || [])[1]);
  const req = { id, name, us, desc, progress, current, plabel, pcls, pct, stageLabel, feat: featD, exc: excD, ref: refD };
  if (parent) parent.reqs.push(req);
  else {
    let orph = usBlocks.find(u => u.id === '__orphan__');
    if (!orph) { orph = { id:'__orphan__', label:'Other', story:'', reqs:[] }; usBlocks.push(orph); }
    orph.reqs.push(req);
  }

  const usIdx = usBlocks.findIndex(u => u.id === (us.match(/^(US-\d+)/) || [])[1]);
  for (const f of feat) {
    const dm = f.match(/(\d{8})/);
    if (dm) allItems.push({ date: dm[1], usIdx: usIdx >= 0 ? usIdx : 0, type: 'feat', name: (featD.find(fd => f.includes(fd.t))?.t || f.replace(/`/g,'').replace(/^features\/\d{8}-?/,'').slice(0,60)).replace(/✅$/,'').trim(), reqID: id });
  }
  for (const x of exc) {
    const dm = x.match(/(\d{8})/);
    if (dm) allItems.push({ date: dm[1], usIdx: usIdx >= 0 ? usIdx : 0, type: 'exc', name: x.replace(/`/g,'').replace(/^exception_deal\/\d{8}_?/,'').replace(/\.md$/,'').replace(/\s+[✅🔄]/gu,'').trim().slice(0,60), reqID: id });
  }
}

const activeUS = usBlocks.filter(u => u.reqs.length > 0);
const totalReqs = activeUS.reduce((s, u) => s + u.reqs.length, 0);

// ── Kanban helpers ─────────────────────────────────────────
function dot(st) {
  return st==='done'?'<i class="dot d-done">●</i>':
         st==='wip'?'<i class="dot d-wip">○</i>':
         st==='plan'?'<i class="dot d-plan">○</i>':
         st==='verify'?'<i class="dot d-verify">◇</i>':'';
}
const US_COLORS = [
  '#4b7bec','#8854d0','#20bf6b','#fa8231','#eb3b5a','#e056a0','#0fb9b1','#45aaf2',
];

// Kanban HTML — 列宽按 REQ 数量动态分配
const maxReqsInCol = Math.max(...activeUS.map(u => u.reqs.length), 1);
const colWidth = Math.min(560, Math.max(480, 360 + maxReqsInCol * 40));
const usSections = activeUS.map((u, ui) => {
  const done = u.reqs.filter(r => r.progress==='✅完成').length;
  const active = u.reqs.length - done;
  const c = US_COLORS[ui % US_COLORS.length];
  return `<section class="us" style="--us-c:${c};flex:0 0 ${colWidth}px">
<div class="us-h"><div class="us-hl"><span class="us-id">${esc(u.id)}</span> <span class="us-label">${esc(u.label)}</span></div><div class="us-hr"><span>${u.reqs.length} REQs</span>${active ? '<em class="act">'+active+' active</em>' : '<em class="ok">all done</em>'}</div></div>
${u.story ? '<div class="us-story">'+esc(u.story)+'</div>' : ''}
<div class="rc-grid">
${u.reqs.map(r => `<div class="card"><div class="ct"><span class="cid">${esc(r.id)}</span><span class="badge ${r.pcls}">${esc(r.plabel)}</span></div><div class="cn">${esc(r.name)}</div>${r.desc ? '<div class="cd">'+esc(r.desc)+'</div>' : ''}${r.current ? '<div class="cc">'+esc(r.current)+'</div>' : ''}${r.feat.length ? '<div class="cl"><div class="cl-hd">Features <em>'+r.feat.length+'</em></div>'+r.feat.map(f => '<span class="li">'+dot(f.s)+esc(f.t)+'</span>').join('')+'</div>' : ''}${r.exc.length ? '<div class="cl"><div class="cl-hd">Exceptions <em>'+r.exc.length+'</em></div>'+r.exc.map(x => '<span class="li">'+dot(x.s)+esc(x.t)+'</span>').join('')+'</div>' : ''}${r.ref.length ? '<div class="cl"><div class="cl-hd">References <em>'+r.ref.length+'</em></div>'+r.ref.map(rf => '<span class="li">'+(rf.l ? '<a href="'+esc(rf.l)+'" target="_blank">'+esc(rf.t)+'</a>' : esc(rf.t))+'</span>').join('')+'</div>' : ''}</div>`).join('\n')}
</div></section>`;
}).join('\n');

// ── Timeline: Calendar heatmap ─────────────────────────────
const GRID_START = new Date(2026,2,30); // Mon Mar 30 (contains Apr 1)
const GRID_END = new Date(2026,7,31);
const totalDays = Math.floor((GRID_END - GRID_START) / 86400000) + 1;
const numWeeks = Math.ceil(totalDays / 7);

const byDate = {};
const byDateItems = {};
for (const it of allItems) {
  byDate[it.date] = (byDate[it.date]||0)+1;
  if (!byDateItems[it.date]) byDateItems[it.date] = [];
  byDateItems[it.date].push(it);
}

const CELL=28, CGAP=4, CTOP=56, CLEFT=84;
const CH=7*(CELL+CGAP), CW=numWeeks*(CELL+CGAP);
const CWIDTH=CLEFT+CW+100, CHEIGHT=CTOP+CH+200;

// Build per-date items JSON for JS consumption
const tipData = {};
for (const [ds, items] of Object.entries(byDateItems)) {
  tipData[ds] = items.map(it => ({ r: it.reqID, n: it.name.slice(0,60), t: it.type }));
}

let cells='';
for (let d=0; d<totalDays; d++) {
  const dt = new Date(GRID_START); dt.setDate(dt.getDate()+d);
  const ds = dt.toISOString().slice(0,10).replace(/-/g,'');
  const count = byDate[ds]||0;
  const w=Math.floor(d/7), dr=(dt.getDay()+6)%7;
  const x=CLEFT+w*(CELL+CGAP), y=CTOP+dr*(CELL+CGAP);
  let fill='#f0ede4';
  if(count>=8) fill='#1a4d7e';
  else if(count>=5) fill='#2d6fa8';
  else if(count>=3) fill='#4b8ec9';
  else if(count>=1) fill='#a8d0f0';
  cells+='<rect x="'+x+'" y="'+y+'" width="'+CELL+'" height="'+CELL+'" rx="4" fill="'+fill+'" class="cal-cell" data-date="'+ds+'" data-count="'+count+'"/>\n';
}

const mlist=[
  {label:'四月',start:new Date(2026,3,1)},{label:'五月',start:new Date(2026,4,1)},
  {label:'六月',start:new Date(2026,5,1)},{label:'七月',start:new Date(2026,6,1)},
  {label:'八月',start:new Date(2026,7,1)},
];
const mHeaders=mlist.map(m=>{
  const w=Math.floor((m.start-GRID_START)/86400000/7), x=CLEFT+w*(CELL+CGAP);
  return '<text x="'+x+'" y="24" class="tl-mh">'+m.label+'</text><line x1="'+x+'" y1="30" x2="'+x+'" y2="'+(CTOP+CH)+'" class="tl-sep"/>';
}).join('\n');

const dHeaders='一二三四五六日'.split('').map((dn,i)=>{
  const y=CTOP+i*(CELL+CGAP)+CELL-4;
  return '<text x="'+(CLEFT-12)+'" y="'+y+'" class="tl-dow">'+dn+'</text>';
}).join('\n');

const usLegend = activeUS.map((u,ui)=>{
  const c=US_COLORS[ui%US_COLORS.length];
  const cnt=allItems.filter(it=>it.usIdx===ui).length;
  return '<span class="us-ld"><span class="us-ld-dot" style="background:'+c+'"></span>'+esc(u.id)+' <em>'+cnt+'</em></span>';
}).join('');

const heatmapSVG='<svg viewBox="0 0 '+CWIDTH+' '+CHEIGHT+'" style="max-width:'+CWIDTH+'px;width:100%">\n'+mHeaders+'\n'+dHeaders+'\n'+cells+'\n</svg>';

// ── Progress Panorama ─────────────────────────────────────
const allReqsSorted = activeUS.flatMap(u => u.reqs.map(r => ({...r, usID: u.id, usLabel: u.label, usIdx: activeUS.indexOf(u)})));

const progressPanoramaHTML = '<div id="progress" class="view">'+
'<div class="pg-wrap">'+
'<p class="pg-intro">18 条需求，按用户故事分组。进度条基于 emoji 链自动估算（💡5% → 🎨25% → 🛠️50-70% → 🔍85% → ✅100%）</p>'+
'<div class="pg-summary-row">'+
  '<div class="pg-summary-item"><span class="pg-summary-num" style="color:#10b981">'+(allReqsSorted.filter(r=>r.pct>=100).length)+'</span> 已完成</div>'+
  '<div class="pg-summary-item"><span class="pg-summary-num" style="color:#f59e0b">'+(allReqsSorted.filter(r=>r.pct>=50&&r.pct<100).length)+'</span> 进行中</div>'+
  '<div class="pg-summary-item"><span class="pg-summary-num" style="color:#aaa">'+(allReqsSorted.filter(r=>r.pct<50).length)+'</span> 未开始</div>'+
  '<div class="pg-summary-item"><span class="pg-summary-num" style="color:#6366f1">'+Math.round(allReqsSorted.reduce((s,r)=>s+r.pct,0)/allReqsSorted.length)+'%</span> 整体进度</div>'+
'</div>'+
activeUS.map((u,ui) => {
  const c = US_COLORS[ui % US_COLORS.length];
  return '<div class="pg-us-group">'+
    '<div class="pg-us-head" style="border-left:4px solid '+c+'">'+
      '<span class="pg-us-id" style="background:'+c+'">'+esc(u.id)+'</span> '+
      '<span class="pg-us-label">'+esc(u.label)+'</span>'+
      '<span class="pg-us-meta">'+u.reqs.length+' REQs · '+
      u.reqs.filter(r=>r.pct>=100).length+' done</span>'+
    '</div>'+
    u.reqs.map(r => {
      const pctColor = r.pct>=100 ? '#10b981' : r.pct>=80 ? '#4b8ec9' : r.pct>=50 ? '#f59e0b' : r.pct>0 ? '#e0e0e0' : '#f0ede4';
      const barBg = r.pct>=100 ? '#d1fae5' : r.pct>=80 ? '#dbeafe' : r.pct>=50 ? '#fef3c7' : '#f5f5f5';
      return '<div class="pg-bar-row">'+
        '<div class="pg-bar-label"><span class="pg-bar-id">'+esc(r.id)+'</span> '+esc(r.name)+'</div>'+
        '<div class="pg-bar-wrap">'+
          '<div class="pg-bar-track" style="background:'+barBg+'">'+
            '<div class="pg-bar-fill" style="width:'+r.pct+'%;background:'+pctColor+'"></div>'+
          '</div>'+
          '<span class="pg-bar-pct" style="color:'+pctColor+'">'+r.pct+'%</span>'+
          '<span class="pg-bar-stage">'+esc(r.stageLabel)+'</span>'+
          '<span class="pg-bar-feat">'+(r.feat.filter(f=>f.s==='done').length)+'/'+r.feat.length+' feat</span>'+
        '</div>'+
      '</div>';
    }).join('')+
  '</div>';
}).join('')+
'</div></div>';

// ── Stats ──────────────────────────────────────────────────
const doneReqs = activeUS.reduce((s,u) => s + u.reqs.filter(r => r.progress==='✅完成').length, 0);

const statsBar = `<div class="stats-bar">
  <div class="stat"><span class="stat-num">${totalReqs}</span><span class="stat-label">REQs</span></div>
  <div class="stat"><span class="stat-num">${doneReqs}</span><span class="stat-label">已完成</span></div>
  <div class="stat"><span class="stat-num">${allItems.length}</span><span class="stat-label">功能+异常</span></div>
  <div class="stat"><span class="stat-num">${activeUS.length}</span><span class="stat-label">用户故事</span></div>
  <div class="stat"><span class="stat-num">${Math.round(allReqsSorted.reduce((s,r)=>s+r.pct,0)/allReqsSorted.length)}%</span><span class="stat-label">整体进度</span></div>
</div>`;

const timelineHTML='<div id="timeline" class="view">'+
'<p class="tl-intro">每个方块代表一天，颜色越深 = 当日交付越多。'+(allItems.length)+' 项功能+异常，跨越 2026 年 4 月至 8 月。</p>'+
'<div class="tl-legends">'+
'<div class="tl-legend">'+
'<span><span class="tl-legend-sq" style="background:#f0ede4"></span>无</span>'+
'<span><span class="tl-legend-sq" style="background:#a8d0f0"></span>1–2</span>'+
'<span><span class="tl-legend-sq" style="background:#4b8ec9"></span>3–4</span>'+
'<span><span class="tl-legend-sq" style="background:#2d6fa8"></span>5–7</span>'+
'<span><span class="tl-legend-sq" style="background:#1a4d7e"></span>8+</span>'+
'</div>'+
'<div class="tl-us-legend">'+usLegend+'</div>'+
'</div>'+
heatmapSVG+
'</div>';

// ── Tip data as JS object ──────────────────────────────────
const tipDataJSON = JSON.stringify(tipData);

// ── Full HTML ──────────────────────────────────────────────
const html=`<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>PM — ${esc(projectName)}</title>
<style>
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
html{font-size:17px}
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans SC",sans-serif;background:#fdfaf5;color:#2c2c2c;min-height:100vh}
header{padding:16px 32px 12px;border-bottom:1px solid #e8e2d8;background:#fdfaf5;position:sticky;top:0;z-index:10}
header h1{font-size:1.15rem;font-weight:600;margin-bottom:3px}
header p{font-size:0.75rem;color:#aaa}

.stats-bar{display:flex;gap:40px;padding:18px 32px 6px;background:#fdfaf5;position:sticky;top:71px;z-index:8}
.stat{display:flex;flex-direction:column;align-items:center;gap:1px}
.stat-num{font-size:1.5rem;font-weight:700;color:#2c2c2c;line-height:1}
.stat-label{font-size:0.65rem;color:#aaa;text-transform:uppercase;letter-spacing:.5px}

.tabs{display:flex;gap:2px;padding:12px 32px 0;position:sticky;top:138px;z-index:9;background:#fdfaf5}
.tab-btn{padding:7px 24px;border-radius:7px 7px 0 0;border:1px solid transparent;border-bottom:none;background:transparent;color:#999;font-size:0.82rem;cursor:pointer;transition:all .15s}
.tab-btn:hover{color:#555}
.tab-btn.active{background:#fff;border-color:#e8e2d8;color:#2c2c2c;font-weight:600}
.view{display:none}
.view.active{display:block}
#kanban.active{display:flex;gap:18px;padding:18px 32px 80px;overflow-x:auto;align-items:flex-start}
.us{display:flex;flex-direction:column;gap:12px;min-width:0}
.us-h{display:flex;align-items:center;justify-content:space-between;padding:12px 18px;background:color-mix(in srgb,var(--us-c) 5%,#fdfaf5);border-radius:10px;border-left:4px solid var(--us-c)}
.us-hl{display:flex;align-items:center;gap:10px;font-weight:600;font-size:0.92rem}
.us-id{font-size:0.66rem;font-weight:700;color:#fff;background:var(--us-c);padding:3px 10px;border-radius:4px;letter-spacing:.4px}
.us-hr{font-size:0.72rem;color:#999;display:flex;gap:10px}
.us-hr .act{color:#d97706;font-weight:600;font-style:normal}
.us-hr .ok{color:#10b981;font-weight:600;font-style:normal}
.us-story{font-size:0.76rem;color:#aaa;padding:2px 6px 0;line-height:1.5;margin-bottom:4px}
.rc-grid{display:flex;flex-direction:column;gap:12px}
.card{background:#fff;border:1px solid #e8e2d8;border-radius:12px;padding:18px 20px;box-shadow:0 1px 6px rgba(0,0,0,0.05)}
.ct{display:flex;align-items:center;gap:10px;margin-bottom:8px}
.cid{font-size:0.66rem;font-weight:700;color:#fff;background:#555;padding:2px 10px;border-radius:4px;letter-spacing:.3px}
.badge{font-size:0.66rem;font-weight:600;padding:2px 10px;border-radius:999px}
.badge.done{background:#d1fae5;color:#065f46}.badge.wip{background:#fef3c7;color:#92400e}.badge.other{background:#f3f4f6;color:#6b7280}
.cn{font-weight:600;font-size:1.05rem;margin-bottom:8px;line-height:1.4;color:#1a1a1a}
.cd{font-size:0.85rem;color:#777;margin-bottom:8px;line-height:1.5}
.cc{font-size:0.8rem;color:#888;margin-bottom:10px;line-height:1.5}
.cl{margin-bottom:8px;line-height:1.7}
.cl-hd{font-size:0.68rem;font-weight:600;color:#aaa;text-transform:uppercase;letter-spacing:.6px;margin-bottom:6px;padding-bottom:4px;border-bottom:1px solid #f0ebe0}
.cl-hd em{font-style:normal;color:#888;margin-left:5px}
.cl .li{display:block;padding:2px 0 2px 16px;font-size:0.82rem;color:#555;word-break:break-word;overflow-wrap:break-word}
.cl a{color:#6366f1;text-decoration:none}
.cl a:hover{text-decoration:underline}
.dot{font-style:normal;font-size:0.68rem;margin-right:5px}
.d-done{color:#10b981}.d-wip{color:#f59e0b}.d-plan{color:#3b82f6}.d-verify{color:#f97316}

/* ── Timeline ── */
#timeline{padding:18px 32px 80px;overflow-x:auto}
.tl-intro{font-size:0.85rem;color:#aaa;margin-bottom:10px}
.tl-legends{display:flex;gap:32px;align-items:center;margin-bottom:14px;flex-wrap:wrap}
.tl-legend{display:flex;gap:14px}
.tl-legend span{font-size:0.75rem;color:#999;display:flex;align-items:center;gap:5px}
.tl-legend-sq{width:20px;height:20px;border-radius:4px;display:inline-block}
.tl-us-legend{display:flex;gap:18px;flex-wrap:wrap}
.us-ld{font-size:0.75rem;color:#999;display:flex;align-items:center;gap:4px}
.us-ld em{color:#aaa;font-style:normal;font-size:0.66rem}
.us-ld-dot{width:10px;height:10px;border-radius:2px;display:inline-block}
.tl-mh{font-size:0.85rem;fill:#888;font-weight:700}
.tl-dow{font-size:0.68rem;fill:#bbb;text-anchor:end;dominant-baseline:central}
.tl-sep{stroke:#e0d8c8;stroke-width:1.5}
.cal-cell{cursor:pointer;transition:opacity .15s}
.cal-cell:hover{opacity:0.65}
.tl-tip{position:fixed;padding:10px 16px;background:rgba(0,0,0,0.85);color:#fff;font-size:0.78rem;border-radius:8px;pointer-events:none;z-index:999;max-width:420px;line-height:1.55;opacity:0;transition:opacity .12s}
.tl-tip.show{opacity:1}
.tl-tip b{display:block;font-size:0.85rem;margin-bottom:2px}
.tl-tip .tip-count{display:block;font-size:0.7rem;color:#aaa;margin-bottom:4px}
.tl-tip .tip-item{display:block;font-size:0.73rem;padding:1px 0;color:#ddd}
.tl-tip .tip-item .tid{color:#95c8f0;margin-right:4px;font-weight:600}

@media(max-width:768px){#kanban{flex-direction:column;overflow-x:visible}.us{flex:1 1 auto;width:100%}}

/* ── Progress Panorama ── */
#progress{padding:18px 32px 80px;max-width:1100px}
.pg-intro{font-size:0.82rem;color:#aaa;margin-bottom:18px}
.pg-summary-row{display:flex;gap:40px;margin-bottom:32px;flex-wrap:wrap}
.pg-summary-item{font-size:0.8rem;color:#888}
.pg-summary-num{font-size:1.6rem;font-weight:700;margin-right:4px}
.pg-us-group{margin-bottom:28px}
.pg-us-head{display:flex;align-items:center;gap:8px;padding:8px 14px;margin-bottom:10px;background:#f9f6f0;border-radius:8px}
.pg-us-id{font-size:0.62rem;font-weight:700;color:#fff;padding:2px 8px;border-radius:3px}
.pg-us-label{font-size:0.85rem;font-weight:600}
.pg-us-meta{font-size:0.7rem;color:#aaa;margin-left:auto}
.pg-bar-row{margin-bottom:10px}
.pg-bar-label{font-size:0.82rem;color:#444;margin-bottom:4px;display:flex;align-items:center;gap:6px}
.pg-bar-id{font-size:0.6rem;font-weight:700;color:#fff;background:#777;padding:1px 7px;border-radius:3px;white-space:nowrap}
.pg-bar-wrap{display:flex;align-items:center;gap:10px}
.pg-bar-track{flex:1;height:18px;border-radius:9px;overflow:hidden;position:relative}
.pg-bar-fill{height:100%;border-radius:9px;transition:width .3s}
.pg-bar-pct{font-size:0.72rem;font-weight:700;min-width:38px;text-align:right}
.pg-bar-stage{font-size:0.7rem;color:#999;min-width:48px}
.pg-bar-feat{font-size:0.68rem;color:#bbb;min-width:60px;text-align:right}
</style>
</head>
<body>
<header><h1>📋 ${esc(projectName)}</h1><p>Updated ${esc(lastUpdated||'—')} · PM.md</p></header>
${statsBar}
<div class="tabs">
<button class="tab-btn active" onclick="switchView('kanban')">看板</button>
<button class="tab-btn" onclick="switchView('progress')">进度全景</button>
<button class="tab-btn" onclick="switchView('timeline')">时间线</button>
</div>
<div id="kanban" class="view active">${usSections}</div>
${progressPanoramaHTML}
${timelineHTML}
<div class="tl-tip" id="tlTip"></div>
<script>
var TIPDATA = ${tipDataJSON};
var tip=document.getElementById('tlTip');
document.querySelectorAll('.cal-cell').forEach(function(el){
  el.addEventListener('mouseenter',function(e){
    var ds=el.dataset.date, count=el.dataset.count;
    var m=ds.slice(4,6), d=ds.slice(6);
    var h='<b>'+m+'/'+d+'</b><span class="tip-count">'+count+' items</span>';
    var items=TIPDATA[ds];
    if(items&&items.length){for(var i=0;i<items.length;i++){h+='<span class="tip-item"><span class="tid">'+items[i].r+'</span>'+items[i].n+'</span>'}}
    tip.innerHTML=h;tip.classList.add('show');
  });
  el.addEventListener('mousemove',function(e){tip.style.left=(e.clientX+14)+'px';tip.style.top=(e.clientY-36)+'px'});
  el.addEventListener('mouseleave',function(){tip.classList.remove('show')});
});
function switchView(v){
  document.querySelectorAll('.view').forEach(function(el){el.classList.remove('active')});
  document.getElementById(v).classList.add('active');
  document.querySelectorAll('.tab-btn').forEach(function(bt,i){
    bt.classList.toggle('active',(i===0&&v==='kanban')||(i===1&&v==='progress')||(i===2&&v==='timeline'));
  });
}
</script>
</body>
</html>`;

fs.writeFileSync(outPath, html, 'utf-8');
console.log('OK kanban.html — '+totalReqs+' REQs, '+activeUS.length+' US, '+allItems.length+' timeline items');
for (const u of activeUS) console.log('  '+u.id+' '+u.label+': '+u.reqs.length+' REQ');
