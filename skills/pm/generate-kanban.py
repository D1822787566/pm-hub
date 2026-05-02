#!/usr/bin/env python3
"""
PM Kanban — US 分组看板 + 日历热力图时间线 + 进度全景。
零依赖，纯 Python 标准库。所有条目全部展开，不折叠不隐藏。

用法:
  python generate-kanban.py [PM.md路径] [输出路径]
  python generate-kanban.py                        # 默认 PM.md → kanban.html
  python generate-kanban.py ../other-project/PM.md # 跨项目
"""

import sys, os, re, json, html as html_mod

pm_path = sys.argv[1] if len(sys.argv) > 1 else 'PM.md'
out_path = sys.argv[2] if len(sys.argv) > 2 else 'kanban.html'

if not os.path.exists(pm_path):
    print('PM.md not found', file=sys.stderr); sys.exit(1)

with open(pm_path, 'r', encoding='utf-8') as f:
    md = f.read()


def esc(s):
    return html_mod.escape(str(s), quote=True)


def extract_list_items(block, section_name):
    hm = re.search(r'^- ' + re.escape(section_name) + r':\s*$', block, re.MULTILINE)
    if not hm:
        return []
    lines = block[hm.end():].split('\n')
    items = []
    stoppers = re.compile(r'^\s*-\s*(功能|异常|参考资料):\s*$')
    for ln in lines:
        if stoppers.match(ln):
            break
        if re.match(r'^\s*---\s*$', ln):
            break
        if re.match(r'^\s*- ', ln):
            it = re.sub(r'^\s*-\s*', '', ln).strip()
            if it and it != '（无）':
                items.append(it)
    return items


# ── Parse PM.md ──────────────────────────────────────────

title_match = re.search(r'^#\s*PM\.md\s*[-–—]\s*(.+)', md, re.MULTILINE)
project_name = title_match.group(1) if title_match else 'Project'
updated_match = re.search(r'最后更新[：:]\s*(.+)', md)
last_updated = updated_match.group(1) if updated_match else ''

# L2
us_blocks = []
l2s = md.find('## L2')
l3s = md.find('## L3')
l2 = md[l2s:l3s] if l2s >= 0 and l3s > l2s else ''
for m in re.finditer(r'### (US-\d+):\s*(.+)\n([\s\S]*?)(?=\n### US-|\n## L3|$)', l2):
    story_m = re.search(r'^>\s*(.+)', m.group(3), re.MULTILINE)
    story = story_m.group(1) if story_m else ''
    us_blocks.append({
        'id': m.group(1), 'label': m.group(2).strip(),
        'story': story, 'reqs': []
    })

