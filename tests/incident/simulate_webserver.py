import argparse
import time
from http.server import BaseHTTPRequestHandler, HTTPServer


class IncidentHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path == "/service-down":
            self.send_response(503)
            self.end_headers()
            self.wfile.write(b"Service Unavailable")

        elif self.path == "/slow":
            time.sleep(10)
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Slow response")

        else:
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Web server is running.")

    def log_message(self, format, *args):
        print("[WEB]", format % args)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Simulate web service incidents"
    )
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8080)

    args = parser.parse_args()

    server = HTTPServer((args.host, args.port), IncidentHandler)

    print("Mock web server started.")
    print(f"Address: http://{args.host}:{args.port}")
    print("/service-down -> HTTP 503")
    print("/slow -> HTTP 200 with 10-second delay")
    print("Press Ctrl+C to stop.")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping mock web server...")
    finally:
        server.server_close()