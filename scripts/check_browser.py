"""Run the publication gate against the built site on a temporary loopback port."""
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import subprocess
import threading


ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def handle(self):
        try:
            super().handle()
        except (BrokenPipeError, ConnectionResetError):
            pass  # Navigating away can cancel a partially served local resource.


class PreviewServer(ThreadingHTTPServer):
    request_queue_size = 128


def main():
    output = Path(os.environ.get("SITE_OUTPUT", ROOT / "docs")).resolve()
    if not (output / "sitemap.xml").is_file():
        raise SystemExit(f"Build the site first: missing {output}/sitemap.xml")
    with PreviewServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(output))) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        env = dict(os.environ, SITE_PREVIEW=f"http://127.0.0.1:{server.server_port}/", SITE_OUTPUT=str(output))
        failures = []
        try:
            for script in sorted((ROOT / "scripts").glob("test_*.cjs"),
                                 key=lambda p: (p.name != "test_site_layout.cjs", p.name)):
                print(f"Checking {script.name}", flush=True)
                result = subprocess.run(["node", str(script)], cwd=ROOT, env=env, timeout=1200)
                if result.returncode:
                    failures.append(script.name)
        finally:
            server.shutdown()
            thread.join()
        if failures:
            raise SystemExit("Browser checks failed: " + ", ".join(failures))


if __name__ == "__main__":
    main()
