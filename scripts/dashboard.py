#!/usr/bin/env python3
"""Generate a simple HTML dashboard from Engineer Hunter archives."""
import json
import subprocess
import sys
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
        r = subprocess.run(
            [sys.executable, "skills/engineer-hunter/scripts/validate_research.py", "pilots/" + name],
            capture_output=True, text=True, cwd=str(ROOT))
        d = json.loads(r.stdout)
        return {
            "final_gate": d.get("final_gate"),
            "structural_status": d.get("structural_status"),
            "decision_status": d.get("decision_status"),
            "action_gate": d.get("action_gate"),
            "errors": d.get("errors", []),
            "warnings": d.get("warnings", []),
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

TEMPLATE = r'''<!DOCTYPE html>
<html lang="ru" data-theme="light">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Engineer Hunter Dashboard</title>
<style>
:root { --bg: #f5f5f0; --text: #1a1a2e; --surface: #ffffff; --surface2: #e8e8e3; --line: #d0d0c8; --accent: #2d6a4f; --muted: #666; }
html[data-theme="dark"] { --bg: #1a1a2e; --text: #eee; --surface: #16213e; --surface2: #0f3460; --line: #0f3460; --accent: #e94560; --muted: #aaa; }
* { box-sizing: border-box; }
body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 0; padding: 0; background: var(--bg); color: var(--text); transition: background 0.3s, color 0.3s; }
.shell { display: grid; grid-template-columns: 220px minmax(0, 1fr); min-height: 100vh; }
.side { background: var(--surface2); padding: 16px 14px; position: sticky; top: 0; max-height: 100vh; overflow: auto; border-right: 1px solid var(--line); }
.brand { font-size: 15px; font-weight: 650; margin-bottom: 14px; }
.brand .sub { color: var(--muted); display: block; font-size: 11px; margin-top: 3px; }
.nav { display: flex; flex-direction: column; gap: 4px; }
.navitem { display: flex; align-items: center; gap: 8px; width: 100%; text-align: left; background: transparent; color: var(--text); border: 1px solid transparent; border-radius: 8px; padding: 8px 10px; font: inherit; cursor: pointer; }
.navitem:hover { background: var(--surface); border-color: var(--line); }
.navitem.on { background: var(--accent); border-color: var(--accent); color: #fff; }
.theme-btn { margin-top: 20px; background: var(--surface2); color: var(--text); border: 1px solid var(--line); padding: 6px 12px; border-radius: 4px; cursor: pointer; }
.main { min-width: 0; }
header { display: flex; justify-content: space-between; align-items: center; padding: 14px 20px; border-bottom: 1px solid var(--line); background: var(--surface); }
h1 { font-size: 17px; margin: 0; }
.stats { display: flex; gap: 6px; flex-wrap: wrap; padding: 10px 20px; }
.stat { background: var(--surface); border: 1px solid var(--line); border-radius: 7px; padding: 3px 9px; text-align: center; }
.stat b { display: block; font-size: 14px; font-weight: 650; }
.stat span { font-size: 10.5px; color: var(--muted); }
.content { padding: 16px 20px; }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 15px; margin: 20px 0; }
.card { background: var(--surface); border: 1px solid var(--line); border-radius: 8px; padding: 15px; cursor: pointer; transition: transform 0.2s; }
.card:hover { transform: translateY(-2px); border-color: var(--accent); }
.card h3 { margin: 0 0 10px; color: var(--accent); }
.meta { display: flex; flex-wrap: wrap; gap: 8px; font-size: 12px; color: var(--muted); }
.badge { font-size: 11px; padding: 2px 7px; border-radius: 20px; white-space: nowrap; border: 1px solid transparent; }
.badge.PASS { background: #2d6a4f; color: #fff; }
.badge.PARTIAL { background: #e94560; color: #fff; }
.badge.BLOCKED { background: #c73650; color: #fff; }
.badge.PENDING { background: #e94560; color: #fff; }
.badge.FINAL { background: #2d6a4f; color: #fff; }
.summary { font-size: 13px; color: var(--muted); margin-top: 10px; }
.detail { background: var(--surface); border: 1px solid var(--line); border-radius: 8px; padding: 20px; margin: 20px 0; }
.detail h2 { color: var(--accent); border-bottom: 1px solid var(--line); padding-bottom: 10px; }
.section { margin: 15px 0; }
.section h3 { font-size: 14px; margin-bottom: 5px; }
.section .desc { color: var(--muted); font-size: 12px; margin: 0 0 10px; font-style: italic; }
table { width: 100%; border-collapse: collapse; margin: 10px 0; font-size: 13px; }
th, td { border: 1px solid var(--line); padding: 8px; text-align: left; }
th { background: var(--surface2); }
tr:nth-child(even) { background: var(--surface2); }
.filters select, input { background: var(--surface); color: var(--text); border: 1px solid var(--line); border-radius: 7px; padding: 6px 8px; font: inherit; }
#search { width: 100%; padding: 10px; margin: 10px 0; background: var(--surface); border: 1px solid var(--line); color: var(--text); border-radius: 4px; }
.btn { background: var(--accent); color: #fff; border: none; padding: 8px 16px; border-radius: 4px; cursor: pointer; margin: 5px; }
.btn:hover { background: var(--surface2); }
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
  <button class="theme-btn" onclick="toggleTheme()">Тема: светлая</button>
</aside>
<div class="main">
<header><h1>Engineer Hunter — Дашборд архивов</h1></header>
<div class="stats" id="stats"></div>
<div class="content">
<div style="display:flex;gap:10px;margin:10px 0;flex-wrap:wrap">
<input id="search" placeholder="Поиск по архивам..." oninput="filterCards(this.value)" style="flex:1;min-width:200px">
<select id="filterStatus" onchange="filterCards(document.getElementById('search').value)" style="padding:10px;background:var(--surface);border:1px solid var(--line);color:var(--text);border-radius:4px">
<option value="">Все статусы</option>
<option value="PASS">PASS</option>
<option value="PARTIAL">PARTIAL</option>
<option value="BLOCKED">BLOCKED</option>
</select>
<select id="filterDecision" onchange="filterCards(document.getElementById('search').value)" style="padding:10px;background:var(--surface);border:1px solid var(--line);color:var(--text);border-radius:4px">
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
<div class="grid" id="cards">PLACEHOLDER_CARDS</div>
<div class="detail" id="detail"></div>
</div>
</div>
<script>
const archives = PLACEHOLDER_DATA;
function updateStats() {
  const s = document.getElementById('stats');
  if (s && typeof archives !== 'undefined' && archives.length) {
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
updateStats();
function toggleTheme() {
  const html = document.documentElement;
  const current = html.getAttribute('data-theme');
  const next = current === 'dark' ? 'light' : 'dark';
  html.setAttribute('data-theme', next);
  document.querySelector('.theme-btn').textContent = 'Тема: ' + (next === 'dark' ? 'тёмная' : 'светлая');
}
function esc(s) { return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
function showArchive(name) {
    const a = archives.find(x => x.name === name);
    if (!a) return;
    const d = document.getElementById('detail');
    d.style.display = 'block';
    const b = a.brief || {};
    const dec = a.decision || {};
    const v = a.validation || {};
    const ref = b.original_reference || {};
    let html = '<h2>' + esc(name) + '</h2>';

    // === РЕЗЮМЕ ДЛЯ ВЛАДЕЛЬЦА (первым!) ===
    html += '<div class="section"><h3>Резюме для владельца</h3><p class="desc">Краткий ответ на ваш вопрос на понятном языке. Что нашли, что неизвестно, что делать.</p>';
    if (b.need_statement) html += '<p><b>Ваша задача:</b> ' + esc(b.need_statement) + '</p>';
    if (ref.title) html += '<p><b>Откуда взялась задача:</b> ' + esc(ref.title) + (ref.author ? ' (автор: ' + esc(ref.author) + ')' : '') + '</p>';
    html += '<p><b>Статус исследования:</b> ' + esc(v.final_gate || '—') + '</p>';
    const verified = a.claims.filter(c => c.status === 'VERIFIED').length;
    const total = a.claims.length;
    html += '<p><b>Что найдено:</b> ' + verified + ' из ' + total + ' фактов подтверждены. Изучено ' + a.sources.length + ' источников. ' + a.unknowns.length + ' вопросов без ответа.</p>';

    // Ключевые находки (первые 3-5 VERIFIED claims)
    const keyFindings = a.claims.filter(c => c.status === 'VERIFIED').slice(0, 5);
    if (keyFindings.length > 0) {
        html += '<p><b>Ключевые находки:</b></p><ul>';
        keyFindings.forEach(c => { html += '<li>' + esc(c.statement) + '</li>'; });
        html += '</ul>';
    }

    // Главные неизвестные (первые 3 critical/high)
    const mainUnknowns = a.unknowns.filter(u => u.priority === 'critical' || u.priority === 'high').slice(0, 3);
    if (mainUnknowns.length > 0) {
        html += '<p><b>Главные неизвестные:</b></p><ul>';
        mainUnknowns.forEach(u => { html += '<li>' + esc(u.question || u.statement || '') + '</li>'; });
        html += '</ul>';
    }

    // Можно ли собрать? (для железа)
    if (name === 'EH-AUDIO-002' || name === 'EH-LIVE-003' || name === 'EH-AUDIO-001') {
        html += '<p><b>Можно ли собрать:</b> Да, но с оговорками. Нужно получить файл скетча от создателя (ссылка в разделе "Прошивка"). Некоторые дисплеи не совпадают с видео (ILI9488 вместо ST7796, 2.0" вместо 1.9").</p>';
    }

    // === ЧТО ДЕЛАТЬ ДАЛЬШЕ (actionable steps) ===
    const openUnknowns = a.unknowns.filter(u => u.status === 'open' || u.status === 'unresolved');
    if (openUnknowns.length > 0) {
        html += '<div class="section"><h3>Что нужно сделать дальше</h3><p class="desc">Конкретные шаги для завершения исследования.</p>';
        // Group by priority
        const critical = openUnknowns.filter(u => u.priority === 'critical');
        const high = openUnknowns.filter(u => u.priority === 'high');
        const medium = openUnknowns.filter(u => u.priority === 'medium' || u.priority === 'low');
        if (critical.length > 0) {
            html += '<p><b style="color:#e94560">Критически важно:</b></p>';
            critical.forEach(u => { html += '<p>1. ' + esc(u.question || u.statement || '') + '</p>'; });
        }
        if (high.length > 0) {
            html += '<p><b style="color:#f0a500">Важно:</b></p>';
            high.slice(0, 3).forEach(u => { html += '<p>2. ' + esc(u.question || u.statement || '') + '</p>'; });
        }
        if (medium.length > 0) {
            html += '<p><b>Также:</b></p>';
            medium.slice(0, 2).forEach(u => { html += '<p>3. ' + esc(u.question || u.statement || '') + '</p>'; });
        }
        html += '<p><i>Всего открытых вопросов: ' + openUnknowns.length + '</i></p>';
        html += '</div>';
    }

    // === BOM (для железа) ===
    if (name === 'EH-AUDIO-002' || name === 'EH-LIVE-003') {
        html += '<div class="section"><h3>Список деталей (BOM)</h3><p class="desc">Что нужно купить для сборки.</p>';
        html += '<table><tr><th>Компонент</th><th>Характеристики</th><th>Цена (грн)</th><th>Где купить</th></tr>';
        html += '<tr><td>ESP32-S3 Dev Module</td><td>2 ядра, 240 МГц, 16 МБ flash</td><td>384-875</td><td>ims.dp.ua, vseplus.com</td></tr>';
        html += '<tr><td>Дисплей 3.5" ST7796</td><td>480x320, SPI</td><td>430-517</td><td>bigl.ua</td></tr>';
        html += '<tr><td>Дисплей 1.9" ST7789</td><td>320x170, SPI</td><td>365</td><td>rozetka.com.ua</td></tr>';
        html += '<tr><td>OLED SSD1306</td><td>128x64, I2C</td><td>103-270</td><td>rozetka.com.ua</td></tr>';
        html += '<tr><td>ЦАП PCM5102</td><td>I2S, 32 бит</td><td>129-757</td><td>arduino.ua</td></tr>';
        html += '<tr><td>microSD карта</td><td>32 ГБ, Class 10</td><td>377</td><td>rozetka.com.ua</td></tr>';
        html += '<tr><td>Кнопки (5 шт)</td><td>PLAY, PREV, NEXT, VOL-, VOL+</td><td>~50-100</td><td>любой магазин</td></tr>';
        html += '<tr><td><b>Итого (минимум)</b></td><td></td><td><b>~1638-3243 грн</b></td><td>без корпуса и доставки</td></tr>';
        html += '</table></div>';
        // Pin mapping
        html += '<div class="section"><h3>Схема подключения</h3><p class="desc">Как соединить компоненты с ESP32-S3.</p>';
        html += '<table><tr><th>Компонент</th><th>Пин ESP32-S3</th></tr>';
        html += '<tr><td>Большой дисплей (ST7796)</td><td>MOSI→11, SCLK→12, CS→10, DC→8, RST→9, BL→7</td></tr>';
        html += '<tr><td>Малый дисплей (ST7789)</td><td>CS→47, DC→2, RST→1, SCK→40, MOSI→42, MISO→41</td></tr>';
        html += '<tr><td>SD-карта</td><td>CS→14, SCK→40, MISO→41, MOSI→42</td></tr>';
        html += '<tr><td>OLED (SSD1306)</td><td>SDA→16, SCL→17 (I2C)</td></tr>';
        html += '<tr><td>ЦАП (PCM5102)</td><td>BCLK→4, LRCK→5, DOUT→6, MCLK→15 (I2S)</td></tr>';
        html += '<tr><td>Кнопки</td><td>PLAY→21, PREV→38, NEXT→13, VOL-→34, VOL+→39</td></tr>';
        html += '</table></div>';

        // Assembly instructions (from brief.assembly_steps)
        if (b.assembly_steps && b.assembly_steps.length > 0) {
            html += '<div class="section"><h3>Инструкция по сборке</h3><p class="desc">Пошаговая инструкция. Выполняйте по порядку.</p>';
            b.assembly_steps.forEach(s => {
                html += '<p><b>Шаг ' + s.step + ': ' + esc(s.title) + '</b><br>' + esc(s.description) + '</p>';
            });
            html += '</div>';
        }

        // Video timestamps (from brief.video_references)
        if (b.video_references && b.video_references.length > 0) {
            html += '<div class="section"><h3>Видео сборки (таймкоды)</h3><p class="desc">Конкретные моменты в видео Studio0305 "Плеер Зырь!".</p>';
            html += '<table><tr><th>Время</th><th>Что показывают</th></tr>';
            b.video_references.forEach(v => {
                html += '<tr><td><b>' + esc(v.time) + '</b></td><td>' + esc(v.description) + '</td></tr>';
            });
            html += '</table></div>';
        }
    }


    // BOM для радиоприёмника (EH-AUDIO-001)
    if (name === 'EH-AUDIO-001') {
        html += '<div class="section"><h3>Список деталей (BOM) — радиоприёмник</h3><p class="desc">Что нужно для сборки радиоприёмника на базе T-Embed SI4732.</p>';
        html += '<table><tr><th>Компонент</th><th>Характеристики</th><th>Цена (грн)</th><th>Где купить</th></tr>';
        html += '<tr><td>LILYGO T-Embed SI4732</td><td>ESP32-S3, SI4732 радио-чип, TFT дисплей</td><td>2857-3368</td><td>RCSComponents, Prom.ua</td></tr>';
        html += '<tr><td>PCM5102A ЦАП</td><td>I2S, линейный выход</td><td>299.99</td><td>Украинские магазины</td></tr>';
        html += '<tr><td>microSD карта</td><td>32 ГБ, Class 10</td><td>377</td><td>rozetka.com.ua</td></tr>';
        html += '<tr><td>Наушники</td><td>3.5 мм, стерео</td><td>—</td><td>любой магазин</td></tr>';
        html += '<tr><td><b>Итого (минимум)</b></td><td></td><td><b>~3534-4045 грн</b></td><td>без доставки и питания</td></tr>';
        html += '</table></div>';
        html += '<div class="section"><h3>Альтернативы</h3><p class="desc">Готовые устройства, которые можно купить вместо DIY.</p>';
        html += '<table><tr><th>Устройство</th><th>Цена (грн)</th><th>Особенности</th></tr>';
        html += '<tr><td>ATS Mini V4</td><td>2099</td><td>Готовый приёмник, SI4732</td></tr>';
        html += '<tr><td>Tecsun PL-330</td><td>3917-4494</td><td>Качественный приёмник, SSB</td></tr>';
        html += '<tr><td>XHDATA D-808</td><td>5200-7499</td><td>Многофункциональный</td></tr>';
        html += '<tr><td>FiiO SnowSky Echo Mini</td><td>2500-3229</td><td>MP3-плеер, dual DAC</td></tr>';
        html += '<tr><td>HiBy R1</td><td>4928+</td><td>Android-плеер, microSD до 2 ТБ</td></tr>';
        html += '</table></div>';
    }

    // === ТЕХНИЧЕСКИЕ ДЕТАЛИ (скрыты по умолчанию) ===
    html += '<details><summary style="cursor:pointer;padding:8px;margin:8px 0;font-weight:bold;color:var(--muted)">Показать технические детали</summary>';
    html += '<div class="section"><h3>Источники (' + a.sources.length + ')</h3>';
    html += '<table><tr><th>Название</th><th>Тип</th><th>Статус</th></tr>';
    a.sources.forEach(s => { html += '<tr><td>' + esc(s.title) + '</td><td>' + esc(s.source_type) + '</td><td>' + esc(s.retrieval_status) + '</td></tr>'; });
    html += '</table></div>';
    html += '<div class="section"><h3>Утверждения (' + a.claims.length + ')</h3>';
    html += '<table><tr><th>Тип</th><th>Статус</th><th>Утверждение</th></tr>';
    a.claims.forEach(c => {
        const typeRu = c.type === 'FACT' ? 'Факт' : (c.type === 'INFERENCE' ? 'Вывод' : (c.type === 'ASSUMPTION' ? 'Предположение' : c.type));
        const statusRu = c.status === 'VERIFIED' ? 'Подтверждено' : (c.status === 'CONFLICTING' ? 'Противоречие' : 'Не проверено');
        html += '<tr><td>' + typeRu + '</td><td>' + statusRu + '</td><td>' + esc(c.statement) + '</td></tr>';
    });
    html += '</table></div>';
    html += '<div class="section"><h3>Неизвестные (' + a.unknowns.length + ')</h3>';
    html += '<table><tr><th>Вопрос</th><th>Приоритет</th><th>Как проверить</th></tr>';
    a.unknowns.forEach(u => {
        const prioRu = u.priority === 'critical' ? 'Критический' : (u.priority === 'high' ? 'Высокий' : (u.priority === 'medium' ? 'Средний' : (u.priority === 'low' ? 'Низкий' : u.priority || '')));
        html += '<tr><td>' + esc(u.question || u.statement || '') + '</td><td>' + prioRu + '</td><td>' + esc(u.next_step || '') + '</td></tr>';
    });
    html += '</table></div>';
    html += '</details>';

    html += '<div class="section"><h3>Проверка</h3><p><b>Итог:</b> ' + esc(v.final_gate || '—') + ' | <b>Структура:</b> ' + esc(v.structural_status || '—') + ' | <b>Решение:</b> ' + esc(v.decision_status || '—') + '</p></div>';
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
function showView(v) {
  document.querySelectorAll('.navitem').forEach(n => n.classList.remove('on'));
  if (event && event.target) event.target.classList.add('on');
}
</script>
</body>
</html>'''

def main():
    archives = collect_archives()
    archive_data = json.dumps(archives, ensure_ascii=False, default=str)
    cards_html = "".join(cards) if False else None
    # Build cards
    cards_list = []
    for a in archives:
        d = a["decision"] or {}
        b = a["brief"] or {}
        v = a.get("validation") or {}
        status = d.get("status", "—")
        gate = v.get("final_gate", "—")
        gate_class = "PASS" if gate == "PASS" else ("PARTIAL" if gate == "PARTIAL" else "BLOCKED")
        title = b.get("need_statement") or a["name"]
        cards_list.append(
            '<div class="card" onclick="showArchive(\'' + esc(a["name"]) + '\')">'
            '<h3>' + esc(title[:80]) + '</h3>'
            '<div class="meta">'
            '<span class="badge ' + esc(status) + '">' + esc(status) + '</span>'
            '<span class="badge ' + esc(gate_class) + '">' + esc(gate) + '</span>'
            '<span>Источников: ' + str(len(a["sources"])) + '</span>'
            '<span>Утверждений: ' + str(len(a["claims"])) + '</span>'
            '<span>Неизвестных: ' + str(len(a["unknowns"])) + '</span>'
            '</div>'
            '<p class="summary">' + esc((b.get("need_statement") or "")[:100]) + '</p>'
            '</div>'
        )
    html = TEMPLATE.replace("PLACEHOLDER_CARDS", "".join(cards_list))
    html = html.replace("PLACEHOLDER_DATA", archive_data)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(f"Dashboard written to {OUT}")
    print(f"Archives: {len(archives)}")

if __name__ == "__main__":
    main()