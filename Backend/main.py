import os
import subprocess
import datetime
import threading
import webbrowser
import speech_recognition as sr
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from openai import OpenAI

# 🧩 Base setup
BASE_DIR = r"C:\Users\hk249\OneDrive\Desktop\desgin\AI_voice"
app = Flask(__name__, template_folder=os.path.join(BASE_DIR, "Frontend"),
            static_folder=os.path.join(BASE_DIR, "Frontend"))
CORS(app)

# 🧠 AI name and OpenAI key
AI_NAME = "hira"
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY", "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"))

# 🏠 Home route
@app.route("/")
def home():
    return render_template("index.html")


def perform_system_action(command: str):
    command = command.lower()

    if "shutdown" in command or "shut down" in command:
        os.system("shutdown /s /t 0")
        return "Shutting down your computer..."

    elif "restart" in command or "reboot" in command:
        os.system("shutdown /r /t 0")
        return "Restarting your computer..."

    elif "lock" in command or "lock screen" in command:
        os.system("rundll32.exe user32.dll,LockWorkStation")
        return "Locking your computer screen..."

    else:
        return None 

def open_application(app_name: str):
    try:
        app_name = app_name.lower()

        if "chrome" in app_name or "google" in app_name:
            subprocess.Popen("start chrome", shell=True)
            return "Opening Google Chrome..."

        elif "whatsapp" in app_name:
            subprocess.Popen("start whatsapp", shell=True)
            return "Opening WhatsApp..."

        elif "notepad" in app_name:
            subprocess.Popen("notepad", shell=True)
            return "Opening Notepad..."

        elif "explorer" in app_name or "files" in app_name:
            subprocess.Popen("explorer", shell=True)
            return "Opening File Explorer..."

        elif "youtube" in app_name:
            subprocess.Popen("start chrome https://www.youtube.com", shell=True)
            return "Opening YouTube..."

        elif "song" in app_name:
            query = app_name.replace("song", "").strip()
            youtube_search_url = f'https://www.youtube.com/results?search_query={query.replace(" ", "+")}'
            subprocess.Popen(f'start chrome "{youtube_search_url}"', shell=True)
            return f"🎵 Searching '{query}' on YouTube..."

        else:
            return f"Sorry, I don't know how to open {app_name}."

    except Exception as e:
        return f"Error while opening {app_name}: {str(e)}"


# ⏰ Date/Time
def get_datetime(query: str):
    now = datetime.datetime.now()
    if "time" in query:
        return "The current time is " + now.strftime("%I:%M %p")
    elif "date" in query:
        return "Today's date is " + now.strftime("%A, %d %B %Y")
    else:
        return None


# 💬 Main Chat Route
@app.route("/chat", methods=["POST"])
def chat():
    data = request.json or {}
    user_text = data.get("message", "").lower().strip()
    if not user_text:
        return jsonify({"success": False, "error": "No message provided"}), 400

    # System command handling
    sys_reply = perform_system_action(user_text)
    if sys_reply:
        return jsonify({"success": True, "reply": sys_reply})

    # Handle date/time
    dt_response = get_datetime(user_text)
    if dt_response:
        return jsonify({"success": True, "reply": dt_response})

    # Handle open/play
    if user_text.startswith("open") or user_text.startswith("play"):
        app_name = user_text.replace("open", "").replace("play", "").strip()
        reply = open_application(app_name)
        return jsonify({"success": True, "reply": reply})

    # Fallback: ChatGPT response
    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": f"You are {AI_NAME.capitalize()}, a helpful AI assistant."},
                {"role": "user", "content": user_text}
            ],
            max_tokens=200,
            temperature=0.7
        )
        assistant_text = resp.choices[0].message.content.strip()
        return jsonify({"success": True, "reply": assistant_text})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# 🎤 Voice Recognition (Local)
def process_voice_commands():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("🎙 Listening for commands...")
        audio = r.listen(source)
        try:
            text = r.recognize_google(audio)
            print(f"🗣 You said: {text}")

            # Multiple command handling (split by 'and' or 'aur')
            commands = text.replace(" and ", "|").replace(" aur ", "|").split("|")

            for cmd in commands:
                cmd = cmd.strip().lower()

                # First check for system actions
                sys_action = perform_system_action(cmd)
                if sys_action:
                    print(sys_action)
                    return

                # Then app opening
                if "open" in cmd or "play" in cmd:
                    app_name = cmd.replace("open", "").replace("play", "").strip()
                    print(open_application(app_name))
                    return

                # Otherwise, show chat reply
                print("🤖", cmd)

        except Exception as e:
            print("❌ Error:", e)


# 🌐 Auto-open browser
def open_browser():
    webbrowser.open_new("http://127.0.0.1:5000/")


if __name__ == "__main__":
    threading.Timer(2, open_browser).start()
    print("🚀 Flask AI Voice Assistant Running...")
    app.run(port=5000, debug=True)

    # Optional: Uncomment to test voice control directly
    # process_voice_commands()
