#!/usr/bin/env python3
"""
Simple HTTP server for the SAUVC Annotation Review Tool.

Serves the project root so that both the tool and the images are accessible.
Provides REST API endpoints for persistent review data storage.

Usage:
    python perception/annotation_review_tool/serve.py
    Then open: http://localhost:8080/perception/annotation_review_tool/review_tool.html
"""

from http.server import HTTPServer, SimpleHTTPRequestHandler
import os
import json
import sys
from pathlib import Path

# Serve from the project root so that both the tool and the images are accessible
PROJECT_ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
PORT = 8080

# Persistent review data file
REVIEW_DATA_FILE = os.path.join(PROJECT_ROOT, "outputs/reports/pilot_annotations/review_data.json")


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=PROJECT_ROOT, **kwargs)

    def log_message(self, format, *args):
        # Suppress default logging for cleaner output
        pass

    def do_GET(self):
        """Handle GET requests including API endpoints."""
        if self.path == "/api/review":
            self._serve_review_data()
        elif self.path == "/api/review/status":
            self._serve_review_status()
        else:
            super().do_GET()

    def do_POST(self):
        """Handle POST requests including API endpoints."""
        if self.path == "/api/review":
            self._save_review_data()
        else:
            self.send_error(404, "Not found")

    def _serve_review_data(self):
        """Serve the saved review data as JSON."""
        try:
            if os.path.exists(REVIEW_DATA_FILE):
                with open(REVIEW_DATA_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
            else:
                data = {}
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(data).encode("utf-8"))
        except Exception as e:
            self.send_error(500, str(e))

    def _save_review_data(self):
        """Save review data sent in the request body."""
        try:
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length)
            data = json.loads(body.decode("utf-8"))

            # Ensure output directory exists
            os.makedirs(os.path.dirname(REVIEW_DATA_FILE), exist_ok=True)

            with open(REVIEW_DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "saved"}).encode("utf-8"))
        except Exception as e:
            self.send_error(500, str(e))

    def _serve_review_status(self):
        """Serve review statistics."""
        try:
            if os.path.exists(REVIEW_DATA_FILE):
                with open(REVIEW_DATA_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
            else:
                data = {}

            # Calculate stats
            total = 0
            approved = 0
            rejected = 0
            uncertain = 0
            pending = 0

            for sample_id, entry in data.items():
                status = entry.get("status", "pending")
                total += 1
                if status == "approved":
                    approved += 1
                elif status == "rejected":
                    rejected += 1
                elif status == "uncertain":
                    uncertain += 1
                else:
                    pending += 1

            stats = {
                "total": total,
                "approved": approved,
                "rejected": rejected,
                "uncertain": uncertain,
                "pending": pending,
            }

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(stats).encode("utf-8"))
        except Exception as e:
            self.send_error(500, str(e))


if __name__ == "__main__":
    os.chdir(PROJECT_ROOT)
    server = HTTPServer(("0.0.0.0", PORT), Handler)
    print(f"SAUVC Annotation Review Tool")
    print(f"Serving project root: {PROJECT_ROOT}")
    print(f"Review data file: {REVIEW_DATA_FILE}")
    print(f"Open: http://localhost:{PORT}/perception/annotation_review_tool/review_tool.html")
    print(f"Press Ctrl+C to stop")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down...")
        server.server_close()