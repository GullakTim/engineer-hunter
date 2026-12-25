#!/usr/bin/env python3
"""MCP server for Engineer Hunter framework.

Exposes tools for research archive management, validation, and dashboard generation.
Any MCP-compatible agent can connect and use these tools.

Usage:
    python scripts/mcp_server.py [--base-path /path/to/project]

Transport: stdio (standard for MCP)
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import subprocess
from datetime import datetime, timezone
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from mcp.server.mcpserver import MCPServer

BASE_PATH = Path(os.environ.get("EH_BASE_PATH", ".")).resolve()

mcp = MCPServer("engineer-hunter")


def _pilots_dir(base):
    return (base or BASE_PATH) / "pilots"


def _archive_dir(research_id, base=None):
    return _pilots_dir(base) / research_id


def _read_jsonl(path):
    if not path.exists():
        return []
    result = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            result.append(json.loads(line))
    return result


def _write_jsonl(path, records):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def _next_id(records, prefix, field):
    nums = []
    for r in records:
        val = r.get(field, "")
        if val.startswith(prefix + "-"):
            try:
                nums.append(int(val.split("-")[1]))
            except (ValueError, IndexError):
                pass
    next_num = max(nums, default=0) + 1
    return f"{prefix}-{next_num:03d}"


@mcp.tool()
def list_archives(base_path: str = "") -> str:
    """List all research archives in the project."""
    bp = Path(base_path).resolve() if base_path else BASE_PATH
    pilots = _pilots_dir(bp)
    if not pilots.exists():
        return json.dumps({"archives": [], "message": "No pilots directory found"})
    archives = []
    for d in sorted(pilots.iterdir()):
        if d.is_dir() and (d / "manifest.json").exists():
            try:
                m = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
                archives.append({
                    "research_id": m.get("research_id", d.name),
                    "status": m.get("research_status", "unknown"),
                    "schema_version": m.get("schema_version", "unknown"),
                })
            except Exception:
                archives.append({"research_id": d.name, "status": "error", "schema_version": "unknown"})
    return json.dumps({"archives": archives, "count": len(archives)}, ensure_ascii=False)


@mcp.tool()
def create_archive(base_path: str, research_id: str, target_name: str, need_statement: str = "") -> str:
    """Create a new research archive with the required file structure."""
    bp = Path(base_path).resolve() if base_path else BASE_PATH
    adir = _archive_dir(research_id, bp)
    if adir.exists():
        return json.dumps({"error": f"Archive {research_id} already exists"})
    adir.mkdir(parents=True, exist_ok=True)
    (adir / "raw").mkdir(exist_ok=True)
    (adir / "logs").mkdir(exist_ok=True)
    (adir / "analysis").mkdir(exist_ok=True)
    (adir / "reviews").mkdir(exist_ok=True)

    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    brief = {
        "schema_version": "2.2",
        "brief_version": 1,
        "research_id": research_id,
        "created_at": now,
        "updated_at": now,
        "need_statement": need_statement or ("Исследование: " + target_name),
        "target": {"name": target_name},
        "objective": "Исследовать " + target_name,
    }
    (adir / "brief.json").write_text(json.dumps(brief, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    for fn in ("sources.jsonl", "evidence.jsonl", "claims.jsonl", "unknowns.jsonl"):
        (adir / fn).write_text("", encoding="utf-8")

    coverage = {"schema_version": "2.2", "research_id": research_id, "sources": [], "claims": [], "unknowns": []}
    (adir / "coverage.json").write_text(json.dumps(coverage, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    decision = {
        "schema_version": "2.2",
        "decision_id": "DEC-" + research_id,
        "research_id": research_id,
        "status": "PENDING",
        "action_gate": "blocked",
        "mode": "action",
        "outcome": "undecided",
    }
    (adir / "decision.json").write_text(json.dumps(decision, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    report = "# " + research_id + " — " + target_name + "\n\n"
    report += "## 0. Резюме для владельца\n\nИсследование начато. Данные собираются.\n\n"
    report += "## 6. Неизвестное, противоречия и ограничения\n\n"
    report += "| Unknown ID | Вопрос | Статус | Приоритет |\n|---|---|---|---|\n\n"
    (adir / "report.md").write_text(report, encoding="utf-8")

    manifest = {
        "schema_version": "2.2",
        "validator_version": "2.5.0",
        "skill_version": "1.8.0",
        "research_id": research_id,
        "researcher_id": "mcp-agent",
        "target": {"name": target_name},
        "created_at": now,
        "updated_at": now,
        "research_status": "PARTIAL",
        "profile": "P2",
        "support_scope": "P2_READY_DEVICE_PILOT",
        "progress": {"stage": "S0", "completed_steps": ["S0"]},
        "artifacts": [],
    }
    (adir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    (adir / "README.md").write_text("# " + research_id + "\n\nИсследование: " + target_name + "\n", encoding="utf-8")
    (adir / "plan.md").write_text("# План: " + target_name + "\n\n1. Сбор\n2. Проверка\n3. Отчёт\n", encoding="utf-8")
    (adir / "tool-preflight.json").write_text(json.dumps({"tools": []}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return json.dumps({"success": True, "research_id": research_id, "path": str(adir)}, ensure_ascii=False)


@mcp.tool()
def add_source(base_path: str, research_id: str, title: str, locator: str, scope: str,
               source_type: str = "other", authority: str = "primary",
               access_method: str = "web_fetch", coverage: str = "partial") -> str:
    """Add a source to a research archive."""
    bp = Path(base_path).resolve() if base_path else BASE_PATH
    adir = _archive_dir(research_id, bp)
    if not adir.exists():
        return json.dumps({"error": f"Archive {research_id} not found"})

    sources = _read_jsonl(adir / "sources.jsonl")
    new_id = _next_id(sources, "S", "source_id")
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    source = {
        "source_id": new_id,
        "title": title,
        "locator": locator,
        "scope": scope,
        "access_method": access_method,
        "captured_at": now,
        "retrieval_status": "ok",
        "coverage": coverage,
        "source_type": source_type,
        "authority": authority,
        "independence_group": "default",
        "artifact_path": None,
        "artifact_sha256": None,
        "capture_policy": "captured via MCP",
        "query_or_request": title,
        "freshness_status": "current",
    }
    sources.append(source)
    _write_jsonl(adir / "sources.jsonl", sources)

    return json.dumps({"success": True, "source_id": new_id}, ensure_ascii=False)


@mcp.tool()
def add_evidence(base_path: str, research_id: str, source_id: str, quote: str,
                  field: str = "", verdict: str = "confirmed") -> str:
    """Add evidence (a quote from a source) to a research archive."""
    bp = Path(base_path).resolve() if base_path else BASE_PATH
    adir = _archive_dir(research_id, bp)
    if not adir.exists():
        return json.dumps({"error": f"Archive {research_id} not found"})

    evidence = _read_jsonl(adir / "evidence.jsonl")
    new_id = _next_id(evidence, "E", "evidence_id")
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    ev = {
        "evidence_id": new_id,
        "source_id": source_id,
        "quote": quote,
        "field": field,
        "verdict": verdict,
        "checked_at": now,
    }
    evidence.append(ev)
    _write_jsonl(adir / "evidence.jsonl", evidence)

    return json.dumps({"success": True, "evidence_id": new_id}, ensure_ascii=False)


@mcp.tool()
def add_claim(base_path: str, research_id: str, claim_text: str, claim_type: str = "FACT",
              evidence_ids: str = "", status: str = "confirmed") -> str:
    """Add a claim (statement) to a research archive."""
    bp = Path(base_path).resolve() if base_path else BASE_PATH
    adir = _archive_dir(research_id, bp)
    if not adir.exists():
        return json.dumps({"error": f"Archive {research_id} not found"})

    claims = _read_jsonl(adir / "claims.jsonl")
    new_id = _next_id(claims, "C", "claim_id")

    ev_ids = [e.strip() for e in evidence_ids.split(",") if e.strip()] if evidence_ids else []

    claim = {
        "claim_id": new_id,
        "claim_text": claim_text,
        "claim_type": claim_type,
        "status": status,
        "evidence_ids": ev_ids,
    }
    claims.append(claim)
    _write_jsonl(adir / "claims.jsonl", claims)

    return json.dumps({"success": True, "claim_id": new_id}, ensure_ascii=False)


@mcp.tool()
def add_unknown(base_path: str, research_id: str, question: str, priority: str = "medium",
                unknown_type: str = "unknown") -> str:
    """Add an unknown (question to investigate) to a research archive."""
    bp = Path(base_path).resolve() if base_path else BASE_PATH
    adir = _archive_dir(research_id, bp)
    if not adir.exists():
        return json.dumps({"error": f"Archive {research_id} not found"})

    unknowns = _read_jsonl(adir / "unknowns.jsonl")
    new_id = _next_id(unknowns, "U", "unknown_id")

    unknown = {
        "unknown_id": new_id,
        "type": unknown_type,
        "question": question,
        "priority": priority,
        "status": "open",
        "owner": "owner",
    }
    unknowns.append(unknown)
    _write_jsonl(adir / "unknowns.jsonl", unknowns)

    return json.dumps({"success": True, "unknown_id": new_id}, ensure_ascii=False)


@mcp.tool()
def validate_archive(base_path: str, research_id: str) -> str:
    """Validate a research archive structure and integrity."""
    bp = Path(base_path).resolve() if base_path else BASE_PATH
    adir = _archive_dir(research_id, bp)
    if not adir.exists():
        return json.dumps({"error": f"Archive {research_id} not found"})

    sys.path.insert(0, str(SCRIPT_DIR))
    from validate_research import validate
    result = validate(adir)
    return json.dumps(result, ensure_ascii=False, default=str)


@mcp.tool()
def generate_dashboard(base_path: str) -> str:
    """Generate the dashboard HTML from all archives."""
    bp = Path(base_path).resolve() if base_path else BASE_PATH
    dashboard_script = bp / "scripts" / "dashboard.py"
    if not dashboard_script.exists():
        return json.dumps({"error": "dashboard.py not found"})
    result = subprocess.run(
        [sys.executable, str(dashboard_script)],
        cwd=str(bp),
        capture_output=True,
        text=True,
    )
    if result.returncode == 0:
        return json.dumps({"success": True, "output": result.stdout.strip()}, ensure_ascii=False)
    else:
        return json.dumps({"error": result.stderr.strip()}, ensure_ascii=False)


@mcp.tool()
def get_owner_summary(base_path: str, research_id: str) -> str:
    """Get a human-readable owner summary for a research archive."""
    bp = Path(base_path).resolve() if base_path else BASE_PATH
    adir = _archive_dir(research_id, bp)
    if not adir.exists():
        return json.dumps({"error": f"Archive {research_id} not found"})

    report_path = adir / "report.md"
    report_text = report_path.read_text(encoding="utf-8") if report_path.exists() else ""

    sys.path.insert(0, str(SCRIPT_DIR))
    from validate_research import validate
    v = validate(adir)

    section0 = ""
    if "## 0." in report_text:
        start = report_text.index("## 0.")
        end = report_text.index("## 1.") if "## 1." in report_text else len(report_text)
        section0 = report_text[start:end].strip()

    return json.dumps({
        "research_id": research_id,
        "validation_gate": v.get("final_gate", "unknown"),
        "errors": len(v.get("errors", [])),
        "warnings": len(v.get("warnings", [])),
        "owner_summary": v.get("owner_summary", {}),
        "report_section_0": section0,
    }, ensure_ascii=False)


@mcp.tool()
def get_report(base_path: str, research_id: str) -> str:
    """Get the full report markdown for a research archive."""
    bp = Path(base_path).resolve() if base_path else BASE_PATH
    adir = _archive_dir(research_id, bp)
    if not adir.exists():
        return json.dumps({"error": f"Archive {research_id} not found"})
    report_path = adir / "report.md"
    if not report_path.exists():
        return json.dumps({"error": "report.md not found"})
    return json.dumps({"research_id": research_id, "report": report_path.read_text(encoding="utf-8")}, ensure_ascii=False)



@mcp.tool()
def serve_dashboard(base_path: str, port: int = 8765) -> str:
    """Start a local HTTP server to serve the dashboard. Returns the URL.

    The dashboard is served at http://127.0.0.1:{port}/dashboard.html
    """
    bp = Path(base_path).resolve() if base_path else BASE_PATH
    dashboard_path = bp / "out" / "dashboard.html"
    if not dashboard_path.exists():
        # Generate first
        dashboard_script = bp / "scripts" / "dashboard.py"
        if dashboard_script.exists():
            subprocess.run([sys.executable, str(dashboard_script)], cwd=str(bp), capture_output=True, text=True)
    if not dashboard_path.exists():
        return json.dumps({"error": "Dashboard not found. Run generate_dashboard first."}, ensure_ascii=False)

    import http.server
    import socketserver
    import threading

    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(bp / "out"), **kwargs)
        def log_message(self, format, *args):
            pass  # Suppress logs

    try:
        httpd = socketserver.TCPServer(("127.0.0.1", port), Handler)
    except OSError:
        # Port in use, try next
        for p in range(port + 1, port + 10):
            try:
                httpd = socketserver.TCPServer(("127.0.0.1", p), Handler)
                port = p
                break
            except OSError:
                continue
        else:
            return json.dumps({"error": "No available port found"}, ensure_ascii=False)

    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()

    return json.dumps({
        "success": True,
        "url": f"http://127.0.0.1:{port}/dashboard.html",
        "message": "Dashboard is being served locally. Open the URL in your browser.",
    }, ensure_ascii=False)


@mcp.tool()
def serve_dashboard(base_path: str, port: int = 8765) -> str:
    """Start a standalone local HTTP server to serve the dashboard. Returns the URL.

    The server runs as a separate process and stays alive even after this call returns.
    Dashboard URL: http://127.0.0.1:{port}/dashboard.html
    """
    bp = Path(base_path).resolve() if base_path else BASE_PATH
    dashboard_script = bp / "scripts" / "serve_dashboard.py"
    if not dashboard_script.exists():
        return json.dumps({"error": "serve_dashboard.py not found"}, ensure_ascii=False)

    # Start as separate detached process so it stays alive after MCP exits
    kwargs = {}
    if sys.platform == "win32":
        kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS
    else:
        kwargs["start_new_session"] = True
    proc = subprocess.Popen(
        [sys.executable, str(dashboard_script), "--base-path", str(bp), "--port", str(port)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        **kwargs,
    )
    # Wait for it to start
    import time
    time.sleep(1)
    # Check if process is still running
    if proc.poll() is not None:
        stderr = proc.stderr.read() if proc.stderr else ""
        return json.dumps({"error": f"Server failed to start: {stderr}"}, ensure_ascii=False)

    # Try to read the URL from stdout
    url = f"http://127.0.0.1:{port}/dashboard.html"
    try:
        # Read first line which contains the URL
        line = proc.stdout.readline()
        if "http://" in line:
            url = line.strip().split("Dashboard: ")[-1] if "Dashboard: " in line else url
    except Exception:
        pass

    return json.dumps({
        "success": True,
        "url": url,
        "message": "Dashboard server started. Open the URL in your browser. The server runs independently.",
        "pid": proc.pid,
    }, ensure_ascii=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Engineer Hunter MCP Server")
    parser.add_argument("--base-path", default=".", help="Project root path")
    args = parser.parse_args()
    BASE_PATH = Path(args.base_path).resolve()
    mcp.run(transport="stdio")