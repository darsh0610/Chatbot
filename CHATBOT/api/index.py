import sys
import os

# Add parent directory to sys.path to locate app.py
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app

if __name__ == "__main__":
    print("\n[OK] AI Course Advisor is running from api/index.py!")
    print("   -> Web UI: http://localhost:5000")
    print("   -> To chat directly in the terminal: python chatbot.py\n")
    app.run(debug=True, port=5000)
