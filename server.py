# Custom local server for the Airport Parking Fee Calculator application.
# Serves the static index.html and routes /calculate calls directly into Docker.

import os
import json
import time
import subprocess
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

CONTAINER_IMAGE = "parking:1.0"
SERVER_PORT = 8000
SERVER_HOST = os.environ.get("HOST", "localhost")

# System dictionary metrics for tracking application telemetry
app_metrics = {
    "successful_runs": 0,
    "failed_runs": 0,
    "total_execution_seconds": 0.0
}

class ParkingAppHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        request_path = urlparse(self.path).path

        if request_path == "/":
            self.render_frontend()
        elif request_path == "/styles.css":
            self.render_stylesheet()
        elif request_path.endswith("/3d-car.png"):
            self.render_car_image()
        elif request_path == "/calculate":
            self.process_parking_calculation()
        elif request_path == "/metrics":
            self.render_prometheus_metrics()
        else:
            self.send_error(404, "Page Not Found")

    def render_frontend(self):
        """Loads and returns the index.html page to the browser client."""
        with open("index.html", "rb") as template_file:
            html_content = template_file.read()
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(html_content)

    def render_stylesheet(self):
        """Loads and returns the styles.css stylesheet file to the browser client."""
        with open("styles.css", "rb") as stylesheet_file:
            css_content = stylesheet_file.read()
        self.send_response(200)
        self.send_header("Content-Type", "text/css")
        self.end_headers()
        self.wfile.write(css_content)

    def render_car_image(self):
        """Loads and returns the 3d-car.png image asset to the browser client."""
        with open("3d-car.png", "rb") as image_file:
            image_content = image_file.read()
        self.send_response(200)
        self.send_header("Content-Type", "image/png")
        self.end_headers()
        self.wfile.write(image_content)

    def process_parking_calculation(self):
        """Passes browser parameters straight into our local compiled Linux binary container."""
        query_data = parse_qs(urlparse(self.path).query)
        hours_arg = query_data.get("hrs", [""])[0]
        minutes_arg = query_data.get("mins", [""])[0]

        start_timestamp = time.time()
        container_process = subprocess.run(
            ["docker", "run", "--rm", CONTAINER_IMAGE, hours_arg, minutes_arg],
            capture_output=True, 
            text=True, 
            timeout=15
        )
        app_metrics["total_execution_seconds"] += time.time() - start_timestamp

        # Process standard application return status channels
        if container_process.returncode == 0:
            app_metrics["successful_runs"] += 1
            json_payload = {"ok": True, "output": container_process.stdout.strip()}
        else:
            app_metrics["failed_runs"] += 1
            json_payload = {"ok": False, "output": container_process.stderr.strip() or "Calculation Error."}

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(json_payload).encode("utf-8"))

    def render_prometheus_metrics(self):
        """Exposes raw tracking metrics matching custom project parameters."""
        grand_total = app_metrics["successful_runs"] + app_metrics["failed_runs"]
        metrics_buffer = (
            "# HELP parking_calculations_total Total processed operations counter.\n"
            "# TYPE parking_calculations_total counter\n"
            'parking_calculations_total{result="ok"} %d\n'
            'parking_calculations_total{result="error"} %d\n'
            "# HELP parking_calculation_seconds Active application latency summary tracking.\n"
            "# TYPE parking_calculation_seconds summary\n"
            "parking_calculation_seconds_sum %f\n"
            "parking_calculation_seconds_count %d\n"
        ) % (app_metrics["successful_runs"], app_metrics["failed_runs"], app_metrics["total_execution_seconds"], grand_total)

        self.send_response(200)
        self.send_header("Content-Type", "text/plain; version=0.0.4")
        self.end_headers()
        self.wfile.write(metrics_buffer.encode("utf-8"))

if __name__ == "__main__":
    print(f"Parking web application interface live at http://{SERVER_HOST}:{SERVER_PORT}")
    server_instance = HTTPServer((SERVER_HOST, SERVER_PORT), ParkingAppHandler)
    try:
        server_instance.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down web application server instance.")
        server_instance.server_close()
