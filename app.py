from flask import Flask, request, jsonify, render_template
import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Configure Gemini
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Home route for chatbot
@app.route("/")
def home():
    return render_template("chatbot.html")

# Chat API
@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json["message"].strip()

    # --- Custom short replies ---
    if user_message.lower() in ["hi", "hello", "hey"]:
        return jsonify({"reply": "Hello!,how can I help you ?"})
    if "how are you" in user_message.lower():
        return jsonify({"reply": "I’m doing great! Thanks for asking  How are you?"})

    # --- Step 1: Check if question is yoga-related ---
    classifier = genai.GenerativeModel("gemini-1.5-flash")
    check_prompt = f"""
    You are a classifier. Check if the following user question is about **yoga, meditation, health, breathing exercises, or asanas**.
    If it IS about yoga/health -> Answer "YES".
    If it is NOT related to yoga/health (like random things: dancing, boyfriend, mad etc.) -> Answer "NO".

    Question: {user_message}
    """
    check_response = classifier.generate_content(check_prompt).text.strip().lower()

    if "no" in check_response:
        return jsonify({"reply": " Sorry, this is not related to yoga. I cannot answer this."})

    # --- Step 2: If yoga related, generate structured response ---
    system_prompt = """
    You are a Yoga Assistant. Always answer in this clean numbered format with clear line breaks:

    1. Information: <give explanation clearly>
    2. Benefits: <list benefits>
    3. Problems Solved: <explain problems solved>
    4. Health Tips: <give practical yoga/health tips>
    5. YouTube Videos: <provide a YouTube search link like https://www.youtube.com/results?search_query=<asana name>>

    Make sure each point starts on a new line.
    Do not use **bold** or Markdown.
    Just plain text with numbers and titles.
    """

    response = classifier.generate_content(system_prompt + "\nUser: " + user_message)

    return jsonify({"reply": response.text})

if __name__ == "__main__":
    app.run(debug=True)



