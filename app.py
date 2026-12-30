import os
import json
import smtplib
from email.message import EmailMessage
from datetime import datetime, date
from flask import Flask, render_template, jsonify, request, send_file
from dotenv import load_dotenv
import os
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors

# Charge les variables depuis le fichier .env
load_dotenv()

app = Flask(__name__)

# Configuration Gmail
SIMULATION_MODE = True
SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
APP_PASSWORD = os.getenv("APP_PASSWORD")

# Paliers en jours (approximatifs pour les mois : 180, 90, 60, 30)
MILESTONES = [
    (180, "6 months"),
    (90, "3 months"),
    (60, "2 months"),
    (30, "1 month"),
    (14, "2 weeks"),
    (7, "7 days"),
    (3, "3 days"),
    (1, "1 day"),
]

# Journal d'audit en mémoire (pour la preuve formelle)
audit_logs = []

# Fichier de rapports
REPORT_FILE = os.path.join(os.path.dirname(__file__), "Report_Reminder_Applications_Lifecycle.pdf")

# Code couleur partagé (Web + PDF)
MILESTONE_COLORS = {
    "6 months": "#FFFFFF",   # Blanc
    "3 months": "#87CEEB",   # Bleu ciel
    "2 months": "#40E0D0",   # Bleu turquoise
    "1 month":  "#2563EB",   # Bleu
    "2 weeks":  "#00FF00",   # Vert
    "7 days":   "#FACC15",   # Jaune
    "3 days":   "#F97316",   # Orange
    "1 day":    "#EF4444",   # Rouge
}

def get_report_filepath():
    """Génère le chemin du rapport avec la date réelle du jour."""
    today_label = datetime.now().strftime("%d_%B_%Y")
    filename = f"Report_Reminder_Applications_Lifecycle_{today_label}.pdf"
    return os.path.join(os.path.dirname(__file__), filename), filename

def load_leanix_mock():
    with open("mock_leanix_data.json", "r", encoding="utf-8") as f:
        return json.load(f)["data"]["allFactSheets"]["edges"]


def send_email(to_email, subject, body, milestone=None):
    """Envoie un e-mail via Gmail SMTP (ou le simule)."""
    if not SIMULATION_MODE:
        if not SENDER_EMAIL or not APP_PASSWORD:
            raise ValueError("SENDER_EMAIL or APP_PASSWORD missing from environment variables files .env")
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = SENDER_EMAIL
        msg["To"] = to_email
        msg.set_content(body)
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SENDER_EMAIL, APP_PASSWORD)
            server.send_message(msg)

    log_entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "to": to_email,
        "subject": subject,
        "body": body,
        "milestone": milestone,
        "color": MILESTONE_COLORS.get(milestone, "#E5E7EB"),
        "mode": "SIMULATED" if SIMULATION_MODE else "SENT"
    }
    audit_logs.insert(0, log_entry)
    return log_entry


def get_milestone_label(days_left):
    for days, label in MILESTONES:
        if days_left == days:
            return label
    return None


@app.route("/")
def index():
    return render_template("reminder_application.html")

@app.route("/en")
def index_en():
    return render_template("reminder_application_en.html")

@app.route("/api/applications")
def get_applications():
    today_str = request.args.get("date", date.today().isoformat())
    ref_date = date.fromisoformat(today_str)

    edges = load_leanix_mock()
    result = []

    for edge in edges:
        node = edge["node"]
        eol_date = date.fromisoformat(node["lifecycle"]["endOfLife"])
        days_left = (eol_date - ref_date).days
        milestone = get_milestone_label(days_left)

        result.append({
            "id": node["id"],
            "name": node["name"],
            "endOfLife": node["lifecycle"]["endOfLife"],
            "daysLeft": days_left,
            "milestone": milestone,
            "productOwner": node["productOwner"],
            "consumers": node["consumers"]
        })
    return jsonify({"applications": result, "logs": audit_logs, "refDate": today_str})


