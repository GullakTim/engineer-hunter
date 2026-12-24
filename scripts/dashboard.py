#!/usr/bin/env python3
"""Generate a simple HTML dashboard from Engineer Hunter archives."""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PILOTS = ROOT / "pilots"
OUT = ROOT / "out" / "dashboard.html"

def load_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None

def load_jsonl(path):
    items = []
    if not path.exists():
        return items
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:
                items.append(json.loads(line))
            except Exception:
                pass
    return items

def run_validation(name):
    try:
        r = subprocess.run([sys.executable, "skills/engineer-hunter/scripts/validate_research.py", "pilots/" + name],
                           capture_output=True, text=True, cwd=str(ROOT))
        d = json.loads(r.stdout)
        return {
            "final_gate": d.get("final_gate"),
            "structural_status": d.get("structural_status"),
            "decision_status": d.get("decision_status"),
            "action_gate": d.get("action_gate"),
            "errors": d.get("errors", []),
            "warnings": d.get("warnings", []),
            "counts": d.get("counts", {}),
        }
    except Exception as e:
        return {"final_gate": "ERROR", "errors": [str(e)], "warnings": []}

def collect_archives():
    archives = []
    if not PILOTS.exists():
        return archives
    for d in sorted(PILOTS.iterdir()):
        if not d.is_dir():
            continue
        v = run_validation(d.name)
        archives.append({
            "name": d.name,
            "manifest": load_json(d / "manifest.json"),
            "brief": load_json(d / "brief.json"),
            "decision": load_json(d / "decision.json"),
            "coverage": load_json(d / "coverage.json"),
            "sources": load_jsonl(d / "sources.jsonl"),
            "claims": load_jsonl(d / "claims.jsonl"),
            "unknowns": load_jsonl(d / "unknowns.jsonl"),
            "evidence": load_jsonl(d / "evidence.jsonl"),
            "options": load_json(d / "options.json"),
            "validation": v,
        })
    return archives

def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")

def main():
    archives = collect_archives()
    archive_data = json.dumps(archives, ensure_ascii=False, default=str)

    cards = []
    for a in archives:
        d = a["decision"] or {}
        b = a["brief"] or {}
        status = d.get("status", "—")
        v = a.get("validation") or {}
        cards.append(
            '<div class="card" onclick="showArchive(\'' + esc(a["name"]) + '\')">'
            '<h3>' + esc(a["name"]) + '</h3>'
            '<div class="meta">'
            '<span class="badge">' + esc(status) + '</span><span class="badge" style="background:' + ((v.get('final_gate') if v else '')=='PASS' and '#5cb85c' or '#f0ad4e') + '">' + ((v.get('final_gate') if v else '') or '—') + '</span>'
            '<span>Источников: ' + str(len(a["sources"])) + '</span>'
            '<span>Утверждений: ' + str(len(a["claims"])) + '</span>'
            '<span>Неизвестных: ' + str(len(a["unknowns"])) + '</span>'
            '<span>Опций: ' + str(len((a["options"] or {}).get("options", []))) + '</span>'
            '</div>'
            '<p class="summary">' + esc((b.get("need_statement") or "")[:120]) + '</p>'
            '</div>'
        )

    html = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<title>Engineer Hunter Dashboard</title>
