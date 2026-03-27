from flask import Flask, render_template, request, jsonify
from transformers import pipeline
import wikipedia
import random

app = Flask(__name__)

# Hugging Face Q&A pipeline
qa_pipeline = pipeline("question-answering", model="distilbert-base-cased-distilled-squad")

def get_context(query):
    """Fetch summary from Wikipedia for dynamic context."""
    try:
        return wikipedia.summary(query, sentences=5)
    except Exception:
        return None

def get_custom_context():
    """Load custom knowledge base from file."""
    try:
        with open("knowledge.txt", "r", encoding="utf-8") as f:
            return f.read()
    except:
        return None

# Memory for personal facts
personal_memory = {}

# Randomized casual responses
casual_responses = {
    "hi": [
        "Hey Bouddhik! Great to see you here in the cosmos.",
        "Hi Bouddhik! Ready to explore the stars?",
        "Greetings Bouddhik! The universe awaits."
    ],
    "hello": [
        "Hello, traveler of the stars!",
        "Hello Bouddhik! How’s your cosmic journey?",
        "Hello! Nebula AI is glowing bright."
    ],
    "hey": [
        "Hey there! Nebula AI is online and glowing.",
        "Hey Bouddhik! I’m tuned into the universe.",
        "Hey! Ready for some cosmic wisdom?"
    ],
    "whats up": [
        "Not much, just orbiting galaxies of knowledge.",
        "Floating through the universe, Bouddhik. What’s up with you?",
        "Exploring cosmic mysteries, as always!"
    ],
    "yo": ["Yo Bouddhik! Ready to explore some cosmic mysteries?"],
    "sup": ["Sup! I’m tuned into the universe’s frequencies."],
    "what is my name": ["Your name is Bouddhik Dutta"]
}

@app.route("/")
def index():
    return render_template("chat.html")

@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json["message"].strip().lower()

    # Teach memory dynamically
    if user_message.startswith("my favorite color is"):
        color = user_message.split("is")[-1].strip()
        personal_memory["favorite_color"] = color
        reply = f"Got it, Bouddhik — your favorite color is {color}."
        return jsonify({"reply": reply})

    if user_message == "what is my favorite color":
        color = personal_memory.get("favorite_color", None)
        if color:
            reply = f"Your favorite color is {color}, Bouddhik."
        else:
            reply = "I don’t know yet — tell me your favorite color!"
        return jsonify({"reply": reply})

    # Handle casual chat
    if user_message in casual_responses:
        reply = random.choice(casual_responses[user_message])
        return jsonify({"reply": reply})

    # Handle vague inputs
    if len(user_message.split()) < 2:
        reply = "Could you ask me a full question so I can give you a detailed answer?"
        return jsonify({"reply": reply})

    # Use custom knowledge base first
    custom_context = get_custom_context()
    if custom_context:
        result = qa_pipeline(question=user_message, context=custom_context)
        answer = result.get("answer", "").strip()
        if answer:
            reply = f"{answer}. That’s one detail from your personal knowledge base."
            return jsonify({"reply": reply})

    # Otherwise, fallback to Wikipedia
    context = get_context(user_message)
    if not context:
        reply = "I couldn’t find much on that topic, but I’m always learning!"
        return jsonify({"reply": reply})

    result = qa_pipeline(question=user_message, context=context)
    answer = result.get("answer", "").strip()

    if not answer:
        reply = f"I couldn’t extract a clear answer, but here’s what I know: {context}"
    else:
        reply = f"{answer}. That’s one important detail about {user_message}."

    return jsonify({"reply": reply})

if __name__ == "__main__":
    app.run(debug=True)