# L3
all_items = []
req_blocks = [b for b in re.split(r'\n(?=### REQ-)', md)[1:] if b.strip()]
for block in req_blocks:
    hm = re.match(r'###\s*(REQ-\d+):?\s*(.+)', block)
    if not hm:
        continue
    req_id, req_name = hm.group(1), hm.group(2).strip()
    us_match = re.search(r'\*\*归属\*\*:\s*(.+)', block)
    us = us_match.group(1) if us_match else ''
    desc_match = re.search(r'\*\*描述\*\*:\s*(.+)', block)
    desc = desc_match.group(1) if desc_match else ''
    prog_match = re.search(r'\*\*进度\*\*:\s*(.+)', block)
    progress = prog_match.group(1) if prog_match else ''
    curr_match = re.search(r'\*\*当前\*\*:\s*(.+)', block)
    current = curr_match.group(1) if curr_match else ''

    feat = extract_list_items(block, '功能')
    exc = extract_list_items(block, '异常')
    ref = extract_list_items(block, '参考资料')

    feat_d = []
    for f in feat:
        t = re.sub(r'^`?features/', '', f)
        t = re.sub(r'^`?docs/[^`]*/', '', t)
        t = t.replace('`', '').strip()
        t = re.sub(r'\s*[✅🔄📝🔍🛠️🚀⏸️❌]+\s*\S*\s*$', '', t).strip()
        if '✅' in f:
            st = 'done'
        elif re.search(r'[\U0001F504\U0001F6A7]', f):
            st = 'wip'
        elif '\U0001F4DD' in f:
            st = 'plan'
        elif '\U0001F50D' in f:
            st = 'verify'
        else:
            st = ''
        feat_d.append({'t': t, 's': st})

    exc_d = []
    for x in exc:
        xm = re.search(r'`exception_deal/([^`]+)`', x)
        t = xm.group(1) if xm else x[:55]
        t = re.sub(r'\s+[✅🔄\U0001F504]', '', t).strip()
        st = 'done' if '✅' in x else ('wip' if re.search(r'[\U0001F504\U0001F6A7]', x) else '')
        exc_d.append({'t': t, 's': st})

    ref_d = []
    for rf in ref:
        u = re.match(r'(https?://[^\s]+)', rf)
        if u:
            ref_d.append({'t': u.group(1)[:55], 'l': u.group(1)})
        else:
            p = re.search(r'`([^`]+)`', rf)
            if p:
                ref_d.append({'t': p.group(1)[:55], 'l': ''})
            else:
                ref_d.append({'t': rf[:55], 'l': ''})

    if progress == '✅完成':
        plabel = 'Done'
        pcls = 'done'
    elif re.search(r'[\U0001F504\U0001F6A7]', progress):
        plabel = 'In progress'
        pcls = 'wip'
    else:
        plabel = progress
        pcls = 'other'

    # Parse progress into numeric %
    if progress == '✅完成':
        pct, stage_label = 100, '已完成'
    elif '🔍' in progress or '验证' in progress:
        pct, stage_label = 85, '验证中'
    elif '🛠️' in progress:
        parts = re.findall(r'P\d+', progress)
        done_p = re.findall(r'P\d+✅', progress)
        pct = round(len(done_p) / max(1, len(parts)) * 70 + 10)
        stage_label = '实施中'
    elif '🎨' in progress:
        pct, stage_label = 25, '设计中'
    elif '💡' in progress:
        pct, stage_label = 5, '想法'
    elif '📝' in progress:
        pct, stage_label = 15, '规划中'
    else:
        pct, stage_label = 50, progress[:12]

    us_id_match = re.match(r'(US-\d+)', us)
    parent = next((u for u in us_blocks if u['id'] == (us_id_match.group(1) if us_id_match else '')), None)
    req = {
        'id': req_id, 'name': req_name, 'us': us, 'desc': desc,
        'progress': progress, 'current': current,
        'plabel': plabel, 'pcls': pcls, 'pct': pct, 'stageLabel': stage_label,
        'feat': feat_d, 'exc': exc_d, 'ref': ref_d
    }
    if parent:
        parent['reqs'].append(req)
    else:
        orphan = next((u for u in us_blocks if u['id'] == '__orphan__'), None)
        if not orphan:
            orphan = {'id': '__orphan__', 'label': 'Other', 'story': '', 'reqs': []}
            us_blocks.append(orphan)
        orphan['reqs'].append(req)

    us_idx = next((i for i, u in enumerate(us_blocks) if u['id'] == (us_id_match.group(1) if us_id_match else '')), 0)

    for f in feat:
        dm = re.search(r'(\d{8})', f)
        if dm:
            # clean feature name
            fd_match = next((fd for fd in feat_d if fd['t'] in f), None)
            name = (fd_match['t'] if fd_match else
                    re.sub(r'`', '', f).replace('features/', '').replace(
                        re.search(r'\d{8}-?', f).group() if re.search(r'\d{8}-?', f) else '', ''
                    )[:60]).replace('✅', '').strip()
            all_items.append({
                'date': dm.group(1), 'usIdx': max(us_idx, 0),
                'type': 'feat', 'name': name, 'reqID': req_id
            })

    for x in exc:
        dm = re.search(r'(\d{8})', x)
        if dm:
            name = re.sub(r'`', '', x)
            name = re.sub(r'^exception_deal/\d{8}_?', '', name)
            name = re.sub(r'\.md$', '', name)
            name = re.sub(r'\s+[✅🔄]', '', name).strip()[:60]
            all_items.append({
                'date': dm.group(1), 'usIdx': max(us_idx, 0),
                'type': 'exc', 'name': name, 'reqID': req_id
            })

