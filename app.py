from flask import Flask, render_template, request, redirect, session
import requests, os, time
from functools import wraps
from werkzeug.utils import secure_filename

# =====================
# Flask App
# =====================
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret")

# =====================
# Google OAuth
# =====================
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
GOOGLE_REDIRECT_URI = os.getenv("GOOGLE_REDIRECT_URI")

# =====================
# VirusTotal
# =====================
VT_API_KEY = os.getenv("VT_API_KEY")

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# =====================
# Login Required
# =====================
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user" not in session:
            return redirect("/")
        return f(*args, **kwargs)
    return decorated

# =====================
# Routes
# =====================
@app.route("/")
def index():
    return render_template(
        "index.html",
        logged="user" in session,
        user=session.get("user")
    )

@app.route("/login/google")
def login_google():
    return redirect(
        "https://accounts.google.com/o/oauth2/v2/auth"
        f"?client_id={GOOGLE_CLIENT_ID}"
        f"&redirect_uri={GOOGLE_REDIRECT_URI}"
        "&response_type=code"
        "&scope=openid%20email%20profile"
    )

@app.route("/login/google/callback")
def google_callback():
    try:
        code = request.args.get("code")

        token = requests.post(
            "https://oauth2.googleapis.com/token",
            data={
                "code": code,
                "client_id": GOOGLE_CLIENT_ID,
                "client_secret": GOOGLE_CLIENT_SECRET,
                "redirect_uri": GOOGLE_REDIRECT_URI,
                "grant_type": "authorization_code"
            },
            timeout=10
        ).json()

        userinfo = requests.get(
            "https://www.googleapis.com/oauth2/v2/userinfo",
            headers={"Authorization": f"Bearer {token['access_token']}"},
            timeout=10
        ).json()

        session["user"] = {
            "name": userinfo.get("name"),
            "email": userinfo.get("email"),
            "picture": userinfo.get("picture")
        }

        return redirect("/")

    except Exception:
        return render_template("index.html", logged=False, result="❌ فشل تسجيل الدخول")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# =====================
# Scan URL
# =====================
@app.route("/scan", methods=["POST"])
@login_required
def scan():
    try:
        url = request.form.get("url")
        headers = {"x-apikey": VT_API_KEY}

        r = requests.post(
            "https://www.virustotal.com/api/v3/urls",
            headers=headers,
            data={"url": url},
            timeout=10
        )

        analysis_id = r.json()["data"]["id"]
        time.sleep(3)

        report = requests.get(
            f"https://www.virustotal.com/api/v3/analyses/{analysis_id}",
            headers=headers,
            timeout=10
        ).json()

        stats = report["data"]["attributes"]()
