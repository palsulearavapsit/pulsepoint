#!/usr/bin/env python3
"""Zero-dependency launcher for the PulsePoint pipeline and web dashboard."""

from __future__ import annotations

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import shutil
import subprocess
import sys
import threading
import webbrowser


REPO_ROOT = Path(__file__).resolve().parent
DEFAULT_PORT = 8080
MAX_PORT_ATTEMPTS = 20


class QuietStaticHandler(SimpleHTTPRequestHandler):
    """Static file handler that silences noisy per-request access logs."""

    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".mjs": "application/javascript; charset=utf-8",
        ".json": "application/json; charset=utf-8",
        ".md": "text/markdown; charset=utf-8",
        ".csv": "text/csv; charset=utf-8",
    }

    def log_message(self, format: str, *args: object) -> None:
        return


class PulsePointHTTPServer(ThreadingHTTPServer):
    """Threaded HTTP server configured for clean shutdown on Windows and POSIX."""

    daemon_threads = True
    allow_reuse_address = True


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the PulsePoint catalog pipeline and serve the dashboard UI."
    )
    parser.add_argument(
        "--skip-pipeline",
        action="store_true",
        help="Skip Node.js pipeline scripts and serve the dashboard immediately.",
    )
    parser.add_argument(
        "--skip-server",
        action="store_true",
        help="Run only the Node.js pipeline scripts and exit without starting the server.",
    )
    parser.add_argument(
        "--checks",
        action="store_true",
        help="Also run link-check (check-links.mjs) and entry-health (entry-health.mjs).",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=DEFAULT_PORT,
        help=f"Port for the local HTTP server (default: {DEFAULT_PORT}).",
    )
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="Do not automatically open the dashboard in the default browser.",
    )
    return parser.parse_args(argv)


def print_header(title: str) -> None:
    print(f"\n=== {title} ===", flush=True)


def run_step(
    label: str,
    cmd: list[str],
    env: dict[str, str],
    *,
    allow_failure: bool = False,
) -> bool:
    """Run a subprocess step with live stdout/stderr and clear step headers."""
    print_header(label)
    print(f"$ {' '.join(cmd)}", flush=True)
    result = subprocess.run(cmd, cwd=REPO_ROOT, env=env)
    if result.returncode == 0:
        return True
    if allow_failure:
        print(
            f"[WARN] Step '{label}' exited with code {result.returncode}; continuing.",
            file=sys.stderr,
            flush=True,
        )
        return True
    print(
        f"[ERROR] Step '{label}' failed with exit code {result.returncode}.",
        file=sys.stderr,
        flush=True,
    )
    return False


def run_pipeline(include_checks: bool) -> int:
    """Execute the PulsePoint Node.js automation pipeline in CI workflow order."""
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""
    if not token:
        print(
            "[WARN] Neither GH_TOKEN nor GITHUB_TOKEN is set; skipping GitHub API pipeline steps.",
            flush=True,
        )
        return 0

    node_exe = shutil.which("node")
    if not node_exe:
        print(
            "[ERROR] 'node' was not found on PATH. Install Node.js (v18+) or pass --skip-pipeline.",
            file=sys.stderr,
            flush=True,
        )
        return 1

    env = os.environ.copy()
    env["GH_TOKEN"] = token
    env["GITHUB_TOKEN"] = token

    steps: list[tuple[str, list[str], bool]] = [
        (
            "1/3 Resolve canonical repository names",
            [node_exe, ".github/scripts/resolve-names.mjs", "README.md", "plugins.json"],
            True,
        ),
        (
            "2/3 Rebuild catalog, CSV, plugins.json, and badges",
            [node_exe, ".github/scripts/build-catalog.mjs", "."],
            False,
        ),
        (
            "3/3 Refresh events (if EVENTS.md exists)",
            [node_exe, ".github/scripts/refresh-events.mjs", "."],
            False,
        ),
    ]

    if include_checks:
        steps.extend(
            [
                (
                    "Check 1/2 Sweep links (check-links.mjs)",
                    [node_exe, ".github/scripts/check-links.mjs", "README.md"],
                    False,
                ),
                (
                    "Check 2/2 Audit entry health (entry-health.mjs)",
                    [node_exe, ".github/scripts/entry-health.mjs", "README.md", "plugins.json"],
                    False,
                ),
            ]
        )

    for label, cmd, allow_failure in steps:
        if not run_step(label, cmd, env, allow_failure=allow_failure):
            return 1

    return 0


def bind_server(requested_port: int) -> tuple[PulsePointHTTPServer, int]:
    """Bind the static server on requested_port, falling back to nearby ports if busy."""
    if not (1 <= requested_port <= 65535):
        raise ValueError(f"Port must be between 1 and 65535 (got {requested_port}).")

    handler = partial(QuietStaticHandler, directory=str(REPO_ROOT))
    last_err: OSError | None = None

    for offset in range(MAX_PORT_ATTEMPTS):
        candidate = requested_port + offset
        if candidate > 65535:
            break
        try:
            server = PulsePointHTTPServer(("127.0.0.1", candidate), handler)
            if offset > 0:
                print(
                    f"[WARN] Port {requested_port} is busy; serving on port {candidate} instead.",
                    flush=True,
                )
            return server, candidate
        except OSError as exc:
            last_err = exc

    raise OSError(
        f"Could not bind any port starting at {requested_port} ({last_err})."
    )


def serve_dashboard(port: int, open_browser: bool) -> int:
    """Serve the repository root over HTTP until interrupted with Ctrl+C."""
    try:
        server, bound_port = bind_server(port)
    except (OSError, ValueError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr, flush=True)
        return 1

    url = f"http://localhost:{bound_port}/index.html"
    print_header("PulsePoint Dashboard Server")
    print(f"Serving {REPO_ROOT}", flush=True)
    print(f"Local URL: {url}", flush=True)
    print("Press Ctrl+C to stop.", flush=True)

    if open_browser:
        threading.Timer(0.25, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...", flush=True)
    finally:
        server.server_close()

    return 0


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    if not args.skip_pipeline:
        rc = run_pipeline(include_checks=args.checks)
        if rc != 0:
            return rc

    if args.skip_server:
        return 0

    return serve_dashboard(port=args.port, open_browser=not args.no_browser)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print("\nInterrupted.", flush=True)
        raise SystemExit(0)