active_us = [u for u in us_blocks if u['reqs']]
total_reqs = sum(len(u['reqs']) for u in active_us)

US_COLORS = [
    '#4b7bec', '#8854d0', '#20bf6b', '#fa8231',
    '#eb3b5a', '#e056a0', '#0fb9b1', '#45aaf2',
]


def dot(st):
    if st == 'done':
        return '<i class="dot d-done">●</i>'
    elif st == 'wip':
        return '<i class="dot d-wip">○</i>'
    elif st == 'plan':
        return '<i class="dot d-plan">○</i>'
    elif st == 'verify':
        return '<i class="dot d-verify">◇</i>'
    return ''


# ── Kanban HTML ───────────────────────────────────────────
max_reqs = max((len(u['reqs']) for u in active_us), default=1)
col_width = min(560, max(480, 360 + max_reqs * 40))

us_sections = []
for ui, u in enumerate(active_us):
    done_count = sum(1 for r in u['reqs'] if r['progress'] == '✅完成')
    active_count = len(u['reqs']) - done_count
    c = US_COLORS[ui % len(US_COLORS)]
    cards = []
    for r in u['reqs']:
        card = (
            f'<div class="card">'
            f'<div class="ct"><span class="cid">{esc(r["id"])}</span>'
            f'<span class="badge {r["pcls"]}">{esc(r["plabel"])}</span></div>'
            f'<div class="cn">{esc(r["name"])}</div>'
        )
        if r['desc']:
            card += f'<div class="cd">{esc(r["desc"])}</div>'
        if r['current']:
            card += f'<div class="cc">{esc(r["current"])}</div>'
        if r['feat']:
            card += (
                f'<div class="cl"><div class="cl-hd">Features <em>{len(r["feat"])}</em></div>'
                + ''.join(f'<span class="li">{dot(f["s"])}{esc(f["t"])}</span>' for f in r['feat'])
                + '</div>'
            )
        if r['exc']:
            card += (
                f'<div class="cl"><div class="cl-hd">Exceptions <em>{len(r["exc"])}</em></div>'
                + ''.join(f'<span class="li">{dot(x["s"])}{esc(x["t"])}</span>' for x in r['exc'])
                + '</div>'
            )
        if r['ref']:
            card += (
                f'<div class="cl"><div class="cl-hd">References <em>{len(r["ref"])}</em></div>'
                + ''.join(
                    f'<span class="li">'
                    + (f'<a href="{esc(rf["l"])}" target="_blank">{esc(rf["t"])}</a>' if rf['l'] else esc(rf['t']))
                    + '</span>'
                    for rf in r['ref']
                )
                + '</div>'
            )
        card += '</div>'
        cards.append(card)

    html = (
        f'<section class="us" style="--us-c:{c};flex:0 0 {col_width}px">'
        f'<div class="us-h"><div class="us-hl"><span class="us-id">{esc(u["id"])}</span> '
        f'<span class="us-label">{esc(u["label"])}</span></div>'
        f'<div class="us-hr"><span>{len(u["reqs"])} REQs</span>'
        + (f'<em class="act">{active_count} active</em>' if active_count else '<em class="ok">all done</em>')
        + '</div></div>'
        + (f'<div class="us-story">{esc(u["story"])}</div>' if u['story'] else '')
        + '<div class="rc-grid">' + '\n'.join(cards) + '</div></section>'
    )
    us_sections.append(html)


# ── Timeline: Calendar heatmap ───────────────────────────
GS_Y, GS_M, GS_D = 2026, 2, 30  # Mon Mar 30
GE_Y, GE_M, GE_D = 2026, 7, 31
from datetime import date, timedelta
grid_start = date(GS_Y, GS_M + 1, GS_D)
grid_end = date(GE_Y, GE_M + 1, GE_D)
total_days = (grid_end - grid_start).days + 1
num_weeks = (total_days + 6) // 7

