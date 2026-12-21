"""
chatbot.py
==========
Production-ready, multi-intent, rule-based terminal chatbot ("PyBot").

Concepts used
-------------
* Text normalization : lower-casing, punctuation stripping, whitespace cleanup
* Intent detection   : keyword scoring over a dictionary of intents
* Functional maps    : intent -> handler function (dictionary dispatch)
* Nested menu trees  : main menu -> sub menus -> sub-sub menus (state machine)
* Session state      : user name, current menu, history, fallback counter
* Graceful fallback  : escalating help messages instead of crashing

Run:
    python chatbot.py          # interactive chat
    python chatbot.py --demo   # scripted demo conversation
"""

import re
import sys
from datetime import datetime

BOT_NAME = "PyBot"

# ----------------------------------------------------------------------------
# 1. Text normalization
# ----------------------------------------------------------------------------

def normalize(text: str) -> str:
    """Lower-case, remove punctuation and collapse extra spaces."""
    text = text.lower().strip()
    text = text.replace("'", "")                  # "i'm" -> "im"
    text = re.sub(r"[^a-z0-9\s]", " ", text)      # strip special characters
    return re.sub(r"\s+", " ", text).strip()      # collapse whitespace


# ----------------------------------------------------------------------------
# 2. Intent keywords (used for free-text conversation)
# ----------------------------------------------------------------------------

INTENT_KEYWORDS = {
    "greeting": {"hi", "hello", "hey", "salam", "assalamualaikum", "hola", "morning", "evening"},
    "how_are_you": {"how are you", "how r u", "whats up", "how do you do"},
    "thanks": {"thanks", "thank", "thx", "shukriya", "appreciate"},
    "bye": {"bye", "goodbye", "exit", "quit", "see you", "allah hafiz"},
    "time": {"time", "clock"},
    "date": {"date", "today", "day"},
    "bot_identity": {"who are you", "your name", "what are you", "are you a bot"},
    "my_name": {"my name", "who am i", "do you know me"},
    "capabilities": {"what can you do", "can you help", "your features", "abilities"},
    "joke": {"joke", "funny", "laugh"},
}

# Words that jump straight into a menu from anywhere
MENU_SHORTCUTS = {
    "python": "python",
    "internship": "internship",
    "support": "support",
    "error": "errors",
    "errors": "errors",
}

NOT_NAMES = {"fine", "good", "ok", "okay", "great", "well", "happy", "sad",
             "tired", "bored", "here", "ready", "back", "learning", "new"}

JOKES = [
    "Why do Python programmers prefer dark mode? Because light attracts bugs!",
    "A SQL query walks into a bar, sees two tables and asks: 'Can I join you?'",
    "There are 10 types of people: those who understand binary and those who don't.",
]

# ----------------------------------------------------------------------------
# 3. Nested menu tree
#    Each option is one of:
#       ("goto", menu_name)   -> open another menu
#       ("say",  text)        -> show an answer, stay in this menu
# ----------------------------------------------------------------------------

