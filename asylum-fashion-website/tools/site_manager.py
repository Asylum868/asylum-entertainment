#!/usr/bin/env python3
import base64
import json
import re
import shutil
import threading
import time
import unicodedata
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent
GALLERY_FILE = ROOT / "content" / "gallery.json"
IMAGE_DIRECTORY = ROOT / "assets" / "images" / "gallery"
DEPLOY_DIRECTORY = ROOT / "ready-to-upload"
PORT = 4173
DEPLOY_ENTRIES = [
    "index.html", "portfolio.html", "services.html", "about.html",
    "contact.html", "thank-you.html", "assets", "content", "_headers", "netlify.toml"
]


def read_gallery():
    return json.loads(GALLERY_FILE.read_text(encoding="utf-8"))


def write_gallery(items):
    GALLERY_FILE.write_text(json.dumps(items, indent=2) + "\n", encoding="utf-8")


def slugify(value):
    normalized = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", normalized.lower()).strip("-")[:55]
    return slug or "photo"


def build_deploy_folder():
    shutil.rmtree(DEPLOY_DIRECTORY, ignore_errors=True)
    DEPLOY_DIRECTORY.mkdir(parents=True, exist_ok=True)
    for entry in DEPLOY_ENTRIES:
        source = ROOT / entry
        destination = DEPLOY_DIRECTORY / entry
        if not source.exists():
            continue
        if source.is_dir():
            shutil.copytree(source, destination)
        else:
            shutil.copy2(source, destination)


class SiteManagerHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def send_json(self, status, data):
        payload = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length > 18 * 1024 * 1024:
            raise ValueError("Image is too large. Please choose a smaller file.")
        return json.loads(self.rfile.read(length))

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/gallery":
            self.send_json(200, read_gallery())
            return
        if path in ("/manager", "/manager/"):
            self.path = "/manager/index.html"
        super().do_GET()

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            if path == "/api/gallery":
                body = self.read_json()
                title = str(body.get("title", "")).strip()
                alt = str(body.get("alt", "")).strip()
                category = body.get("category")
                image_data = body.get("imageData")
                if not title or not alt or category not in ("fashion", "beauty", "event") or not image_data:
                    self.send_json(400, {"error": "Please complete every photo field."})
                    return

                image_bytes = base64.b64decode(image_data, validate=True)
                if not image_bytes or len(image_bytes) > 14 * 1024 * 1024:
                    self.send_json(400, {"error": "The resized image is too large."})
                    return

                identifier = f"{slugify(title)}-{int(time.time() * 1000)}"
                filename = f"{identifier}.webp"
                IMAGE_DIRECTORY.mkdir(parents=True, exist_ok=True)
                (IMAGE_DIRECTORY / filename).write_bytes(image_bytes)

                items = read_gallery()
                items.insert(0, {
                    "id": identifier,
                    "title": title,
                    "category": category,
                    "alt": alt,
                    "src": f"assets/images/gallery/{filename}",
                    "featured": bool(body.get("featured"))
                })
                write_gallery(items)
                build_deploy_folder()
                self.send_json(201, {"ok": True})
                return

            if path == "/api/build":
                build_deploy_folder()
                self.send_json(200, {"message": "The ready-to-upload folder is prepared."})
                return

            self.send_json(404, {"error": "Not found."})
        except Exception as error:
            self.send_json(500, {"error": str(error) or "Something went wrong."})

    def do_DELETE(self):
        path = unquote(urlparse(self.path).path)
        if not path.startswith("/api/gallery/"):
            self.send_json(404, {"error": "Not found."})
            return

        identifier = path[len("/api/gallery/"):]
        items = read_gallery()
        item = next((entry for entry in items if entry.get("id") == identifier), None)
        if not item:
            self.send_json(404, {"error": "Photograph not found."})
            return

        source = str(item.get("src", ""))
        if source.startswith("assets/images/gallery/"):
            image_path = (ROOT / source).resolve()
            if IMAGE_DIRECTORY.resolve() in image_path.parents:
                image_path.unlink(missing_ok=True)

        write_gallery([entry for entry in items if entry.get("id") != identifier])
        build_deploy_folder()
        self.send_json(200, {"ok": True})


if __name__ == "__main__":
    IMAGE_DIRECTORY.mkdir(parents=True, exist_ok=True)
    build_deploy_folder()
    server = ThreadingHTTPServer(("127.0.0.1", PORT), SiteManagerHandler)
    url = f"http://127.0.0.1:{PORT}/manager/"
    print(f"Asylum Site Manager: {url}")
    threading.Timer(0.7, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