by_date = {}
by_date_items = {}
for it in all_items:
    ds = it['date']
    by_date[ds] = by_date.get(ds, 0) + 1
    by_date_items.setdefault(ds, []).append(it)

CELL, CGAP, CTOP, CLEFT = 28, 4, 56, 84
CH = 7 * (CELL + CGAP)
CW = num_weeks * (CELL + CGAP)
CWIDTH = CLEFT + CW + 100
CHEIGHT = CTOP + CH + 200

# tip data for JS
tip_data = {}
for ds, items in by_date_items.items():
    tip_data[ds] = [{'r': it['reqID'], 'n': it['name'][:60], 't': it['type']} for it in items]

cells = ''
for d in range(total_days):
    dt = grid_start + timedelta(days=d)
    ds = dt.strftime('%Y%m%d')
    count = by_date.get(ds, 0)
    w = d // 7
    dr = (dt.weekday() + 1) % 7  # Mon=0
    x = CLEFT + w * (CELL + CGAP)
    y = CTOP + dr * (CELL + CGAP)
    if count >= 8:
        fill = '#1a4d7e'
    elif count >= 5:
        fill = '#2d6fa8'
    elif count >= 3:
        fill = '#4b8ec9'
    elif count >= 1:
        fill = '#a8d0f0'
    else:
        fill = '#f0ede4'
    cells += f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="4" fill="{fill}" class="cal-cell" data-date="{ds}" data-count="{count}"/>\n'

mlist = [
    ('四月', date(2026, 4, 1)), ('五月', date(2026, 5, 1)),
    ('六月', date(2026, 6, 1)), ('七月', date(2026, 7, 1)),
    ('八月', date(2026, 8, 1)),
]
m_headers = ''
for label, mstart in mlist:
    w = (mstart - grid_start).days // 7
    x = CLEFT + w * (CELL + CGAP)
    m_headers += (
        f'<text x="{x}" y="24" class="tl-mh">{label}</text>'
        f'<line x1="{x}" y1="30" x2="{x}" y2="{CTOP + CH}" class="tl-sep"/>\n'
    )

d_headers = ''
for i, dn in enumerate('一二三四五六日'):
    y = CTOP + i * (CELL + CGAP) + CELL - 4
    d_headers += f'<text x="{CLEFT - 12}" y="{y}" class="tl-dow">{dn}</text>\n'

us_legend = ''
for ui, u in enumerate(active_us):
    c = US_COLORS[ui % len(US_COLORS)]
    cnt = sum(1 for it in all_items if it['usIdx'] == ui)
    us_legend += (
        f'<span class="us-ld"><span class="us-ld-dot" style="background:{c}"></span>'
        f'{esc(u["id"])} <em>{cnt}</em></span>'
    )

heatmap_svg = (
    f'<svg viewBox="0 0 {CWIDTH} {CHEIGHT}" style="max-width:{CWIDTH}px;width:100%">\n'
    + m_headers + d_headers + cells + '</svg>'
)

# ── Progress Panorama ─────────────────────────────────────
all_reqs = []
for u in active_us:
    for r in u['reqs']:
        all_reqs.append({**r, 'usID': u['id'], 'usLabel': u['label'],
                          'usIdx': active_us.index(u)})

pg_summary_done = sum(1 for r in all_reqs if r['pct'] >= 100)
pg_summary_wip = sum(1 for r in all_reqs if 50 <= r['pct'] < 100)
pg_summary_pending = sum(1 for r in all_reqs if r['pct'] < 50)
pg_avg = round(sum(r['pct'] for r in all_reqs) / max(len(all_reqs), 1))

