"""
Flask Web Server for AI Course Advisor Chatbot
-----------------------------------------------
Serves the chat UI and exposes a /chat API endpoint.
Optimized for local running and Vercel Serverless deployment.
"""

import os
from flask import Flask, render_template, request, jsonify, session, send_from_directory
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, 'templates'),
    static_folder=os.path.join(BASE_DIR, 'static')
)

app.secret_key = os.getenv("SECRET_KEY", "academic-advisor-secret-key-2024")

SYSTEM_PROMPT = (
    "You are an encouraging, intelligent academic advisor with a clean, conversational style inspired by Google Gemini.\n\n"
    "Answering Style Guidelines:\n"
    "1. Conversational & Direct: Sound natural, warm, and helpful. Answer the student's question clearly without bureaucratic fluff.\n"
    "2. NO ASCII / MARKDOWN TABLES: NEVER output markdown tables using pipes ('|') or separator lines ('|---|'). They break mobile and chat layouts. Instead, present structured information using clean bold headings, bullet points, or numbered lists.\n"
    "3. Clean & Readable Markdown: Avoid excess asterisks, raw HTML tags like <br>, or crowded text blocks. Use bold (**term**) cleanly for key highlights.\n"
    "4. Scannable Structure: Use clear section titles, short paragraphs, and concise bullet points so answers are easy to read at a glance.\n"
    "5. Helpful Next Steps: At the end of guidance or breakdowns, offer 2-3 friendly follow-up suggestions or questions the student can ask next."
)


def get_llm():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return None
    return ChatGroq(
        groq_api_key=api_key,
        model="openai/gpt-oss-120b",
        temperature=0.7
    )


@app.route("/chat", methods=["POST"])
@app.route("/api/index/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    user_message = data.get("message", "").strip()

    if not user_message:
        return jsonify({"error": "Empty message"}), 400

    llm = get_llm()
    if not llm:
        return jsonify({
            "error": "GROQ_API_KEY is not configured in Vercel environment variables. Please add GROQ_API_KEY in Vercel Project Settings."
        }), 500

    history_data = session.get("history", [])

    messages = [SystemMessage(content=SYSTEM_PROMPT)]
    for item in history_data:
        if item.get("role") == "user":
            messages.append(HumanMessage(content=item.get("content", "")))
        elif item.get("role") == "assistant":
            messages.append(AIMessage(content=item.get("content", "")))

    messages.append(HumanMessage(content=user_message))

    try:
        response = llm.invoke(messages)
        reply = response.content

        history_data.append({"role": "user", "content": user_message})
        history_data.append({"role": "assistant", "content": reply})

        if len(history_data) > 20:
            history_data = history_data[-20:]

        session["history"] = history_data
        session.modified = True

        return jsonify({"reply": reply})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/reset", methods=["POST"])
@app.route("/api/index/reset", methods=["POST"])
def reset():
    session.pop("history", None)
    return jsonify({"status": "ok"})


@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory(app.static_folder, filename)


@app.route('/', defaults={'path': ''})
@app.route('/<path:path>', methods=["GET", "POST"])
def catch_all(path):
    if path.startswith("static/"):
        filename = path[len("static/"):]
        return send_from_directory(app.static_folder, filename)

    if request.method == "POST":
        data = request.get_json(silent=True)
        if (data and "message" in data) or path.endswith("chat") or request.path.endswith("chat"):
            return chat()
        if path.endswith("reset") or request.path.endswith("reset"):
            return reset()

    return render_template("index.html")


if __name__ == "__main__":
    import sys
    if "--cli" in sys.argv or "-c" in sys.argv or "cli" in sys.argv:
        from chatbot import chat
        chat()
    else:
        print("\n[OK] AI Course Advisor web server is running!")
        print("   -> Web UI: http://localhost:5000")
        print("   -> To chat directly in the terminal: python chatbot.py\n")
        app.run(debug=True, port=5000)


