"""
BloodLink — Smart Blood Donation Management System
Desktop application entry point.

    python main.py              -> opens BloodLink in its own desktop window
                                   (needs pywebview; otherwise falls back to a browser app window)
    python main.py --browser    -> opens BloodLink in your web browser instead
    python main.py --server     -> only starts the server (open http://127.0.0.1:8080 yourself)

Backend : Python + Flask + SQLite
Frontend: HTML + CSS + JavaScript (Jinja2 templates)
"""
import argparse
import os
import shutil
import socket
import subprocess
import sys
import threading
import time
import webbrowser

from werkzeug.serving import make_server

from bloodlink import config, create_app


def find_free_port(preferred: int) -> int:
    """Use port 8080 if it is free, otherwise any free port."""
    for port in (preferred, 0):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind((config.HOST, port))
                return s.getsockname()[1]
            except OSError:
                continue
    return preferred


class ServerThread(threading.Thread):
    """Runs the Flask web server in the background."""

    def __init__(self, app, port):
        super().__init__(daemon=True)
        self.server = make_server(config.HOST, port, app, threaded=True)

    def run(self):
        self.server.serve_forever()

    def shutdown(self):
        self.server.shutdown()


def wait_until_ready(port, timeout=10.0):
    end = time.time() + timeout
    while time.time() < end:
        with socket.socket() as s:
            if s.connect_ex((config.HOST, port)) == 0:
                return True
        time.sleep(0.1)
    return False


def open_app_window(url) -> bool:
    """Open Edge/Chrome in 'app mode' (a window without tabs/address bar)."""
    candidates = []
    if os.name == "nt":
        pf = [os.environ.get("PROGRAMFILES(X86)", ""), os.environ.get("PROGRAMFILES", ""),
              os.environ.get("LOCALAPPDATA", "")]
        for base in pf:
            if base:
                candidates += [os.path.join(base, "Microsoft", "Edge", "Application", "msedge.exe"),
                               os.path.join(base, "Google", "Chrome", "Application", "chrome.exe")]
    for name in ("microsoft-edge", "google-chrome", "chromium", "chromium-browser", "chrome"):
        found = shutil.which(name)
        if found:
            candidates.append(found)
    for exe in candidates:
        if exe and os.path.exists(exe):
            try:
                subprocess.Popen([exe, f"--app={url}", "--window-size=1366,820"])
                return True
            except OSError:
                continue
    return False


def main():
    parser = argparse.ArgumentParser(description="BloodLink desktop application")
    parser.add_argument("--browser", action="store_true", help="open in the web browser")
    parser.add_argument("--server", action="store_true", help="only run the server")
    args = parser.parse_args()

    app = create_app()                       # creates data/bloodlink.db on first run
    port = find_free_port(config.PORT)
    url = f"http://{config.HOST}:{port}/"

    server = ServerThread(app, port)
    server.start()
    wait_until_ready(port)

    print("=" * 58)
    print(f"  {config.APP_FULL_NAME}")
    print(f"  Running at : {url}")
    print(f"  Database   : {config.DB_PATH}")
    print("  Login      : Admin / 1234")
    print("=" * 58)

    if not args.browser and not args.server:
        try:
            import webview                   # pywebview -> real desktop window
            webview.create_window("BloodLink — Blood Donation Management", url,
                                  width=1366, height=820, min_size=(1000, 650))
            webview.start()
            server.shutdown()
            return
        except ImportError:
            print("  (pywebview not installed — opening an app window instead)")
        except Exception as exc:             # e.g. missing WebView2 runtime
            print(f"  (desktop window unavailable: {exc}) — opening an app window instead")
        if not open_app_window(url):
            webbrowser.open(url)
    elif args.browser:
        webbrowser.open(url)

    print("  Close this window or press Ctrl + C to stop BloodLink.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        print("  BloodLink stopped.")


if __name__ == "__main__":
    sys.exit(main())