@app.route("/api/run-reminders", methods=["POST"])
def run_reminders():
    data = request.get_json() or {}
    today_str = data.get("date", date.today().isoformat())
    ref_date = date.fromisoformat(today_str)

    edges = load_leanix_mock()
    sent_count = 0

    for edge in edges:
        node = edge["node"]
        eol_date = date.fromisoformat(node["lifecycle"]["endOfLife"])
        days_left = (eol_date - ref_date).days
        timeframe = get_milestone_label(days_left)

        if not timeframe:
            continue

        app_name = node["name"]
        po = node["productOwner"]

        # 1. Mail au Product Owner principal
        po_subject = f"[Action Required] {app_name} End of Lifecycle in {timeframe}"
        po_body = (
            f"Hello,\n\n"
            f"We have noticed that your application {app_name} will end its lifecycle in {timeframe}.\n\n"
            f"Please take action before due date, and contact the product owners that have direct dependencies with your application.\n\n"
            f"Kind Regards,\n\n"
            f"EA Team"
        )
        send_email(po["email"], po_subject, po_body, milestone=timeframe)
        sent_count += 1

        # 2. Mail aux Product Owners des applications dépendantes (CONSUMERS)
        for consumer in node["consumers"]:
            c_po = consumer["productOwner"]
            c_subject = f"[Dependency Alert] {app_name} End of Lifecycle in {timeframe}"
            c_body = (
                f"Hello,\n\n"
                f"We are here to notify you that {app_name} of {po['name']} will end its lifecycle in {timeframe} "
                f"and it might have repercussion over your own application ({consumer['appName']}).\n\n"
                f"Please contact the Product Owner to discuss about it more formally or take action before due date "
                f"if the Product Owner isn't available at the moment.\n\n"
                f"Kind Regards,\n\n"
                f"EA Team"
            )
            send_email(c_po["email"], c_subject, c_body, milestone=timeframe)
            sent_count += 1

    return jsonify({"sent": sent_count, "logs": audit_logs})

@app.route("/api/generate-report", methods=["POST"])
def generate_report():
    if not audit_logs:
        return jsonify({
            "success": False,
            "message": "Sorry, but we couldn't find any reminder at the moment"
        }), 400

    try:
        report_path, report_name = get_report_filepath()
        c = canvas.Canvas(report_path, pagesize=A4)
        width, height = A4
        y = height - 50

        # En-tête
        c.setFont("Helvetica-Bold", 16)
        c.drawString(40, y, "Report - Reminder Applications Lifecycle")
        y -= 18
        c.setFont("Helvetica", 10)
        c.drawString(40, y, f"File: {report_name}  |  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  |  Total: {len(audit_logs)}")
        y -= 28

        for log in audit_logs:
            if y < 130:
                c.showPage()
                y = height - 50

            hex_color = log.get("color", "#E5E7EB")
            c.setFillColor(colors.HexColor(hex_color))
            c.setStrokeColor(colors.HexColor("#9CA3AF"))
            # Barre latérale de couleur sur le bloc
            c.rect(40, y - 55, 8, 65, fill=1, stroke=1)

            c.setFillColor(colors.black)
            c.setFont("Helvetica-Bold", 10)
            c.drawString(56, y, f"[{log['timestamp']}] [{log['mode']}] [{log.get('milestone', '-')}] To: {log['to']}")
            y -= 15

            c.setFont("Helvetica-Oblique", 9.5)
            c.drawString(56, y, f"Subject: {log['subject']}")
            y -= 14

            c.setFont("Helvetica", 8.5)
            for line in log["body"].splitlines():
                if y < 60:
                    c.showPage()
                    y = height - 50
                    c.setFont("Helvetica", 8.5)
                c.drawString(62, y, line[:95])
                y -= 11

            y -= 14
            c.setStrokeColor(colors.HexColor("#E5E7EB"))
            c.line(40, y, width - 40, y)
            y -= 20

        c.save()

        return jsonify({
            "success": True,
            "filename": report_name,
            "message": f"The report file ({report_name}) has been created/updated"
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Failed to generate the report file : {str(e)}"
        }), 500


@app.route("/api/download-report", methods=["GET"])
def download_report():
    report_path, report_name = get_report_filepath()
    if not os.path.exists(report_path):
        return jsonify({
            "success": False,
            "message": "Report file not found. Please generate it first."
        }), 404

    return send_file(
        report_path,
        as_attachment=True,
        download_name=report_name,
        mimetype="application/pdf"
    )



if __name__ == "__main__":
    app.run(debug=True)