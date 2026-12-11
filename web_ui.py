from __future__ import annotations

from flask import Flask, render_template_string, request
from markupsafe import escape
import dns.resolver

from lib.core import Config
from lib.engine import run_custom

app = Flask(__name__)
config = Config()


def resolve_mx(target: str) -> str | None:
    domain = target.strip().split("@")[-1].strip("<> ")
    if not domain or "@" not in target:
        return None
    try:
        records = dns.resolver.resolve(domain, "MX")
        best = min(records, key=lambda r: r.preference)
        return str(best.exchange).rstrip(".")
    except Exception:
        try:
            dns.resolver.resolve(domain, "A")
            return domain
        except Exception:
            return None

HTML = r"""
<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MailSpoof Web</title>
<style>
:root { color-scheme: light; }
* { box-sizing: border-box; }
body { margin:0; background:#f7f7f8; color:#18181b; font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif; }
.wrap { max-width:880px; margin:40px auto; padding:0 20px; }
header { margin-bottom:24px; }
h1 { font-size:22px; margin:0 0 4px; letter-spacing:-.02em; }
h2 { font-size:16px; margin:0 0 14px; }
.sub { color:#71717a; }
.card { background:#fff; border:1px solid #e4e4e7; border-radius:8px; padding:24px; box-shadow:0 1px 2px rgba(0,0,0,.03); }
label { display:block; font-weight:600; margin:14px 0 6px; font-size:13px; }
input, select, textarea { width:100%; padding:9px 11px; border:1px solid #d4d4d8; border-radius:6px; background:#fff; color:#18181b; font:inherit; }
textarea { min-height:160px; resize:vertical; font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:12px; }
.row { display:grid; grid-template-columns:1fr 1fr; gap:16px; }
.check { display:flex; align-items:center; gap:8px; }
.check input { width:auto; }
.inline { display:flex; gap:8px; align-items:center; }
.inline input { flex:1; }
.mxbtn { white-space:nowrap; }
.actions { display:flex; gap:10px; margin-top:22px; flex-wrap:wrap; }
button { padding:9px 16px; border-radius:6px; border:1px solid #d4d4d8; background:#fff; color:#18181b; font:inherit; font-weight:600; cursor:pointer; }
button.primary { background:#18181b; color:#fff; border-color:#18181b; }
button:hover { opacity:.85; }
.note { color:#71717a; font-size:12px; margin-top:6px; }
.msg { padding:12px 14px; border-radius:6px; margin-bottom:18px; border:1px solid; }
.msg.ok { background:#f0fdf4; border-color:#bbf7d0; color:#166534; }
.msg.err { background:#fef2f2; border-color:#fecaca; color:#991b1b; }
.preview { margin-top:26px; border-top:1px solid #e4e4e7; padding-top:20px; }
.mailhead { background:#fafafa; border:1px solid #e4e4e7; border-radius:6px 6px 0 0; padding:14px 16px; font-size:13px; line-height:1.8; word-break:break-all; }
.k { display:inline-block; width:70px; color:#71717a; font-weight:600; }
.tabs { display:flex; gap:6px; margin-top:14px; }
.tab { padding:6px 12px; font-size:12px; background:#fff; color:#52525b; }
.tab.active { background:#18181b; color:#fff; border-color:#18181b; }
.pane { margin-top:10px; }
[hidden] { display:none !important; }
iframe { width:100%; height:560px; border:1px solid #e4e4e7; border-radius:6px; background:#fff; display:block; }
.source { max-height:560px; overflow:auto; margin:0; padding:14px; background:#fafafa; border:1px solid #e4e4e7; border-radius:6px; font:12px/1.6 ui-monospace,SFMono-Regular,Menlo,monospace; white-space:pre-wrap; word-break:break-word; }
@media (max-width:640px) { .row { grid-template-columns:1fr; } iframe { height:420px; } }
</style>
</head>
<body>
<div class="wrap">
<header>
  <h1>MailSpoof Web</h1>
  <div class="sub">Nur für autorisierte Tests auf eigene Postfächer.</div>
</header>
<div class="card">
  {% if message %}
  <div class="msg {{ 'ok' if message_ok else 'err' }}">{{ message }}</div>
  {% endif %}
  <form method="post">
    <input type="hidden" name="load" value="" id="load-flag">
    <label for="template">Template</label>
    <select id="template" name="template" onchange="document.getElementById('load-flag').value='1'; this.form.submit()">
      <option value="custom" {% if template == 'custom' %}selected{% endif %}>Eigene Eingabe</option>
      {% for s in scenarios %}
      <option value="{{ s.id }}" {% if template == s.id|string %}selected{% endif %}>{{ s.id }} - {{ s.name }} ({{ s.category }})</option>
      {% endfor %}
    </select>
    <div class="note">Beim Auswählen werden Absender, Betreff und Body geladen.</div>
    <div class="row">
      <div>
        <label for="from_email">Absender-Email</label>
        <input id="from_email" name="from_email" value="{{ v.from_email }}" required>
      </div>
      <div>
        <label for="from_name">Absender-Name</label>
        <input id="from_name" name="from_name" value="{{ v.from_name }}" required>
      </div>
    </div>
    <label for="subject">Betreff</label>
    <input id="subject" name="subject" value="{{ v.subject }}" required>
    <label for="target">Ziel-Email</label>
    <div class="inline">
      <input id="target" name="target" type="email" value="{{ v.target }}" required>
      <button type="submit" name="mx" value="1" class="mxbtn">MX ermitteln</button>
    </div>
    <label class="check"><input type="checkbox" name="auto_mx" value="1" {% if v.auto_mx %}checked{% endif %}> SMTP automatisch aus Zieldomain (MX, Port 25)</label>
    <div class="note">Automatisches MX gilt nicht, wenn ein Profil ausgewählt ist.</div>
    <label for="body">Body (HTML erlaubt)</label>
    <textarea id="body" name="body" required>{{ v.body }}</textarea>
    <div class="row">
      <div>
        <label for="smtp_host">SMTP Host</label>
        <input id="smtp_host" name="smtp_host" value="{{ v.smtp_host }}" required>
      </div>
      <div>
        <label for="smtp_port">SMTP Port</label>
        <input id="smtp_port" name="smtp_port" type="number" value="{{ v.smtp_port }}" required>
      </div>
    </div>
    <div class="row">
      <div>
        <label for="smtp_user">SMTP User (optional)</label>
        <input id="smtp_user" name="smtp_user" value="{{ v.smtp_user }}">
      </div>
      <div>
        <label for="smtp_pass">SMTP Passwort (optional)</label>
        <input id="smtp_pass" name="smtp_pass" type="password" value="{{ v.smtp_pass }}">
      </div>
    </div>
    <label for="profile">Profil (optional, überschreibt Host/Port/User/Pass)</label>
    <select id="profile" name="profile">
      <option value="">-- keins --</option>
      {% for name in profiles %}
      <option value="{{ name }}" {% if v.profile == name %}selected{% endif %}>{{ name }}</option>
      {% endfor %}
    </select>
    <label class="check"><input type="checkbox" name="use_tls" value="1" {% if v.use_tls %}checked{% endif %}> STARTTLS / SSL erzwingen</label>
    <div class="actions">
      <button type="submit" name="action" value="preview">Vorschau</button>
      <button type="submit" name="action" value="send" class="primary">Senden</button>
    </div>
  </form>
  {% if preview %}
  <div class="preview">
    <h2>Vorschau</h2>
    <div class="mailhead">
      <div><span class="k">Von</span>{{ preview.from_name }} &lt;{{ preview.from_email }}&gt;</div>
      <div><span class="k">An</span>{{ preview.target }}</div>
      <div><span class="k">Betreff</span>{{ preview.subject }}</div>
    </div>
    <div class="tabs">
      <button type="button" class="tab active" data-pane="rendered" onclick="showPane('rendered')">Gerendert</button>
      <button type="button" class="tab" data-pane="source" onclick="showPane('source')">HTML-Quelle</button>
    </div>
    <div id="rendered" class="pane">
      <iframe title="Gerenderte Vorschau" sandbox srcdoc="{{ preview.html }}"></iframe>
    </div>
    <pre id="source" class="pane source" hidden>{{ preview.source }}</pre>
    <div class="note">Gezeigt wird der Template-Body. Beim Senden hängt MailSpoof den Disclaimer an.</div>
  </div>
  {% endif %}
</div>
</div>
<script>
function showPane(id) {
  document.getElementById('rendered').hidden = id !== 'rendered';
  document.getElementById('source').hidden = id !== 'source';
  var tabs = document.querySelectorAll('.tab');
  for (var i = 0; i < tabs.length; i++) {
    tabs[i].classList.toggle('active', tabs[i].getAttribute('data-pane') === id);
  }
}
</script>
</body>
</html>
"""

