from flask import Flask, render_template, request, jsonify
import pandas as pd
import os

app = Flask(__name__)

DATASET_PATH = "emails_dataset.csv"

def load_dataset():
    df = pd.read_csv(DATASET_PATH)
    return df

def classify_email(text):
    text = text.lower()
    RULES = {
        "urgent":    ["urgent", "asap", "immediately", "emergency", "critical",
                      "right now", "help now", "respond now", "fix this now",
                      "need response now", "down now", "help immediately"],
        "complaint": ["complaint", "not working", "bad", "issue", "terrible",
                      "broken", "disappointed", "unacceptable", "refund",
                      "damaged", "wrong", "frustrated", "poor", "awful",
                      "horrible", "crashing", "cancel", "worst"],
        "query":     ["price", "cost", "details", "information", "how much",
                      "explain", "what is", "documentation", "api", "features",
                      "subscription", "plan", "how does", "comparison", "difference",
                      "integrate", "onboarding", "policy", "upgrade", "return policy"],
        "greeting":  ["hello", "hi", "hey", "thanks", "thank you",
                      "greetings", "good morning", "good evening", "wonderful",
                      "fantastic", "amazing", "great job", "keep it up"],
    }
    for category, keywords in RULES.items():
        if any(kw in text for kw in keywords):
            return category
    return "general"

def generate_reply(category, sender=""):
    name = sender.split("@")[0].replace(".", " ").title() if sender else "Valued Customer"
    REPLIES = {
        "urgent": f"""Dear {name},

Thank you for reaching out. We completely understand the urgency of your situation and sincerely apologize for the inconvenience caused.

Your case has been flagged as HIGH PRIORITY and escalated to our senior support team immediately. A dedicated specialist will contact you within the next 30 minutes.

We appreciate your patience and assure you that resolving your issue is our top priority right now.

Warm regards,
AgentMail Support Team""",

        "complaint": f"""Dear {name},

We are truly sorry to hear about your experience and sincerely apologize for the inconvenience caused. Your feedback matters greatly to us.

We have logged your complaint and assigned a case ID for tracking. Our team will investigate this issue thoroughly and provide you with a resolution within 24–48 hours.

As a gesture of goodwill, we would also like to offer you a complimentary service credit on your account.

Thank you for bringing this to our attention.

Best regards,
AgentMail Customer Care""",

        "query": f"""Dear {name},

Thank you for your inquiry! We are happy to assist.

Please find the information you requested in the attached document. Our team would also be glad to schedule a personalized demo or call to walk you through the details at your convenience.

If you have any additional questions, feel free to reply to this email and we will get back to you promptly.

Kind regards,
AgentMail Sales Team""",

        "greeting": f"""Dear {name},

Hello and thank you for reaching out to us! It is wonderful to hear from you.

We truly appreciate your kind words and are delighted to have you as part of our community. If there is anything specific we can help you with today or in the future, please do not hesitate to ask.

Wishing you a wonderful day!

Warm regards,
AgentMail Team""",

        "general": f"""Dear {name},

Thank you for contacting us. We have received your message and our team is reviewing it carefully.

We will get back to you with a detailed response within 1–2 business days. In the meantime, if you have any additional information to share, please feel free to reply to this email.

Thank you for your patience.

Best regards,
AgentMail Support"""
    }
    return REPLIES.get(category, REPLIES["general"])

def process_dataset():
    df = load_dataset()
    results = []
    for _, row in df.iterrows():
        full_text = f"{row['subject']} {row['body']}"
        category  = classify_email(full_text)
        reply     = generate_reply(category, sender=str(row.get("sender", "")))
        results.append({
            "id":       int(row["id"]),
            "sender":   row.get("sender", ""),
            "subject":  row["subject"],
            "body":     row["body"],
            "category": category,
            "reply":    reply,
        })
    return results

def get_stats(results):
    counts = {"urgent": 0, "complaint": 0, "query": 0, "greeting": 0, "general": 0}
    for r in results:
        counts[r["category"]] = counts.get(r["category"], 0) + 1
    return counts

@app.route("/")
def home():
    results = process_dataset()
    stats   = get_stats(results)
    return render_template("index.html", results=results, stats=stats, total=len(results))

@app.route("/email/<int:email_id>")
def email_detail(email_id):
    results = process_dataset()
    email   = next((r for r in results if r["id"] == email_id), None)
    if not email:
        return "Email not found", 404
    return render_template("detail.html", email=email)

@app.route("/api/process", methods=["GET"])
def api_process():
    results = process_dataset()
    return jsonify({"total": len(results), "emails": results})

@app.route("/api/classify", methods=["POST"])
def api_classify():
    data    = request.get_json()
    subject = data.get("subject", "")
    body    = data.get("body", "")
    sender  = data.get("sender", "user@example.com")
    full_text = f"{subject} {body}"
    category  = classify_email(full_text)
    reply     = generate_reply(category, sender=sender)
    return jsonify({
        "category": category,
        "reply":    reply,
    })

if __name__ == "__main__":
    app.run(debug=True)
