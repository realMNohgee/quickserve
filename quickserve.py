#!/usr/bin/env python3
"""quickserve — Instant HTTP file server. Zero dependencies, pure Python stdlib.

Serve any directory over HTTP in one command. Directory listing, CORS headers,
and request logging — all configurable.
"""
from __future__ import annotations

import argparse
import http.server
import json
import os
import socket
import sys
from functools import partial
from pathlib import Path


def _get_network_ip() -> str:
    """Get the local network IP address."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.1)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


class QuickServeHandler(http.server.SimpleHTTPRequestHandler):
    """Custom handler with CORS, logging, and optional directory listing."""

    enable_index: bool = True
    enable_cors: bool = True
    enable_log: bool = False

    def __init__(self, *args, **kwargs):
        self.directory = str(QuickServeHandler.serve_dir)
        super().__init__(*args, directory=self.directory, **kwargs)

    def end_headers(self):
        if self.enable_cors:
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "*")
        super().end_headers()

    def do_OPTIONS(self):
        if self.enable_cors:
            self.send_response(204)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "*")
            self.end_headers()
        else:
            super().do_OPTIONS()

    def list_directory(self, path):
        if not self.enable_index:
            self.send_error(404, "No permission to list directory — directory listing disabled")
            return None
        return super().list_directory(path)

    def log_message(self, format, *args):
        if self.enable_log:
            super().log_message(format, *args)


# ── Subcommand handlers ─────────────────────────────────────────────────────

def cmd_serve(args: argparse.Namespace) -> int:
    """Serve a directory over HTTP."""
    serve_dir = Path(args.dir or ".").resolve()

    if not serve_dir.exists():
        print(f"Error: directory not found: {serve_dir}", file=sys.stderr)
        return 1
    if not serve_dir.is_dir():
        print(f"Error: not a directory: {serve_dir}", file=sys.stderr)
        return 1

    # Configure handler
    QuickServeHandler.serve_dir = serve_dir
    QuickServeHandler.enable_index = not args.no_index
    QuickServeHandler.enable_cors = not args.no_cors
    QuickServeHandler.enable_log = args.log

    host = args.bind
    port = args.port
    network_ip = _get_network_ip()

    if args.format == "json":
        print(json.dumps({
            "url": f"http://{host}:{port}",
            "port": port,
            "directory": str(serve_dir),
            "pid": os.getpid(),
        }, indent=2))
    else:
        print()
        print("  ⚡ quickserve — instant HTTP file server")
        print()
        print(f"  Serving:    {serve_dir}")
        print(f"  Local:      http://{host}:{port}")
        if network_ip != host and network_ip != "127.0.0.1":
            print(f"  Network:    http://{network_ip}:{port}")
        print(f"  Index:      {'ON' if not args.no_index else 'OFF'}")
        print(f"  CORS:       {'ON' if not args.no_cors else 'OFF'}")
        print(f"  Logging:    {'ON' if args.log else 'OFF'}")
        print()
        print("  Press Ctrl-C to stop.")
        print()

    server = http.server.HTTPServer((host, port), QuickServeHandler)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        if args.format != "json":
            print("\n  Server stopped.")
        server.server_close()
    return 0


def cmd_stop(args: argparse.Namespace) -> int:
    """Stop placeholder — server stops on Ctrl-C."""
    print("To stop quickserve, press Ctrl-C in the terminal where it's running.")
    return 0


# ── Parser ───────────────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="quickserve",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=["text", "json"], default="text",
                        help="Output format (default: text)")

    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("serve", parents=[common], help="Serve a directory over HTTP")
    s.add_argument("dir", nargs="?", default=".",
                   help="Directory to serve (default: current directory)")
    s.add_argument("--port", "-p", type=int, default=8080,
                   help="Port to listen on (default: 8080)")
    s.add_argument("--bind", "-b", default="0.0.0.0",
                   help="Address to bind to (default: 0.0.0.0)")
    s.add_argument("--no-index", action="store_true",
                   help="Disable directory listing (returns 404)")
    s.add_argument("--no-cors", action="store_true",
                   help="Disable CORS headers")
    s.add_argument("--log", action="store_true",
                   help="Log HTTP requests to stdout")
    s.set_defaults(func=cmd_serve)

    s = sub.add_parser("stop", parents=[common], help="Stop information (use Ctrl-C to stop)")
    s.set_defaults(func=cmd_stop)

    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