pg_groups = []
for ui, u in enumerate(active_us):
    c = US_COLORS[ui % len(US_COLORS)]
    rows = []
    for r in u['reqs']:
        if r['pct'] >= 100:
            pct_color, bar_bg = '#10b981', '#d1fae5'
        elif r['pct'] >= 80:
            pct_color, bar_bg = '#4b8ec9', '#dbeafe'
        elif r['pct'] >= 50:
            pct_color, bar_bg = '#f59e0b', '#fef3c7'
        else:
            pct_color, bar_bg = '#e0e0e0', '#f5f5f5'
        done_feats = sum(1 for f in r['feat'] if f['s'] == 'done')
        rows.append(
            f'<div class="pg-bar-row">'
            f'<div class="pg-bar-label"><span class="pg-bar-id">{esc(r["id"])}</span> {esc(r["name"])}</div>'
            f'<div class="pg-bar-wrap">'
            f'<div class="pg-bar-track" style="background:{bar_bg}">'
            f'<div class="pg-bar-fill" style="width:{r["pct"]}%;background:{pct_color}"></div>'
            f'</div>'
            f'<span class="pg-bar-pct" style="color:{pct_color}">{r["pct"]}%</span>'
            f'<span class="pg-bar-stage">{esc(r["stageLabel"])}</span>'
            f'<span class="pg-bar-feat">{done_feats}/{len(r["feat"])} feat</span>'
            f'</div></div>'
        )
    done_in_us = sum(1 for r in u['reqs'] if r['pct'] >= 100)
    pg_groups.append(
        f'<div class="pg-us-group">'
        f'<div class="pg-us-head" style="border-left:4px solid {c}">'
        f'<span class="pg-us-id" style="background:{c}">{esc(u["id"])}</span> '
        f'<span class="pg-us-label">{esc(u["label"])}</span>'
        f'<span class="pg-us-meta">{len(u["reqs"])} REQs · {done_in_us} done</span>'
        f'</div>'
        + ''.join(rows)
        + '</div>'
    )

progress_html = (
    '<div id="progress" class="view">'
    '<div class="pg-wrap">'
    '<p class="pg-intro">18 条需求，按用户故事分组。进度条基于 emoji 链自动估算（💡5% → 🎨25% → 🛠️50-70% → 🔍85% → ✅100%）</p>'
    '<div class="pg-summary-row">'
    f'<div class="pg-summary-item"><span class="pg-summary-num" style="color:#10b981">{pg_summary_done}</span> 已完成</div>'
    f'<div class="pg-summary-item"><span class="pg-summary-num" style="color:#f59e0b">{pg_summary_wip}</span> 进行中</div>'
    f'<div class="pg-summary-item"><span class="pg-summary-num" style="color:#aaa">{pg_summary_pending}</span> 未开始</div>'
    f'<div class="pg-summary-item"><span class="pg-summary-num" style="color:#6366f1">{pg_avg}%</span> 整体进度</div>'
    '</div>'
    + ''.join(pg_groups)
    + '</div></div>'
)

# ── Stats bar ─────────────────────────────────────────────
done_reqs = sum(1 for u in active_us for r in u['reqs'] if r['progress'] == '✅完成')
stats_bar = (
    '<div class="stats-bar">'
    f'<div class="stat"><span class="stat-num">{total_reqs}</span><span class="stat-label">REQs</span></div>'
    f'<div class="stat"><span class="stat-num">{done_reqs}</span><span class="stat-label">已完成</span></div>'
    f'<div class="stat"><span class="stat-num">{len(all_items)}</span><span class="stat-label">功能+异常</span></div>'
    f'<div class="stat"><span class="stat-num">{len(active_us)}</span><span class="stat-label">用户故事</span></div>'
    f'<div class="stat"><span class="stat-num">{pg_avg}%</span><span class="stat-label">整体进度</span></div>'
    '</div>'
)

