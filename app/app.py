import os

from flask import Flask

app = Flask(__name__)


@app.route("/")
def home():
    return "Hello from Flask + Kubernetes! 🚀"


@app.route("/health")
def health():
    return "Healthy", 200, {"Cache-Control": "no-store"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