MENUS = {
    "main": {
        "title": "MAIN MENU",
        "parent": None,
        "options": {
            "1": ("Python help", ("goto", "python")),
            "2": ("Internship info", ("goto", "internship")),
            "3": ("Tech support", ("goto", "support")),
        },
    },
    "python": {
        "title": "PYTHON HELP",
        "parent": "main",
        "options": {
            "1": ("Python basics", ("say",
                  "Python basics: variables store data (x = 5), functions are defined with "
                  "'def', and indentation (4 spaces) defines code blocks. Lists, dicts, "
                  "loops and if/elif/else are the core building blocks.")),
            "2": ("Common errors", ("goto", "errors")),
            "3": ("Learning tips", ("say",
                  "Tips: practise daily, build small projects, read error messages "
                  "carefully, use the official docs, and keep your code on GitHub.")),
        },
    },
    "errors": {
        "title": "COMMON PYTHON ERRORS",
        "parent": "python",
        "options": {
            "1": ("SyntaxError", ("say",
                  "SyntaxError: Python cannot parse your code. Check for a missing colon "
                  "(:), unclosed bracket or quote, or a typo in a keyword.")),
            "2": ("NameError", ("say",
                  "NameError: you used a variable or function that does not exist yet. "
                  "Check spelling and make sure it is defined before use.")),
            "3": ("IndentationError", ("say",
                  "IndentationError: inconsistent spaces. Use 4 spaces per level and never "
                  "mix tabs with spaces.")),
            "4": ("ModuleNotFoundError", ("say",
                  "ModuleNotFoundError: the library is not installed. Run "
                  "'pip install <package>' in your terminal.")),
        },
    },
    "internship": {
        "title": "INTERNSHIP INFO",
        "parent": "main",
        "options": {
            "1": ("Task overview", ("say",
                  "The Python internship has 4 tasks: (1) LinkedIn announcement, "
                  "(2) Fibonacci module, (3) file organizer with regex and CSV, "
                  "(4) this rule-based chatbot.")),
            "2": ("Tips for success", ("say",
                  "Stay consistent, comment your code, test with edge cases, take "
                  "screenshots of your output, and push everything to GitHub.")),
            "3": ("Submission help", ("say",
                  "Upload your code and output screenshots to a public GitHub repository, "
                  "then share the repository link the way the Progree team instructs.")),
        },
    },
    "support": {
        "title": "TECH SUPPORT",
        "parent": "main",
        "options": {
            "1": ("'python' not recognized", ("say",
                  "Try 'py' instead of 'python'. If that fails, reinstall Python and tick "
                  "'Add Python to PATH' during setup.")),
            "2": ("'No such file or directory'", ("say",
                  "You are in the wrong folder. Use 'cd' to move into the folder that "
                  "contains your script, then run it again.")),
            "3": ("pip install problems", ("say",
                  "Try 'python -m pip install <package>'. Check your internet connection "
                  "and make sure the package name is spelled correctly.")),
        },
    },
}


# ----------------------------------------------------------------------------
# 4. The chatbot
# ----------------------------------------------------------------------------