timeline_html = (
    '<div id="timeline" class="view">'
    + '<p class="tl-intro">每个方块代表一天，颜色越深 = 当日交付越多。'
    + f'{len(all_items)} 项功能+异常，跨越 2026 年 4 月至 8 月。</p>'
    + '<div class="tl-legends">'
    + '<div class="tl-legend">'
    + '<span><span class="tl-legend-sq" style="background:#f0ede4"></span>无</span>'
    + '<span><span class="tl-legend-sq" style="background:#a8d0f0"></span>1–2</span>'
    + '<span><span class="tl-legend-sq" style="background:#4b8ec9"></span>3–4</span>'
    + '<span><span class="tl-legend-sq" style="background:#2d6fa8"></span>5–7</span>'
    + '<span><span class="tl-legend-sq" style="background:#1a4d7e"></span>8+</span>'
    + '</div>'
    + '<div class="tl-us-legend">' + us_legend + '</div>'
    + '</div>'
    + heatmap_svg
    + '</div>'
)

# ── Full HTML ─────────────────────────────────────────────
tip_data_json = json.dumps(tip_data, ensure_ascii=False)

html = f'''<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>PM — {esc(project_name)}</title>
<style>
*,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
html{{font-size:17px}}
body{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans SC",sans-serif;background:#fdfaf5;color:#2c2c2c;min-height:100vh}}
header{{padding:16px 32px 12px;border-bottom:1px solid #e8e2d8;background:#fdfaf5;position:sticky;top:0;z-index:10}}
header h1{{font-size:1.15rem;font-weight:600;margin-bottom:3px}}
header p{{font-size:0.75rem;color:#aaa}}

.stats-bar{{display:flex;gap:40px;padding:18px 32px 6px;background:#fdfaf5;position:sticky;top:71px;z-index:8}}
.stat{{display:flex;flex-direction:column;align-items:center;gap:1px}}
.stat-num{{font-size:1.5rem;font-weight:700;color:#2c2c2c;line-height:1}}
.stat-label{{font-size:0.65rem;color:#aaa;text-transform:uppercase;letter-spacing:.5px}}

.tabs{{display:flex;gap:2px;padding:12px 32px 0;position:sticky;top:138px;z-index:9;background:#fdfaf5}}
.tab-btn{{padding:7px 24px;border-radius:7px 7px 0 0;border:1px solid transparent;border-bottom:none;background:transparent;color:#999;font-size:0.82rem;cursor:pointer;transition:all .15s}}
.tab-btn:hover{{color:#555}}
.tab-btn.active{{background:#fff;border-color:#e8e2d8;color:#2c2c2c;font-weight:600}}
.view{{display:none}}
.view.active{{display:block}}
#kanban.active{{display:flex;gap:18px;padding:18px 32px 80px;overflow-x:auto;align-items:flex-start}}
.us{{display:flex;flex-direction:column;gap:12px;min-width:0}}
.us-h{{display:flex;align-items:center;justify-content:space-between;padding:12px 18px;background:color-mix(in srgb,var(--us-c) 5%,#fdfaf5);border-radius:10px;border-left:4px solid var(--us-c)}}
.us-hl{{display:flex;align-items:center;gap:10px;font-weight:600;font-size:0.92rem}}
.us-id{{font-size:0.66rem;font-weight:700;color:#fff;background:var(--us-c);padding:3px 10px;border-radius:4px;letter-spacing:.4px}}
.us-hr{{font-size:0.72rem;color:#999;display:flex;gap:10px}}
.us-hr .act{{color:#d97706;font-weight:600;font-style:normal}}
.us-hr .ok{{color:#10b981;font-weight:600;font-style:normal}}
.us-story{{font-size:0.76rem;color:#aaa;padding:2px 6px 0;line-height:1.5;margin-bottom:4px}}
.rc-grid{{display:flex;flex-direction:column;gap:12px}}
.card{{background:#fff;border:1px solid #e8e2d8;border-radius:12px;padding:18px 20px;box-shadow:0 1px 6px rgba(0,0,0,0.05)}}
.ct{{display:flex;align-items:center;gap:10px;margin-bottom:8px}}
.cid{{font-size:0.66rem;font-weight:700;color:#fff;background:#555;padding:2px 10px;border-radius:4px;letter-spacing:.3px}}
.badge{{font-size:0.66rem;font-weight:600;padding:2px 10px;border-radius:999px}}
.badge.done{{background:#d1fae5;color:#065f46}}.badge.wip{{background:#fef3c7;color:#92400e}}.badge.other{{background:#f3f4f6;color:#6b7280}}
.cn{{font-weight:600;font-size:1.05rem;margin-bottom:8px;line-height:1.4;color:#1a1a1a}}
.cd{{font-size:0.85rem;color:#777;margin-bottom:8px;line-height:1.5}}
.cc{{font-size:0.8rem;color:#888;margin-bottom:10px;line-height:1.5}}
.cl{{margin-bottom:8px;line-height:1.7}}
.cl-hd{{font-size:0.68rem;font-weight:600;color:#aaa;text-transform:uppercase;letter-spacing:.6px;margin-bottom:6px;padding-bottom:4px;border-bottom:1px solid #f0ebe0}}
.cl-hd em{{font-style:normal;color:#888;margin-left:5px}}
.cl .li{{display:block;padding:2px 0 2px 16px;font-size:0.82rem;color:#555;word-break:break-word;overflow-wrap:break-word}}
.cl a{{color:#6366f1;text-decoration:none}}
.cl a:hover{{text-decoration:underline}}
.dot{{font-style:normal;font-size:0.68rem;margin-right:5px}}
.d-done{{color:#10b981}}.d-wip{{color:#f59e0b}}.d-plan{{color:#3b82f6}}.d-verify{{color:#f97316}}

/* Timeline */
#timeline{{padding:18px 32px 80px;overflow-x:auto}}
.tl-intro{{font-size:0.85rem;color:#aaa;margin-bottom:10px}}
.tl-legends{{display:flex;gap:32px;align-items:center;margin-bottom:14px;flex-wrap:wrap}}
.tl-legend{{display:flex;gap:14px}}
.tl-legend span{{font-size:0.75rem;color:#999;display:flex;align-items:center;gap:5px}}
.tl-legend-sq{{width:20px;height:20px;border-radius:4px;display:inline-block}}
.tl-us-legend{{display:flex;gap:18px;flex-wrap:wrap}}
.us-ld{{font-size:0.75rem;color:#999;display:flex;align-items:center;gap:4px}}
.us-ld em{{color:#aaa;font-style:normal;font-size:0.66rem}}
.us-ld-dot{{width:10px;height:10px;border-radius:2px;display:inline-block}}
.tl-mh{{font-size:0.85rem;fill:#888;font-weight:700}}
.tl-dow{{font-size:0.68rem;fill:#bbb;text-anchor:end;dominant-baseline:central}}
.tl-sep{{stroke:#e0d8c8;stroke-width:1.5}}
.cal-cell{{cursor:pointer;transition:opacity .15s}}
.cal-cell:hover{{opacity:0.65}}
.tl-tip{{position:fixed;padding:10px 16px;background:rgba(0,0,0,0.85);color:#fff;font-size:0.78rem;border-radius:8px;pointer-events:none;z-index:999;max-width:420px;line-height:1.55;opacity:0;transition:opacity .12s}}
.tl-tip.show{{opacity:1}}
.tl-tip b{{display:block;font-size:0.85rem;margin-bottom:2px}}
.tl-tip .tip-count{{display:block;font-size:0.7rem;color:#aaa;margin-bottom:4px}}
.tl-tip .tip-item{{display:block;font-size:0.73rem;padding:1px 0;color:#ddd}}
.tl-tip .tip-item .tid{{color:#95c8f0;margin-right:4px;font-weight:600}}

/* Progress Panorama */
#progress{{padding:18px 32px 80px;max-width:1100px}}
.pg-intro{{font-size:0.82rem;color:#aaa;margin-bottom:18px}}
.pg-summary-row{{display:flex;gap:40px;margin-bottom:32px;flex-wrap:wrap}}
.pg-summary-item{{font-size:0.8rem;color:#888}}
.pg-summary-num{{font-size:1.6rem;font-weight:700;margin-right:4px}}
.pg-us-group{{margin-bottom:28px}}
.pg-us-head{{display:flex;align-items:center;gap:8px;padding:8px 14px;margin-bottom:10px;background:#f9f6f0;border-radius:8px}}
.pg-us-id{{font-size:0.62rem;font-weight:700;color:#fff;padding:2px 8px;border-radius:3px}}
.pg-us-label{{font-size:0.85rem;font-weight:600}}
.pg-us-meta{{font-size:0.7rem;color:#aaa;margin-left:auto}}
.pg-bar-row{{margin-bottom:10px}}
.pg-bar-label{{font-size:0.82rem;color:#444;margin-bottom:4px;display:flex;align-items:center;gap:6px}}
.pg-bar-id{{font-size:0.6rem;font-weight:700;color:#fff;background:#777;padding:1px 7px;border-radius:3px;white-space:nowrap}}
.pg-bar-wrap{{display:flex;align-items:center;gap:10px}}
.pg-bar-track{{flex:1;height:18px;border-radius:9px;overflow:hidden;position:relative}}
.pg-bar-fill{{height:100%;border-radius:9px;transition:width .3s}}
.pg-bar-pct{{font-size:0.72rem;font-weight:700;min-width:38px;text-align:right}}
.pg-bar-stage{{font-size:0.7rem;color:#999;min-width:48px}}
.pg-bar-feat{{font-size:0.68rem;color:#bbb;min-width:60px;text-align:right}}

@media(max-width:768px){{#kanban{{flex-direction:column;overflow-x:visible}}.us{{flex:1 1 auto;width:100%}}}}
</style>
</head>
<body>
<header><h1>📋 {esc(project_name)}</h1><p>Updated {esc(last_updated or '—')} · PM.md</p></header>
{stats_bar}
<div class="tabs">
<button class="tab-btn active" onclick="switchView('kanban')">看板</button>
<button class="tab-btn" onclick="switchView('progress')">进度全景</button>
<button class="tab-btn" onclick="switchView('timeline')">时间线</button>
</div>
<div id="kanban" class="view active">{''.join(us_sections)}</div>
{progress_html}
{timeline_html}
<div class="tl-tip" id="tlTip"></div>
<script>
var TIPDATA = {tip_data_json};
var tip=document.getElementById('tlTip');
document.querySelectorAll('.cal-cell').forEach(function(el){{
  el.addEventListener('mouseenter',function(e){{
    var ds=el.dataset.date, count=el.dataset.count;
    var m=ds.slice(4,6), d=ds.slice(6);
    var h='<b>'+m+'/'+d+'</b><span class="tip-count">'+count+' items</span>';
    var items=TIPDATA[ds];
    if(items&&items.length){{for(var i=0;i<items.length;i++){{h+='<span class="tip-item"><span class="tid">'+items[i].r+'</span>'+items[i].n+'</span>'}}}}
    tip.innerHTML=h;tip.classList.add('show');
  }});
  el.addEventListener('mousemove',function(e){{tip.style.left=(e.clientX+14)+'px';tip.style.top=(e.clientY-36)+'px'}});
  el.addEventListener('mouseleave',function(){{tip.classList.remove('show')}});
}});
function switchView(v){{
  document.querySelectorAll('.view').forEach(function(el){{el.classList.remove('active')}});
  document.getElementById(v).classList.add('active');
  document.querySelectorAll('.tab-btn').forEach(function(bt,i){{
    bt.classList.toggle('active',(i===0&&v==='kanban')||(i===1&&v==='progress')||(i===2&&v==='timeline'));
  }});
}}
</script>
</body>
</html>'''

with open(out_path, 'w', encoding='utf-8') as f:
    f.write(html)

print(f'OK {out_path} — {total_reqs} REQs, {len(active_us)} US, {len(all_items)} timeline items')
for u in active_us:
    print(f'  {u["id"]} {u["label"]}: {len(u["reqs"])} REQ')
