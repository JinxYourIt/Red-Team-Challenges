"""HTTP controller: routes requests to application services and views."""
from http.cookies import CookieError, SimpleCookie
from http.server import SimpleHTTPRequestHandler
from urllib.parse import parse_qs, urlparse, urlsplit
import json
import mimetypes


def build_asset_routes(views_dir):
    routes = {
        "/": views_dir / "hub" / "index.html",
        "/hub.css": views_dir / "hub" / "hub.css",
    }
    challenge_views = {
        "sql-sleuth": "sql-sleuth",
        "overflow-console": "overflow-console",
        "cookie-jar": "cookie-jar",
    }
    for route_name, folder in challenge_views.items():
        base = "/challenges/" + route_name
        page = views_dir / "challenges" / folder / "index.html"
        routes[base] = page
        routes[base + "/"] = page
        routes[base + "/app.js"] = views_dir / "challenges" / folder / "app.js"
        routes[base + "/styles.css"] = views_dir / "challenges" / folder / "styles.css"
    return routes


def make_handler(service, views_dir, allowed_hosts=("localhost", "127.0.0.1", "::1")):
    assets = build_asset_routes(views_dir)

    class ChallengeHandler(SimpleHTTPRequestHandler):
        server_version = "RedTeamTraining"
        sys_version = ""

        def version_string(self):
            return self.server_version

        def do_GET(self):
            if not self.host_is_allowed():
                self.send_error(421, "Misdirected Request")
                return
            parsed = urlparse(self.path)
            if parsed.path == "/api/health":
                self.send_json(200, {"service": "red-team-training-hub", "api_version": 2})
            elif parsed.path == "/api/sql/search":
                self.search_members(parsed.query)
            elif parsed.path == "/api/cookie/staff-menu":
                self.open_staff_menu()
            elif parsed.path in assets:
                extra = []
                if parsed.path in ("/challenges/cookie-jar", "/challenges/cookie-jar/"):
                    if self.get_cookie("access") is None:
                        extra.append(("Set-Cookie", "access=member; Path=/; HttpOnly; SameSite=Lax; Max-Age=3600"))
                    if self.get_cookie("stem") is None:
                        extra.append(("Set-Cookie", "stem=STEM-WEB-5271; Path=/; HttpOnly; SameSite=Strict; Max-Age=3600"))
                self.send_file(assets[parsed.path], extra)
            else:
                self.send_error(404)

        def do_HEAD(self):
            if not self.host_is_allowed():
                self.send_error(421, "Misdirected Request")
                return
            self.send_error(404)

        def do_POST(self):
            if not self.host_is_allowed():
                self.send_error(421, "Misdirected Request")
                return
            path = urlparse(self.path).path
            if path == "/api/overflow/try":
                self.try_overflow()
            else:
                self.send_json(404, {"error": "Not found."})

        def search_members(self, query_string):
            if len(query_string) > 4096:
                self.send_json(413, {"error": "Search query is too large."})
                return
            try:
                name = parse_qs(query_string, max_num_fields=10).get("name", [""])[0]
            except ValueError:
                self.send_json(400, {"error": "Too many search parameters."})
                return
            try:
                status, payload = service.search_members(name)
                self.send_json(status, payload)
            except RuntimeError as error:
                self.send_json(500, {"error": str(error)})

        def try_overflow(self):
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if length < 0 or length > 4096:
                    self.send_json(413, {"error": "Request is too large."})
                    return
                request = json.loads(self.rfile.read(length))
                payload = str(request.get("input", "")).encode("ascii").decode("ascii")
            except (ValueError, UnicodeEncodeError, json.JSONDecodeError, AttributeError):
                self.send_json(400, {"error": "Use plain ASCII text for this exercise."})
                return
            try:
                self.send_json(200, service.try_overflow(payload))
            except RuntimeError as error:
                self.send_json(500, {"error": str(error)})

        def get_cookie(self, name):
            cookies = SimpleCookie()
            try:
                cookies.load(self.headers.get("Cookie", ""))
            except CookieError:
                return None
            cookie = cookies.get(name)
            return cookie.value if cookie else None

        def host_is_allowed(self):
            host_headers = self.headers.get_all("Host", [])
            if len(host_headers) != 1:
                return False
            try:
                authority = urlsplit("//" + host_headers[0])
                if authority.path or authority.username or authority.password:
                    return False
                authority.port  # Validate malformed port values.
            except ValueError:
                return False
            hostname = (authority.hostname or "").lower()
            return hostname in allowed_hosts

        def open_staff_menu(self):
            try:
                status, payload = service.open_staff_menu(self.get_cookie("access"))
                self.send_json(status, payload)
            except RuntimeError as error:
                self.send_json(500, {"allowed": False, "message": str(error)})

        def setup(self):
            super().setup()
            self.connection.settimeout(10)

        def end_headers(self):
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; script-src 'self'; style-src 'self'; font-src 'self'; "
                "img-src 'self' data:; connect-src 'self'; "
                "object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'",
            )
            super().end_headers()

        def send_file(self, path, extra_headers=None):
            try:
                body = path.read_bytes()
            except OSError:
                self.send_error(404)
                return
            content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
            if content_type.startswith("text/") or content_type == "application/javascript":
                content_type += "; charset=utf-8"
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            for name, value in extra_headers or []:
                self.send_header(name, value)
            self.end_headers()
            self.wfile.write(body)

        def send_json(self, status, payload):
            body = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format_string, *args):
            return

    return ChallengeHandler
