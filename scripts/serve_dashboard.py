#!/usr/bin/env python3
"""Standalone dashboard server. Runs independently of MCP server.

Usage:
    python scripts/serve_dashboard.py --base-path . --port 8765
"""
import argparse
import http.server
import os
import socketserver
import sys
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description="Serve Engineer Hunter dashboard")
    parser.add_argument("--base-path", default=".", help="Project root path")
    parser.add_argument("--port", type=int, default=8765, help="Port to serve on")
    args = parser.parse_args()

    bp = Path(args.base_path).resolve()
    out_dir = bp / "out"
    dashboard = out_dir / "dashboard.html"

    if not dashboard.exists():
        # Generate dashboard first
        dashboard_script = bp / "scripts" / "dashboard.py"
        if dashboard_script.exists():
            import subprocess
            subprocess.run([sys.executable, str(dashboard_script)], cwd=str(bp), capture_output=True, text=True)
        if not dashboard.exists():
            print("ERROR: dashboard.html not found. Run: python scripts/dashboard.py")
            sys.exit(1)

    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(out_dir), **kwargs)
        def log_message(self, format, *args):
            pass

    port = args.port
    for attempt in range(10):
        try:
            httpd = socketserver.TCPServer(("127.0.0.1", port), Handler)
            break
        except OSError:
            port += 1
    else:
        print("ERROR: No available port found")
        sys.exit(1)

    print(f"Dashboard: http://127.0.0.1:{port}/dashboard.html")
    print("Press Ctrl+C to stop.")
    sys.stdout.flush()

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
        httpd.shutdown()

if __name__ == "__main__":
    main()
