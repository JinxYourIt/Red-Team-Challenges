"""Application composition and HTTP server lifecycle."""
import os
import platform
import threading
import webbrowser
from http.server import ThreadingHTTPServer

from .config import Settings
from .controllers import make_handler
from .repositories import MemberRepository, ResultsRepository
from .services import TrainingService


def main():
    settings = Settings.from_environment()
    machine_name = os.environ.get("COMPUTERNAME") or platform.node() or "unknown"
    service = TrainingService(
        MemberRepository(settings.database_path),
        ResultsRepository(settings.results_path, machine_name),
    )
    service.initialize()
    server = ThreadingHTTPServer((settings.host, settings.port), make_handler(service, settings.views_dir))
    hub_url = f"http://{settings.host}:{settings.port}"
    print(f"Red Team Training Hub is running at {hub_url}")
    print("Training targets and records are fictional.")
    if settings.open_browser:
        timer = threading.Timer(1.0, webbrowser.open_new_tab, args=(hub_url,))
        timer.daemon = True
        timer.start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping the challenge hub.")
    finally:
        server.server_close()