class ChatBot:
    def __init__(self):
        # --- session state ---
        self.user_name = None
        self.state = "main"          # current menu
        self.running = True
        self.fallbacks = 0           # consecutive unknown inputs
        self.history = []            # (user_text, intent)

        # --- functional dictionary map: intent -> handler ---
        self.handlers = {
            "greeting": self.h_greeting,
            "how_are_you": self.h_how_are_you,
            "thanks": self.h_thanks,
            "bye": self.h_bye,
            "time": self.h_time,
            "date": self.h_date,
            "bot_identity": self.h_identity,
            "my_name": self.h_my_name,
            "capabilities": self.h_capabilities,
            "joke": self.h_joke,
        }

    # ---------------- menu helpers ----------------
    def render_menu(self, name=None) -> str:
        menu = MENUS[name or self.state]
        lines = [f"--- {menu['title']} ---"]
        for key, (label, _action) in menu["options"].items():
            lines.append(f"  {key}) {label}")
        lines.append("  0) " + ("Exit menu" if menu["parent"] is None else "Back"))
        lines.append("Type a number, or just chat with me.")
        return "\n".join(lines)

    def handle_menu_choice(self, text: str):
        """Return a reply if `text` selects an option of the current menu, else None."""
        menu = MENUS[self.state]

        if text in {"0", "back"}:
            if menu["parent"] is None:
                return "You're already at the main menu. Type 'bye' to exit."
            self.state = menu["parent"]
            return self.render_menu()

        if text in menu["options"]:
            _label, (kind, payload) = menu["options"][text]
            if kind == "goto":
                self.state = payload
                return self.render_menu()
            return payload + "\n\n(Type 0 to go back, or pick another number.)"
        return None

    # ---------------- intent detection ----------------
    def detect_intent(self, text: str):
        """Score every intent by keyword hits and return the best one."""
        tokens = set(text.split())
        best_intent, best_score = None, 0
        for intent, keywords in INTENT_KEYWORDS.items():
            score = 0
            for kw in keywords:
                if " " in kw:
                    score += 2 if kw in text else 0      # phrases weigh more
                elif kw in tokens:
                    score += 1
            if score > best_score:
                best_intent, best_score = intent, score
        return best_intent

    def extract_name(self, text: str):
        match = re.search(r"\b(?:my name is|call me|i am|im)\s+([a-z]+)", text)
        if match and match.group(1) not in NOT_NAMES:
            return match.group(1).title()
        return None

    # ---------------- handlers ----------------
    def h_greeting(self):
        who = f", {self.user_name}" if self.user_name else ""
        return f"Hello{who}! I'm {BOT_NAME}. Type 'menu' to see what I can help with."

    def h_how_are_you(self):
        return "I'm running smoothly, thanks for asking! How can I help you today?"

    def h_thanks(self):
        return "You're welcome! Anything else I can help with?"

    def h_bye(self):
        self.running = False
        who = f", {self.user_name}" if self.user_name else ""
        return f"Goodbye{who}! Happy coding."

    def h_time(self):
        return "The current time is " + datetime.now().strftime("%I:%M %p") + "."

    def h_date(self):
        return "Today is " + datetime.now().strftime("%A, %d %B %Y") + "."

    def h_identity(self):
        return (f"I'm {BOT_NAME}, a rule-based chatbot built in Python for the "
                "Progree internship. I can guide you through Python help, "
                "internship info and tech support.")

    def h_my_name(self):
        if self.user_name:
            return f"Your name is {self.user_name}."
        return "I don't know your name yet. Tell me with: 'my name is ...'."

    def h_capabilities(self):
        return ("I can answer Python questions, explain common errors, share internship "
                "tips and fix common setup problems. Type 'menu' to explore.")

    def h_joke(self):
        return JOKES[len(self.history) % len(JOKES)]

    # ---------------- main entry point ----------------
    def respond(self, raw: str) -> str:
        text = normalize(raw)

        # Empty input
        if not text:
            return "I didn't catch that. Please type something, or 'menu' for options."

        # Global commands
        if text in {"menu", "help", "options"}:
            self.state = "main"
            self.fallbacks = 0
            self.history.append((text, "menu"))
            return self.render_menu()

        if text in {"reset", "restart", "start over"}:
            self.__init__()
            return "Session reset. Hello again! Type 'menu' to begin."

        # Learn the user's name
        name = self.extract_name(text)
        if name:
            self.user_name = name
            self.fallbacks = 0
            self.history.append((text, "set_name"))
            return f"Nice to meet you, {name}! Type 'menu' to see how I can help."

        # Menu navigation (numbers / back) for the current state
        reply = self.handle_menu_choice(text)
        if reply:
            self.fallbacks = 0
            self.history.append((text, f"menu:{self.state}"))
            return reply

        # Menu shortcuts: typing 'python' opens the Python help menu
        for word, target in MENU_SHORTCUTS.items():
            if word in text.split():
                self.state = target
                self.fallbacks = 0
                self.history.append((text, f"shortcut:{target}"))
                return self.render_menu()

        # Intent detection -> dictionary dispatch
        intent = self.detect_intent(text)
        if intent:
            self.fallbacks = 0
            self.history.append((text, intent))
            return self.handlers[intent]()

        # Fallback with escalation
        self.fallbacks += 1
        self.history.append((text, "fallback"))
        if self.fallbacks == 1:
            return "Sorry, I didn't understand that. Could you rephrase it?"
        if self.fallbacks == 2:
            return ("I'm still not sure what you mean. Try keywords like 'python', "
                    "'internship' or 'support', or type 'menu'.")
        return "Let me help you: \n" + self.render_menu("main")


# ----------------------------------------------------------------------------
# 5. Terminal loop
# ----------------------------------------------------------------------------

def run_chat():
    bot = ChatBot()
    print("=" * 54)
    print(f"  {BOT_NAME} - Rule-Based Chatbot  (type 'bye' to exit)")
    print("=" * 54)
    print(f"{BOT_NAME}: Hi! I'm {BOT_NAME}. What's your name? (or type 'menu')")

    while bot.running:
        try:
            user_input = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print(f"\n{BOT_NAME}: Goodbye! Happy coding.")
            break
        print(f"{BOT_NAME}: {bot.respond(user_input)}\n")


def run_demo():
    """Scripted conversation that shows every major feature."""
    script = [
        "Hello!!!", "   ", "My name is falak", "what is my name?",
        "menu", "1", "2", "3", "0", "0", "2", "3", "asdfgh", "blah blah",
        "what's the time??", "tell me a joke", "thanks!", "BYE",
    ]
    bot = ChatBot()
    for line in script:
        print(f"You: {line!r}")
        print(f"{BOT_NAME}: {bot.respond(line)}\n")
        if not bot.running:
            break


if __name__ == "__main__":
    run_demo() if "--demo" in sys.argv else run_chat()