DEFAULTS = {
    "from_email": "",
    "from_name": "",
    "subject": "",
    "body": "",
    "target": "",
    "smtp_host": "localhost",
    "smtp_port": "25",
    "smtp_user": "",
    "smtp_pass": "",
    "profile": "",
    "use_tls": False,
    "auto_mx": True,
}


def _make_preview(v: dict) -> dict:
    body = v["body"]
    html = body if "<html" in body.lower() else "<pre>" + str(escape(body)) + "</pre>"
    return {
        "from_name": v["from_name"],
        "from_email": v["from_email"],
        "target": v["target"],
        "subject": v["subject"],
        "html": html,
        "source": body,
    }


@app.route("/", methods=["GET", "POST"])
def index():
    scenarios = config.scenarios()
    profiles = config.data.get("smtp_profiles", {})
    template = request.form.get("template", "custom")
    is_load = request.form.get("load") == "1"
    is_mx = request.form.get("mx") == "1"
    action = request.form.get("action", "")
    message = ""
    message_ok = False
    preview = None

    v = dict(DEFAULTS)
    if request.method == "POST":
        for key in DEFAULTS:
            if key not in ("use_tls", "auto_mx") and key in request.form:
                v[key] = request.form.get(key, "")
        v["use_tls"] = "use_tls" in request.form
        v["auto_mx"] = "auto_mx" in request.form

    if is_load and template != "custom":
        scenario = next((s for s in scenarios if str(s.id) == str(template)), None)
        if scenario:
            v["from_email"] = scenario.from_email
            v["from_name"] = scenario.from_name
            v["subject"] = scenario.subject
            v["body"] = scenario.body

    if is_mx:
        if not v["target"]:
            message = "Bitte zuerst eine Ziel-Email eingeben."
        else:
            mx = resolve_mx(v["target"])
            if mx:
                v["smtp_host"] = mx
                v["smtp_port"] = "25"
                message = f"MX für {v['target'].split('@')[-1]}: {mx}:25"
                message_ok = True
            else:
                message = f"Keine MX-/A-Adresse für {v['target'].split('@')[-1]} gefunden."

    smtp_host = v["smtp_host"] or "localhost"
    try:
        smtp_port = int(v["smtp_port"] or 25)
    except ValueError:
        smtp_port = 25
    smtp_user = v["smtp_user"]
    smtp_pass = v["smtp_pass"]
    use_tls = bool(v["use_tls"])
    if v["auto_mx"] and not v["profile"] and v["target"]:
        mx = resolve_mx(v["target"])
        if mx:
            smtp_host = mx
            smtp_port = 25
    if v["profile"] in profiles:
        profile = profiles[v["profile"]]
        smtp_host = profile.get("host", smtp_host)
        smtp_port = int(profile.get("port", smtp_port))
        smtp_user = profile.get("user", smtp_user)
        smtp_pass = profile.get("pass", smtp_pass)
        use_tls = bool(profile.get("use_tls", use_tls))

    if action == "preview":
        preview = _make_preview(v)
    elif action == "send":
        if not all(v[k] for k in ("from_email", "from_name", "subject", "body", "target")):
            message = "Bitte Absender, Betreff, Body und Ziel ausfüllen."
        else:
            try:
                ok = run_custom(
                    v["from_email"], v["from_name"], v["subject"], v["body"], v["target"],
                    smtp_host, smtp_port, config,
                    smtp_user=smtp_user, smtp_pass=smtp_pass, use_tls=use_tls,
                )
                message = f"Gesendet über {smtp_host}:{smtp_port}" if ok else "Versand fehlgeschlagen - Details im Server-Log."
                message_ok = ok
            except Exception as exc:
                message = f"Fehler: {exc}"
            preview = _make_preview(v)

    return render_template_string(
        HTML,
        scenarios=scenarios,
        profiles=profiles,
        template=template,
        v=v,
        message=message,
        message_ok=message_ok,
        preview=preview,
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
