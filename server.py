from flask import Flask, request, jsonify, Response
import os, uuid, hashlib

app = Flask(__name__)
SITES = {}  # in-memory store: token -> html

SECRET = os.environ.get("UPLOAD_SECRET", "railwaysecret123")

@app.route("/upload", methods=["POST"])
def upload():
    auth = request.headers.get("X-Secret", "")
    if auth != SECRET:
        return jsonify({"error": "unauthorized"}), 401
    html = request.data.decode("utf-8")
    token = uuid.uuid4().hex[:10]
    SITES[token] = html
    base = os.environ.get("RAILWAY_PUBLIC_DOMAIN", request.host)
    url = f"https://{base}/s/{token}"
    return jsonify({"url": url})

@app.route("/s/<token>")
def serve(token):
    html = SITES.get(token)
    if not html:
        return "Site not found", 404
    return Response(html, mimetype="text/html")

@app.route("/health")
def health():
    return "ok"

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
