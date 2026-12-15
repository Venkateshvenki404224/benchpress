#!/usr/bin/env python3
"""Static server for the local renderer with two extras: GET /scene?path= reads a .excalidraw from
disk, POST /save?path= writes the exported PNG; binds 127.0.0.1 only."""
import json
import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = os.path.dirname(os.path.abspath(__file__))
PORT = int(os.environ.get("EXCALIDRAW_LOCAL_PORT", "7331"))
WORKSPACE = Path(os.environ["EXCALIDRAW_WORKSPACE"]).resolve()
IMAGE_LIMIT = 40 * 1024 * 1024


def export_path(value, suffix):
	path = Path(value).resolve()
	return path if path.is_relative_to(WORKSPACE) and path.suffix == suffix else None


class Handler(SimpleHTTPRequestHandler):
	def __init__(self, *args, **kwargs):
		super().__init__(*args, directory=ROOT, **kwargs)

	def log_message(self, *_):
		return

	def _query(self):
		return {k: v[0] for k, v in parse_qs(urlparse(self.path).query).items()}

	def do_GET(self):
		if urlparse(self.path).path == "/scene":
			path = export_path(self._query().get("path", ""), ".excalidraw")
			if path is None or not path.is_file() or path.stat().st_size > IMAGE_LIMIT:
				return self._reply(404, b"no such scene")
			body = path.read_bytes()
			json.loads(body)  # refuse to serve something that is not JSON
			return self._reply(200, body, "application/json")
		if urlparse(self.path).path == "/":
			self.path = "/index.html"
		return super().do_GET()

	def do_POST(self):
		if urlparse(self.path).path != "/save":
			return self._reply(404, b"unknown")
		if self.headers.get("Origin") != f"http://127.0.0.1:{PORT}":
			return self._reply(403, b"write requires the local renderer")
		path = export_path(self._query().get("path", ""), ".png")
		if path is None:
			return self._reply(400, b"output must be a PNG inside the workspace")
		try:
			length = int(self.headers.get("Content-Length", "0"))
		except ValueError:
			return self._reply(400, b"invalid content length")
		if not 8 <= length <= IMAGE_LIMIT:
			return self._reply(413, b"PNG exceeds the export limit")
		self.connection.settimeout(15)
		body = self.rfile.read(length)
		if len(body) != length or not body.startswith(b"\x89PNG\r\n\x1a\n"):
			return self._reply(400, b"invalid PNG")
		path.parent.mkdir(parents=True, exist_ok=True)
		path.write_bytes(body)
		return self._reply(200, b"ok")

	def _reply(self, status, body, content_type="text/plain"):
		self.send_response(status)
		self.send_header("Content-Type", content_type)
		self.send_header("Content-Length", str(len(body)))
		self.end_headers()
		self.wfile.write(body)


if __name__ == "__main__":
	server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
	print(f"local excalidraw on http://127.0.0.1:{PORT}", file=sys.stderr)
	server.serve_forever()
