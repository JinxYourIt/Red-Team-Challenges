"""Application composition and HTTP server lifecycle."""
import threading
import webbrowser
from http.server import ThreadingHTTPServer

from .config import Settings
from .controllers import make_handler
from .repositories import MemberRepository
from .services import TrainingService


class BoundedThreadingHTTPServer(ThreadingHTTPServer):
    """Limit concurrent request handlers so clients cannot spawn unbounded threads."""
    daemon_threads = True
    request_queue_size = 32

    def __init__(self, *args, **kwargs):
        self._worker_slots = threading.BoundedSemaphore(32)
        super().__init__(*args, **kwargs)

    def process_request(self, request, client_address):
        if not self._worker_slots.acquire(blocking=False):
            try:
                request.settimeout(1)
                request.sendall(
                    b"HTTP/1.1 503 Service Unavailable\r\n"
                    b"Connection: close\r\nContent-Length: 0\r\n\r\n"
                )
            except OSError:
                pass
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except Exception:
            self._worker_slots.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self._worker_slots.release()


def main():
    settings = Settings.from_environment()
    service = TrainingService(MemberRepository(settings.database_path))
    service.initialize()
    server = BoundedThreadingHTTPServer(
        (settings.host, settings.port),
        make_handler(service, settings.views_dir, settings.allowed_hosts),
    )
    hub_url = f"http://{settings.host}:{settings.port}"
    print(f"Red Team Training Hub is running at {hub_url}")
    print("Training target data is fictional.")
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