<style>
/* Тема: светлая по умолчанию, тёмная — атрибут data-theme на html */
:root { --bg: #f5f5f0; --text: #1a1a2e; --surface: #ffffff; --surface2: #e8e8e3; --line: #d0d0c8; --accent: #2d6a4f; --accent2: #1b4332; --muted: #666; --warn: #e94560; --ok: #2d6a4f; --bad: #c73650; }
html[data-theme="dark"] { --bg: #1a1a2e; --text: #eee; --surface: #16213e; --surface2: #0f3460; --line: #0f3460; --accent: #e94560; --accent2: #c73650; --muted: #aaa; --warn: #f0ad4e; --ok: #5cb85c; --bad: #e94560; }
body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 0; padding: 0; background: var(--bg); color: var(--text); transition: background 0.3s, color 0.3s; }
.shell { display: grid; grid-template-columns: 220px minmax(0, 1fr); min-height: 100vh; }
.side { background: var(--surface2); padding: 16px 14px; position: sticky; top: 0; max-height: 100vh; overflow: auto; border-right: 1px solid var(--line); }
.brand { font-size: 15px; font-weight: 650; margin-bottom: 14px; }
.brand .sub { color: var(--muted); display: block; font-size: 11px; font-weight: 400; margin-top: 3px; }
.nav { display: flex; flex-direction: column; gap: 4px; }
.navitem { display: flex; align-items: center; gap: 8px; width: 100%; text-align: left; background: transparent; color: var(--text); border: 1px solid transparent; border-radius: 8px; padding: 8px 10px; font: inherit; cursor: pointer; }
.navitem:hover { background: var(--surface); border-color: var(--line); }
.navitem.on { background: var(--accent); border-color: var(--accent); color: #fff; }
.main { min-width: 0; }
header { display: flex; justify-content: space-between; align-items: center; padding: 14px 20px; border-bottom: 1px solid var(--line); background: var(--surface); }
h1 { font-size: 17px; margin: 0; }
.stats { display: flex; gap: 6px; flex-wrap: wrap; padding: 10px 20px; }
.stat { background: var(--surface); border: 1px solid var(--line); border-radius: 7px; padding: 3px 9px; text-align: center; }
.stat b { display: block; font-size: 14px; font-weight: 650; }
.stat span { font-size: 10.5px; color: var(--muted); }
.content { padding: 16px 20px; }
.card { background: var(--surface); border: 1px solid var(--line); border-radius: 8px; padding: 15px; cursor: pointer; transition: transform 0.2s; margin-bottom: 10px; }
.card:hover { transform: translateY(-2px); border-color: var(--accent); }
.card h3 { margin: 0 0 10px; color: var(--accent); }
.meta { display: flex; flex-wrap: wrap; gap: 8px; font-size: 12px; color: var(--muted); }
.badge { font-size: 11px; padding: 2px 7px; border-radius: 20px; white-space: nowrap; border: 1px solid transparent; }
.badge.PASS { background: var(--ok); color: #fff; }
.badge.PARTIAL { background: var(--warn); color: #fff; }
.badge.BLOCKED { background: var(--bad); color: #fff; }
.summary { font-size: 13px; color: var(--muted); margin-top: 10px; }
.detail { background: var(--surface); border: 1px solid var(--line); border-radius: 8px; padding: 20px; margin: 20px 0; }
.detail h2 { color: var(--accent); border-bottom: 1px solid var(--line); padding-bottom: 10px; }
.section { margin: 15px 0; }
.section h3 { color: var(--text); font-size: 14px; margin-bottom: 5px; }
.section p { color: var(--muted); font-size: 12px; margin: 0 0 10px; }
table { width: 100%; border-collapse: collapse; margin: 10px 0; font-size: 13px; }
th, td { border: 1px solid var(--line); padding: 8px; text-align: left; }
th { background: var(--surface2); }
tr:nth-child(even) { background: var(--surface2); }
#search { width: 100%; padding: 10px; margin: 10px 0; background: var(--surface); border: 1px solid var(--line); color: var(--text); border-radius: 4px; }
.filters { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 10px; align-items: center; }
.filters select { background: var(--surface); color: var(--text); border: 1px solid var(--line); border-radius: 7px; padding: 6px 8px; font: inherit; }
.btn { background: var(--accent); color: #fff; border: none; padding: 8px 16px; border-radius: 4px; cursor: pointer; margin: 5px; }
.btn:hover { background: var(--accent2); }
.theme-btn { background: var(--surface2); color: var(--text); border: 1px solid var(--line); padding: 6px 12px; border-radius: 4px; cursor: pointer; }
h1 { color: #fff; background: #e94560; padding: 15px; border-radius: 8px; }
.container { max-width: 1200px; margin: 0 auto; }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 15px; margin: 20px 0; }
.card { background: #16213e; border: 1px solid #0f3460; border-radius: 8px; padding: 15px; cursor: pointer; transition: transform 0.2s; }
.card:hover { transform: translateY(-3px); border-color: #e94560; }
.card h3 { margin: 0 0 10px; color: #e94560; }
.meta { display: flex; flex-wrap: wrap; gap: 8px; font-size: 12px; color: #aaa; }
.badge { background: #e94560; color: #fff; padding: 2px 8px; border-radius: 4px; font-size: 11px; }
.summary { font-size: 13px; color: #ccc; margin-top: 10px; }
.detail { background: #16213e; border: 1px solid #0f3460; border-radius: 8px; padding: 20px; margin: 20px 0; display: none; }
.detail h2 { color: #e94560; border-bottom: 1px solid #0f3460; padding-bottom: 10px; }
.section { margin: 15px 0; }
.section h3 { color: #fff; background: #0f3460; padding: 5px 10px; border-radius: 4px; font-size: 14px; }
table { width: 100%; border-collapse: collapse; margin: 10px 0; font-size: 13px; }
th, td { border: 1px solid #0f3460; padding: 8px; text-align: left; }
th { background: #0f3460; }
tr:nth-child(even) { background: #1a1a2e; }
pre { background: #0f3460; padding: 10px; border-radius: 4px; overflow-x: auto; font-size: 12px; }
.btn { background: #e94560; color: #fff; border: none; padding: 8px 16px; border-radius: 4px; cursor: pointer; margin: 5px; }
.btn:hover { background: #c73650; }
#search { width: 100%; padding: 10px; margin: 10px 0; background: #16213e; border: 1px solid #0f3460; color: #eee; border-radius: 4px; }
</style>
</head>
<body>
<div class="shell">
<aside class="side">
  <div class="brand">Engineer Hunter<span class="sub">дашборд архивов</span></div>
  <nav class="nav">
    <button class="navitem on" onclick="showView('archives')">Архивы</button>
    <button class="navitem" onclick="showView('stats')">Статистика</button>
  </nav>
  <div style="margin-top:20px">
    <button class="theme-btn" onclick="toggleTheme()">Тема</button>
  </div>
</aside>
<div class="main">
<header><h1>Engineer Hunter — Дашборд</h1></header>
<div class="stats" id="stats"></div>
<div class="content">
<div style="display:flex;gap:10px;margin:10px 0;flex-wrap:wrap">
<input id="search" placeholder="Поиск по архивам..." oninput="filterCards(this.value)" style="flex:1;min-width:200px">
<select id="filterStatus" onchange="filterCards(document.getElementById('search').value)" style="padding:10px;background:#16213e;border:1px solid #0f3460;color:#eee;border-radius:4px">
<option value="">Все статусы</option>
<option value="PASS">PASS</option>
<option value="PARTIAL">PARTIAL</option>
<option value="BLOCKED">BLOCKED</option>
</select>
<select id="filterDecision" onchange="filterCards(document.getElementById('search').value)" style="padding:10px;background:#16213e;border:1px solid #0f3460;color:#eee;border-radius:4px">
<option value="">Все решения</option>
<option value="PENDING">PENDING</option>
<option value="PRELIMINARY">PRELIMINARY</option>
<option value="CONDITIONAL">CONDITIONAL</option>
<option value="FINAL">FINAL</option>
</select>
</div>
<div style="margin:10px 0">
<button class="btn" onclick="location.reload()">Обновить дашборд</button>
<button class="btn" onclick="window.print()">Печать</button>
</div>
<div class="grid" id="cards">""" + "".join(cards) + """</div>
<div class="detail" id="detail"></div>
</div>
</div>
<script>
function showView(v) {
  document.querySelectorAll('.navitem').forEach(n => n.classList.remove('on'));
  event.target.classList.add('on');
}
// Stats (deferred)
function updateStats() {
  const s = document.getElementById('stats');
  if (s && archives.length) {
    const totalSrc = archives.reduce((a,x) => a + x.sources.length, 0);
    const totalCl = archives.reduce((a,x) => a + x.claims.length, 0);
    const totalUn = archives.reduce((a,x) => a + x.unknowns.length, 0);
    const totalEv = archives.reduce((a,x) => a + x.evidence.length, 0);
    s.innerHTML = '<div class="stat"><b>' + archives.length + '</b><span>архивов</span></div>' +
      '<div class="stat"><b>' + totalSrc + '</b><span>источников</span></div>' +
      '<div class="stat"><b>' + totalCl + '</b><span>утверждений</span></div>' +
      '<div class="stat"><b>' + totalUn + '</b><span>неизвестных</span></div>' +
      '<div class="stat"><b>' + totalEv + '</b><span>доказательств</span></div>';
  }
}
const archives = """ + archive_data + """;
updateStats();
function showArchive(name) {
    const a = archives.find(x => x.name === name);
    if (!a) return;
    const d = document.getElementById('detail');
    d.style.display = 'block';
    let html = '<h2>' + name + '</h2>';
    const dec = a.decision || {};
    html += '<div class="section"><h3>Решение</h3><p><b>Статус:</b> ' + (dec.status||'—') + ' | <b>Режим:</b> ' + (dec.mode||'—') + ' | <b>Исход:</b> ' + (dec.outcome||'—') + '</p><p><b>Ворота:</b> ' + (dec.action_gate||'—') + ' | <b>Выбрано:</b> ' + (dec.chosen_option_id||'—') + '</p><p>' + (dec.summary||'') + '</p></div>';
    html += '<div class="section"><h3>Источники (' + a.sources.length + ')</h3><p style="color:#aaa;font-size:12px">Собранные материалы: статьи, страницы, документация. Источник — откуда взята информация.</p><table><tr><th>ID</th><th>Название</th><th>Тип</th><th>Статус</th></tr>';
    a.sources.forEach(s => { html += '<tr><td>' + s.source_id + '</td><td>' + s.title + '</td><td>' + s.source_type + '</td><td>' + s.retrieval_status + '</td></tr>'; });
    html += '</table></div>';
    html += '<div class="section"><h3>Утверждения (' + a.claims.length + ')</h3><p style="color:#aaa;font-size:12px">Проверенные факты и гипотезы. Статус: VERIFIED — подтверждено, UNVERIFIED — не проверено, CONFLICTING — противоречие.</p><table><tr><th>ID</th><th>Тип</th><th>Статус</th><th>Утверждение</th></tr>';
    a.claims.forEach(c => { html += '<tr><td>' + c.claim_id + '</td><td>' + c.type + '</td><td>' + c.status + '</td><td>' + c.statement + '</td></tr>'; });
    html += '</table></div>';
    html += '<div class="section"><h3>Неизвестные (' + a.unknowns.length + ')</h3><p style="color:#aaa;font-size:12px">Вопросы, на которые пока нет ответа. Приоритет: high/medium/low. Статус: open — открыто, resolved — решено.</p><table><tr><th>ID</th><th>Вопрос</th><th>Приоритет</th><th>Статус</th><th>Как проверить</th></tr>';
    a.unknowns.forEach(u => { html += '<tr><td>' + u.unknown_id + '</td><td>' + u.question + '</td><td>' + (u.priority||'—') + '</td><td>' + u.status + '</td><td>' + (u.next_action || u.resolution || '—') + '</td></tr>'; });
    html += '</table></div>';
    // Diagrams section
    html += '<div class="section"><h3>Схемы и визуализация</h3>';
    html += '<p style="color:#aaa;font-size:13px">Для добавления схемы создайте SVG/PNG в папке pilots/' + name + '/diagrams/ и укажите путь в manifest.json.</p>';
    html += '<div id="diagram-area" style="min-height:100px;background:#0f3460;border-radius:4px;padding:10px;margin:10px 0">';
    html += '<svg width="100%" height="200" viewBox="0 0 400 200" style="background:#1a1a2e;border-radius:4px">';
    html += '<text x="200" y="100" text-anchor="middle" fill="#aaa" font-size="14">Место для схемы (SVG)</text>';
    html += '</svg></div></div>';
    html += '<div class="section"><h3>Доказательства (' + a.evidence.length + ')</h3><p style="color:#aaa;font-size:12px">Цитаты и наблюдения из источников, подтверждающие утверждения. Цена — если указано.</p><table><tr><th>ID</th><th>Источник</th><th>Тип</th><th>Наблюдение</th><th>Цена</th></tr>';
    a.evidence.forEach(e => { html += '<tr><td>' + e.evidence_id + '</td><td>' + e.source_id + '</td><td>' + e.kind + '</td><td>' + e.excerpt_or_observation + '</td><td>' + (e.price ? e.price + ' ' + (e.currency||'') : '—') + '</td></tr>'; });
    html += '</table></div>';
    // placeholder to avoid duplicate
    html += '<!-- evidence done -->';
    // skip original evidence block
    // original evidence block removed above

    a.evidence.forEach(e => { html += '<tr><td>' + e.evidence_id + '</td><td>' + e.source_id + '</td><td>' + e.kind + '</td><td>' + e.excerpt_or_observation + '</td></tr>'; });
    html += '</table></div>';
    // Chain view: Coverage -> Claim -> Evidence -> Source
    const cov2 = a.coverage || {};
    const qs2 = cov2.questions || [];
    if (qs2.length) {
        html += '<div class="section"><h3>Цепочка Coverage → Claim → Evidence → Source</h3>';
        qs2.forEach(q => {
            html += '<div style="margin:10px 0;padding:10px;background:#0f3460;border-radius:4px"><b>' + q.question_id + '</b>: ' + q.question + ' <span style="color:#aaa">(' + q.status + ')</span>';
            const cids = q.claim_ids || [];
            if (cids.length) {
                html += '<ul style="margin:5px 0">';
                cids.forEach(cid => {
                    const cl = a.claims.find(x => x.claim_id === cid);
                    html += '<li><b>' + cid + '</b>: ' + (cl ? cl.status + ' — ' + cl.statement : 'не найдено');
                    if (cl && cl.evidence_ids) {
                        html += '<ul>';
                        cl.evidence_ids.forEach(eid => {
                            const ev = a.evidence.find(x => x.evidence_id === eid);
                            html += '<li>' + eid + (ev ? ' → ' + ev.source_id + ': ' + ev.excerpt_or_observation.slice(0,80) : '') + '</li>';
                        });
                        html += '</ul>';
                    }
                    html += '</li>';
                });
                html += '</ul>';
            }
            html += '</div>';
        });
        html += '</div>';
    }
    const opts = (a.options || {}).options || [];
    if (opts.length) {
        html += '<div class="section"><h3>Опции (' + opts.length + ')</h3><p style="color:#aaa;font-size:12px">Варианты решения: купить, сделать самому, гибрид. Статус: candidate — кандидат, selected — выбран, rejected — отклонён.</p><table><tr><th>ID</th><th>Класс</th><th>Статус</th><th>Название</th></tr>';
        opts.forEach(o => { html += '<tr><td>' + o.option_id + '</td><td>' + o.class + '</td><td>' + o.status + '</td><td>' + o.label + '</td></tr>'; });
        html += '</table></div>';
    }
    const cov = a.coverage || {};
    const qs = cov.questions || [];
    if (qs.length) {
        html += '<div class="section"><h3>Покрытие (' + qs.length + ' вопросов)</h3><table><tr><th>ID</th><th>Вопрос</th><th>Статус</th><th>Утверждения</th></tr>';
        qs.forEach(q => { html += '<tr><td>' + q.question_id + '</td><td>' + q.question + '</td><td>' + q.status + '</td><td>' + (q.claim_ids||[]).join(', ') + '</td></tr>'; });
        html += '</table></div>';
    }
    d.innerHTML = html;
    d.scrollIntoView({behavior:'smooth'});
}
function filterCards(q) {
    q = (q || '').toLowerCase();
    const statusFilter = document.getElementById('filterStatus').value;
    const decisionFilter = document.getElementById('filterDecision').value;
    document.querySelectorAll('.card').forEach(c => {
        const text = c.textContent.toLowerCase();
        const matchText = text.includes(q);
        const matchStatus = !statusFilter || text.includes(statusFilter.toLowerCase());
        const matchDecision = !decisionFilter || text.includes(decisionFilter.toLowerCase());
        c.style.display = (matchText && matchStatus && matchDecision) ? '' : 'none';
    });
}
</script>
<script>
function toggleTheme() {
  const html = document.documentElement;
  const current = html.getAttribute('data-theme');
  const next = current === 'dark' ? 'light' : 'dark';
  html.setAttribute('data-theme', next);
  localStorage.setItem('eh-theme', next);
}
// Restore theme
try { const t = localStorage.getItem('eh-theme'); if (t) document.documentElement.setAttribute('data-theme', t); } catch(e) {}
</script>
</body>
</html>"""

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(f"Dashboard written to {OUT}")
    print(f"Archives: {len(archives)}")

if __name__ == "__main__":
    main()