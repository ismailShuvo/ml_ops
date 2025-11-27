#!/usr/bin/env python3
from http.server import BaseHTTPRequestHandler, HTTPServer
import time

PORT = 8001

class MetricsHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/metrics':
            self.send_response(200)
            self.send_header('Content-type','text/plain; version=0.0.4')
            self.end_headers()
            # Write your dummy metric
            self.wfile.write(b"mlflow_up 1\n")
        else:
            self.send_response(404)
            self.end_headers()

def run():
    server_address = ('0.0.0.0', PORT)
    httpd = HTTPServer(server_address, MetricsHandler)
    print(f"Starting MLflow dummy exporter on port {PORT}")
    httpd.serve_forever()

if __name__ == '__main__':
    run()

