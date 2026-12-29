"""Local review desk HTTP interface and CLI. No external service or new dependency."""

from __future__ import annotations

import json
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import date_undo
from .config import VALID_CONTENT_TYPES
from .review_store import DATE_REASONS, ReviewConflict, ReviewStore, import_sources


ASSETS = Path(__file__).with_name("review_assets")


def make_server(store, port=8765, output_dir=Path("review/exports")):
    token = secrets.token_urlsafe(32)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            pass

        def send(self, status, body, content_type="application/json; charset=utf-8"):
            data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' "
                             "https://archive.acscricket.com; style-src 'self'; script-src 'self'; "
                             "connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
            self.end_headers()
            self.wfile.write(data)

        def safe_host(self):
            # Loopback binding + Host validation prevent DNS rebinding. Mutations
            # additionally need the per-process token and a same-origin request.
            return self.headers.get("Host") in {
                f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}"}

        def do_GET(self):
            if not self.safe_host():
                self.send(403, {"error": "Open the review desk using its localhost address"})
                return
            path = urlparse(self.path).path
            try:
                if path in {"/", "/app.js", "/style.css"}:
                    filename = {"/": "index.html", "/app.js": "app.js", "/style.css": "style.css"}[path]
                    mime = {"/": "text/html", "/app.js": "text/javascript", "/style.css": "text/css"}[path]
                    self.send(200, (ASSETS / filename).read_bytes(), mime + "; charset=utf-8")
                elif path == "/api/queue":
                    items, version = store.queue_snapshot()
                    pages = store.page_checks()
                    compact = []
                    for i in items:
                        title = i["value"].get("matchup", i["payload"]["title"])
                        compact.append({k: i[k] for k in ["id", "collection", "kind", "page", "status", "active", "position", "matches_willis"]} |
                                       {"title": title, "date": i["value"].get("date", ""),
                                        "content_type": i["value"].get("content_type", ""), "reasons": i["payload"]["reasons"],
                                        "priority": i["payload"]["priority"]})
                    self.send(200, {"items": compact, "token": token, "queue_version": version,
                                    "pages": pages,
                                    "content_types": sorted(VALID_CONTENT_TYPES | {"event information"}),
                                    "date_reasons": DATE_REASONS,
                                    "import": store.latest_import(), "database": str(store.path.resolve())})
                elif path == "/api/date-reasons":
                    query = parse_qs(urlparse(self.path).query)
                    collection = query.get("collection", [None])[0]
                    if "reason" in query:
                        self.send(200, store.date_reason_groups(query["reason"][0], collection))
                    else:
                        self.send(200, store.date_reason_counts(collection))
                elif path.startswith("/api/date-batches/"):
                    self.send(200, date_undo.list_batches(store, path.removeprefix("/api/date-batches/")))
                elif path.startswith("/api/cutting/"):
                    self.send(200, store.cutting_entries(path.removeprefix("/api/cutting/")))
                elif path.startswith("/api/items/"):
                    self.send(200, store.detail(path.removeprefix("/api/items/")))
                else:
                    self.send(404, {"error": "Not found"})
            except ReviewConflict as exc:
                self.send(409, {"error": str(exc)})
            except KeyError as exc:
                self.send(404, {"error": str(exc)})
            except Exception:
                self.send(500, {"error": "Could not read the review data. Check the local database and retry."})

        def do_POST(self):
            origin = self.headers.get("Origin")
            allowed_origins = {f"http://127.0.0.1:{self.server.server_port}",
                               f"http://localhost:{self.server.server_port}"}
            if (not self.safe_host() or self.headers.get("X-Review-Token") != token
                    or (origin is not None and origin not in allowed_origins)):
                self.send(403, {"error": "Refresh the local review desk before saving"})
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 6000000:
                    raise ValueError("Invalid request size")
                body = json.loads(self.rfile.read(length))
                if not isinstance(body, dict):
                    raise ValueError("Expected a review decision")
                path = urlparse(self.path).path
                if path.startswith("/api/items/"):
                    required = {"status", "value", "note", "revision", "evidence_hash"}
                    if set(body) - {"date_reason"} != required:
                        raise ValueError("Incomplete review decision; reload the item")
                    self.send(200, store.save(path.removeprefix("/api/items/"), **body))
                elif path == "/api/entries":
                    if set(body) - {"note"} != {"collection", "page", "value"}:
                        raise ValueError("Enter the details of the missing entry")
                    self.send(200, store.add_entry(**body))
                elif path == "/api/page-check":
                    if set(body) != {"collection", "page", "complete", "revision", "entries"}:
                        raise ValueError("Incomplete page check; refresh the queue")
                    self.send(200, store.check_page(**body))
                elif path in {"/api/cutting-preview", "/api/cutting-approve"}:
                    commit = path == "/api/cutting-approve"
                    required = {"anchor", "cutting", "cutting_date", "selections"}
                    if commit:
                        required.add("preview")
                    if set(body) - {"date_reason"} != required:
                        raise ValueError("Incomplete cutting date request.")
                    self.send(200, store.cutting_dates(commit=commit, **body))
                elif path in {"/api/date-undo-preview", "/api/date-undo"}:
                    commit = path == "/api/date-undo"
                    if set(body) - {"date_reason"} != ({"batch", "preview"} if commit else {"batch"}):
                        raise ValueError("Select a date batch and preview the undo.")
                    self.send(200, date_undo.undo(store, commit=commit, **body))
                elif path == "/api/date-skip-review":
                    if set(body) - {"date_reason"} != {"batch", "item", "action", "review_key"}:
                        raise ValueError("Preview this skipped entry before saving.")
                    self.send(200, date_undo.resolve_skipped(store, **body))
                elif path == "/api/export":
                    self.send(200, store.export(output_dir))
                else:
                    self.send(404, {"error": "Not found"})
            except ReviewConflict as exc:
                self.send(409, {"error": str(exc)})
            except (ValueError, TypeError) as exc:
                self.send(400, {"error": str(exc)})
            except Exception:
                self.send(500, {"error": "The operation could not finish. Your previous saved decisions are unchanged."})

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def register_parser(subparsers):
    parser = subparsers.add_parser("review", help="Import, review, and export durable human corrections.")
    actions = parser.add_subparsers(dest="review_action", required=True)
    for action in ("import", "serve", "export"):
        p = actions.add_parser(action, help={"import": "Refresh candidates without losing decisions.",
                                            "serve": "Open the local review desk.",
                                            "export": "Regenerate corrected and approved outputs."}[action])
        p.add_argument("--db", default="review/review.sqlite3", help="Durable local review database.")
        if action == "import":
            p.add_argument("--manifest", default="review_sources.json", help="Explicit collection/source mappings.")
        else:
            p.add_argument("--output-dir", default="review/exports")
        if action == "serve":
            p.add_argument("--port", type=int, default=8765)
        p.set_defaults(func=run)
    return parser


def run(args):
    store = ReviewStore(Path(args.db))
    if args.review_action == "import":
        report = import_sources(store, Path(args.manifest))
        for collection, counts in report["collections"].items():
            print(f"{collection}: {counts['index_items']} index entries, {counts['transcript_pages']} transcription pages")
            for model, choice in counts["model_indexes"].items():
                print(f"  {model}")
                for name in [choice["selected"], *choice["excluded"]]:
                    action = "Keep" if name == choice["selected"] else "Exclude"
                    score = choice["scores"].get(name)
                    detail = (f" ({score['correct_dates']} correct dates, {score['matched']} matched entries)"
                              if score else "")
                    print(f"    {action} {name}{detail}")
        for warning in report["warnings"]:
            print(f"Warning: {warning}")
        print(f"Saved candidates to {store.path}. Existing decisions retained.")
    elif args.review_action == "export":
        print(store.export(Path(args.output_dir))["path"])
    else:
        server = make_server(store, args.port, Path(args.output_dir))
        print(f"Tony Webb review desk: http://127.0.0.1:{server.server_port}", flush=True)
        print(f"Decisions saved to {store.path.resolve()}. Press Ctrl-C to stop.", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.server_close()
