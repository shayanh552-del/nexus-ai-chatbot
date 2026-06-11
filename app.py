import customtkinter as ctk
import requests

# ---------------- APP SETTINGS ----------------

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ---------------- MAIN WINDOW ----------------

app = ctk.CTk()
app.geometry("800x600")
app.title("AI Chatbot")

# ---------------- CHAT DISPLAY ----------------

chat_frame = ctk.CTkTextbox(
    app,
    width=760,
    height=450,
    font=("Arial", 16)
)

chat_frame.pack(pady=20)

# ---------------- USER INPUT ----------------

user_input = ctk.CTkEntry(
    app,
    width=600,
    height=40,
    font=("Arial", 16),
    placeholder_text="Type your message..."
)

user_input.pack(side="left", padx=20, pady=10)

# ---------------- SEND MESSAGE FUNCTION ----------------

def send_message():

    message = user_input.get()

    if not message.strip():
        return

    # Show user message
    chat_frame.insert("end", f"\nYou: {message}\n")

    try:
        # Send request to FastAPI backend
        response = requests.post(
            "http://127.0.0.1:8000/chat",
            json={"message": message}
        )

        data = response.json()

        # Extract response
        ai_reply = data.get("summary", "No response")

        # Show AI response
        chat_frame.insert("end", f"\nAI: {ai_reply}\n")

    except Exception as e:
        chat_frame.insert("end", f"\nError: {e}\n")

    # Clear input box
    user_input.delete(0, "end")

# ---------------- SEND BUTTON ----------------

send_button = ctk.CTkButton(
    app,
    text="Send",
    command=send_message,
    width=120,
    height=40
)

send_button.pack(side="right", padx=20)

# ---------------- RUN APP ----------------

app.mainloop()