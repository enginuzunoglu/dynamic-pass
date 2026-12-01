# 🔒 DynamicPass - Auto-Rotating Graphical Password System

> **A authentication concept where users never need to change their master password.**

---

## 💡 What is DynamicPass?

**DynamicPass** is an experimental authentication concept designed to solve the friction of traditional static passwords and frequent password rotation policies.

Instead of remembering complex text strings that must be changed periodically, users choose a **fixed sequence of graphical icons** (e.g., *Microphone ➔ Key ➔ Egg ➔ Chef*). 

During each login session, the system automatically assigns **dynamic single-character tokens** to every icon. These tokens dynamically refresh every 120 seconds. The user simply types the dynamic tokens corresponding to their master icon sequence.

---

## 🚀 Key Features

* 🔄 **Auto-Rotating Passwords:** Users never need to manually change their password. The master password remains an intuitive sequence of icons, while the typed credentials change dynamically.
* 🛡️ **Keylogger & Shoulder Surfing Protection:** Keystrokes typed on the keyboard change every 120 seconds. Intercepted keystrokes become useless almost immediately.
* 🪤 **Security Trap / Duress Step (Canary Feature):** Users configure a 5th "Trap Item" during registration. If an intruder attempts forced entry and includes the trap item's token, the system instantly **blocks the account**.
* ⏱️ **Timer-Based Token Expiration:** Tokens auto-refresh every 120 seconds using `QTimer`.
* 💾 **SQLite Integration:** Local lightweight data persistence for user profiles and security flags.

---

## 🛠️ Tech Stack & Prerequisites

* **Language:** Python 3.8+
* **GUI Framework:** PyQt5
* **Database:** SQLite3

---

## ⚙️ How to Run

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/dynamic-pass.git
   cd dynamic-pass
   ```

2. **Install dependencies:**
   ```bash
   pip install PyQt5
   ```

3. **Run the Application:**
   ```bash
   python main.py
   ```

---

## 👨‍💻 Author

Developed by **Engin Uzunoğlu**  
*Proof of concept project exploring graphical & dynamic authentication mechanisms.*

---

## 📜 License

This project is open-source and available under the [MIT License](LICENSE).
