"""HTTP controller: routes requests to application services and views."""
from http.cookies import CookieError, SimpleCookie
from http.server import SimpleHTTPRequestHandler
from urllib.parse import parse_qs, urlparse
import json
import mimetypes
import re


PARTICIPANT_NAME_PATTERN = re.compile(r"^[^\x00-\x1f\x7f]{1,64}$")


def build_asset_routes(views_dir):
    routes = {
        "/": views_dir / "hub" / "index.html",
        "/hub.css": views_dir / "hub" / "hub.css",
        "/hub.js": views_dir / "hub" / "hub.js",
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


def make_handler(service, views_dir):
    assets = build_asset_routes(views_dir)

    class ChallengeHandler(SimpleHTTPRequestHandler):
        def do_GET(self):
            parsed = urlparse(self.path)
            if parsed.path == "/api/health":
                self.send_json(200, {"service": "red-team-training-hub"})
            elif parsed.path == "/api/sql/search":
                self.search_members(parsed.query)
            elif parsed.path == "/api/cookie/staff-menu":
                self.open_staff_menu()
            elif parsed.path in assets:
                extra = []
                if parsed.path in ("/challenges/cookie-jar", "/challenges/cookie-jar/") and self.get_cookie("access") is None:
                    extra.append(("Set-Cookie", "access=member; Path=/; SameSite=Lax; Max-Age=3600"))
                self.send_file(assets[parsed.path], extra)
            else:
                self.send_error(404)

        def do_HEAD(self):
            self.send_error(404)

        def do_POST(self):
            if urlparse(self.path).path != "/api/overflow/try":
                self.send_json(404, {"error": "Not found."})
                return
            self.try_overflow()

        def search_members(self, query_string):
            participant = self.participant_name()
            if not participant:
                self.send_json(400, {"error": "Enter your assigned name on the challenge hub first."})
                return
            name = parse_qs(query_string).get("name", [""])[0]
            try:
                status, payload = service.search_members(participant, name)
                self.send_json(status, payload)
            except RuntimeError as error:
                self.send_json(500, {"error": str(error)})

        def try_overflow(self):
            participant = self.participant_name()
            if not participant:
                self.send_json(400, {"error": "Enter your assigned name on the challenge hub first."})
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if length > 4096:
                    self.send_json(413, {"error": "Request is too large."})
                    return
                request = json.loads(self.rfile.read(length))
                payload = str(request.get("input", "")).encode("ascii").decode("ascii")
            except (ValueError, UnicodeEncodeError, json.JSONDecodeError, AttributeError):
                self.send_json(400, {"error": "Use plain ASCII text for this exercise."})
                return
            try:
                self.send_json(200, service.try_overflow(participant, payload))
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

        def open_staff_menu(self):
            participant = self.participant_name()
            if not participant:
                self.send_json(400, {"allowed": False, "message": "Enter your assigned name on the challenge hub first."})
                return
            try:
                status, payload = service.open_staff_menu(participant, self.get_cookie("access"))
                self.send_json(status, payload)
            except RuntimeError as error:
                self.send_json(500, {"allowed": False, "message": str(error)})

        def participant_name(self):
            name = self.headers.get("X-Participant-Name", "").strip()
            return name if PARTICIPANT_NAME_PATTERN.fullmatch(name) else None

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
            print("[red-team-lab] " + format_string % args)

    return ChallengeHandler
