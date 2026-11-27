"""
AI Course Advisor Chatbot (Terminal / CLI Version)
-------------------------------------------------
An interactive terminal chatbot that remembers conversation history.
Uses Groq API via LangChain.
"""

import os
import sys

# Ensure UTF-8 output encoding on Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

# Load environment variables
load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    print("\n[ERROR] GROQ_API_KEY not found!")
    print("Please ensure your .env file has: GROQ_API_KEY=your_key_here\n")
    sys.exit(1)

# Set up the LLM
llm = ChatGroq(
    groq_api_key=api_key,
    model="openai/gpt-oss-120b",
    temperature=0.7
)

# Set up system personality
system_prompt = SystemMessage(
    content=(
        "You are an encouraging, intelligent academic advisor with a clean, conversational style inspired by Google Gemini.\n\n"
        "Answering Style Guidelines:\n"
        "1. Conversational & Direct: Sound natural, warm, and helpful. Answer clearly without bureaucratic fluff.\n"
        "2. NO ASCII / MARKDOWN TABLES: NEVER output markdown tables using pipes ('|') or separator lines ('|---|'). Instead, present structured information using clean bold headings, bullet points, or numbered lists.\n"
        "3. Clean & Readable Markdown: Avoid excess asterisks, raw HTML tags like <br>, or crowded text blocks. Use bold (**term**) cleanly for key highlights.\n"
        "4. Scannable Structure: Use clear section titles, short paragraphs, and concise bullet points so answers are easy to read at a glance.\n"
        "5. Helpful Next Steps: Offer 2-3 friendly follow-up suggestions or questions the student can ask next."
    )
)

chat_history = [system_prompt]


def chat():
    print("\n" + "=" * 55)
    print("   AI Course Advisor Chatbot (Terminal Mode)")
    print("   Type 'quit' or 'exit' (or press Ctrl+C) to exit")
    print("=" * 55 + "\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\nBot: Goodbye! Good luck with your studies!")
            break

        if not user_input:
            continue

        if user_input.lower() in ["quit", "exit", "q"]:
            print("\nBot: Goodbye! Good luck with your studies!")
            break

        chat_history.append(HumanMessage(content=user_input))

        try:
            print("\nBot is thinking...", end="\r", flush=True)
            response = llm.invoke(chat_history)
            reply = response.content
            chat_history.append(AIMessage(content=reply))
            print(f"Bot: {reply}\n")
        except Exception as e:
            print(f"\n[Error communicating with Groq API]: {e}\n")


if __name__ == "__main__":
    chat()
