import json
import ssl
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

try:
    from storage.base import Post, Storage
except ModuleNotFoundError:
    from python_news_app.storage.base import Post, Storage


class API:
    def __init__(self, db: Storage):
        self.db = db

    def handler_class(self):
        api = self

        class Handler(BaseHTTPRequestHandler):
            def _send(self, status=200, body=b"", content_type="text/plain; charset=utf-8"):
                self.send_response(status)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                if body:
                    self.wfile.write(body)

            def _json(self, data, status=200):
                self._send(status, json.dumps(data, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

            def _read_post(self) -> Post:
                length = int(self.headers.get("Content-Length", 0))
                raw = self.rfile.read(length) if length else b"{}"
                data = json.loads(raw.decode("utf-8") or "{}")
                return Post.from_dict(data)

            def _handle(self, fn):
                if urlparse(self.path).path != "/posts":
                    return self._send(404, b"Not Found")
                try:
                    fn()
                except ValueError as e:
                    self._send(404, str(e).encode("utf-8"))
                except Exception as e:
                    self._send(500, str(e).encode("utf-8"))

            def do_GET(self):
                self._handle(lambda: self._json([p.to_dict() for p in api.db.posts()]))

            def do_POST(self):
                self._handle(lambda: (api.db.add_post(self._read_post()), self._send(200)))

            def do_PUT(self):
                self._handle(lambda: (api.db.update_post(self._read_post()), self._send(200)))

            def do_DELETE(self):
                self._handle(lambda: (api.db.delete_post(self._read_post()), self._send(200)))

            def log_message(self, fmt, *args):
                pass

        return Handler

    def serve(self, host="0.0.0.0", port=8080, certfile=None, keyfile=None):
        server = ThreadingHTTPServer((host, port), self.handler_class())

        scheme = "http"
        if certfile:
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            context.minimum_version = ssl.TLSVersion.TLSv1_2
            context.load_cert_chain(certfile=certfile, keyfile=keyfile)
            server.socket = context.wrap_socket(server.socket, server_side=True)
            scheme = "https"

        print(f"Server listening on {scheme}://localhost:{port}")
        server.serve_forever()
