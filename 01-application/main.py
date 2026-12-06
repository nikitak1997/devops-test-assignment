import os
import socket

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI(title="DevOps Test Application")

Instrumentator().instrument(app).expose(app)


@app.get("/", response_class=HTMLResponse)
def index():
    hostname = socket.gethostname()
    ip_address = socket.gethostbyname(hostname)
    author = os.getenv("AUTHOR", "Unknown")

    return f"""
    <html>
        <head>
            <title>DevOps Test Application</title>
        </head>
        <body>
            <h1>DevOps Test Application</h1>
            <p>Hostname: {hostname}</p>
            <p>IP address: {ip_address}</p>
            <p>Author: {author}</p>
        </body>
    </html>
    """


@app.get("/health")
def health():
    return {"status": "ok"}
