import sys
import sqlite3
import random
import os

import PyQt5.QtWidgets
from PyQt5.QtGui import QPixmap, QFont, QStandardItemModel
from PyQt5.QtCore import QTimer, Qt


# --- Database Initialization ---
def init_db():
    conn = sqlite3.connect("veriler.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            first_name TEXT,
            last_name TEXT,
            username TEXT PRIMARY KEY,
            password_sequence TEXT,
            is_blocked INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()


# --- Available 8 Items Pool ---
ITEMS_POOL = [
    ("A1", "A1-Microphone", "1.png"),
    ("A2", "A2-Key", "2.png"),
    ("A3", "A3-Scale", "3.png"),
    ("A4", "A4-Egg", "4.png"),
    ("A5", "A5-Chef", "5.png"),
    ("A6", "A6-Factory", "6.png"),
    ("A7", "A7-Snake", "7.png"),
    ("A8", "A8-Bag", "8.png"),
]


class LoginWindow(PyQt5.QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        init_db()

        self.sayac_say = 120
        self.saniye_baslangic = False
        self.current_tokens = {}  # {item_index (1-8): token_char}
        self.timer = None

        self.token_labels = []
        self.image_labels = []

        self.v_box_top = None
        self.h_box_row1 = None
        self.h_box_row2 = None

        self.label_timer = None
        self.btn_generate = None

        self.label_username = None
        self.label_password = None
        self.input_username = None
        self.input_password = None

        self.btn_login = None
        self.btn_register = None
        self.label_status = None
        self.label_footer = None
        self.register_window = None

        self.init_ui()
        self.showMaximized()

    def init_ui(self):
        self.setWindowTitle("DynamicPass - Auto-Rotating Graphical Password System")

        # --- Header Banner / Concept Info ---
        header_box = PyQt5.QtWidgets.QVBoxLayout()

        title_lbl = PyQt5.QtWidgets.QLabel("🔒 DynamicPass System (No Password Changes Required)")
        title_lbl.setFont(QFont("Arial", 16, QFont.Bold))
        title_lbl.setAlignment(Qt.AlignCenter)
        title_lbl.setStyleSheet("color: #1a5276;")

        desc_lbl = PyQt5.QtWidgets.QLabel(
            "Welcome! You never need to change your password again.\n"
            "Your master password is a sequence of icons. The characters assigned to each icon change automatically "
            "every 120 seconds, protecting you against Keyloggers and Shoulder Surfing."
        )
        desc_lbl.setFont(QFont("Arial", 10))
        desc_lbl.setAlignment(Qt.AlignCenter)
        desc_lbl.setStyleSheet("color: #34495e; background-color: #ebf5fb; padding: 8px; border-radius: 6px;")

        header_box.addWidget(title_lbl)
        header_box.addWidget(desc_lbl)

        # --- Top Section: 8 Cards Grid (4x2) ---
        self.v_box_top = PyQt5.QtWidgets.QVBoxLayout()
        self.h_box_row1 = PyQt5.QtWidgets.QHBoxLayout()
        self.h_box_row2 = PyQt5.QtWidgets.QHBoxLayout()

        for index, (code, title, img_name) in enumerate(ITEMS_POOL, start=1):
            card_vbox = PyQt5.QtWidgets.QVBoxLayout()

            # Dynamic Token Display Label (1 character)
            token_label = PyQt5.QtWidgets.QLabel("-")
            token_label.setFont(QFont("Arial", 18, QFont.Bold))
            token_label.setAlignment(Qt.AlignCenter)
            token_label.setStyleSheet("background-color: #ffff7f; border: 1px solid #ccc; padding: 4px; border-radius: 4px;")
            self.token_labels.append(token_label)

            # Info Layout (Code + Image)
            info_hbox = PyQt5.QtWidgets.QHBoxLayout()

            code_label = PyQt5.QtWidgets.QLabel(code)
            code_label.setFont(QFont("Arial", 14, QFont.Bold))

            img_label = PyQt5.QtWidgets.QLabel()
            img_path = os.path.join("resimler", img_name)
            if os.path.exists(img_path):
                img_label.setPixmap(QPixmap(img_path).scaled(60, 60, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            else:
                img_label.setText("[Img]")

            info_hbox.addWidget(code_label)
            info_hbox.addWidget(img_label)

            card_vbox.addWidget(token_label)
            card_vbox.addLayout(info_hbox)

            if index <= 4:
                self.h_box_row1.addLayout(card_vbox)
            else:
                self.h_box_row2.addLayout(card_vbox)

        self.v_box_top.addLayout(self.h_box_row1)
        self.v_box_top.addLayout(self.h_box_row2)

        # --- Center Section: Timer & Controls ---
        self.label_timer = PyQt5.QtWidgets.QLabel("Click 'Generate Tokens' to start timer.")
        self.label_timer.setFont(QFont("Arial", 12))
        self.label_timer.setAlignment(Qt.AlignCenter)

        self.btn_generate = PyQt5.QtWidgets.QPushButton("Generate / Refresh Tokens")
        self.btn_generate.setFont(QFont("Arial", 11, QFont.Bold))
        self.btn_generate.setFixedHeight(35)
        self.btn_generate.clicked.connect(self.generate_tokens)

        # --- Form Section: Username & Password Inputs ---
        self.label_username = PyQt5.QtWidgets.QLabel("Username:")
        self.label_password = PyQt5.QtWidgets.QLabel("Dynamic Password:")
        self.label_username.setFont(QFont("Arial", 11))
        self.label_password.setFont(QFont("Arial", 11))

        self.input_username = PyQt5.QtWidgets.QLineEdit()
        self.input_password = PyQt5.QtWidgets.QLineEdit()
        self.input_password.setEchoMode(PyQt5.QtWidgets.QLineEdit.Password)
        self.input_username.setPlaceholderText("Enter username")
        self.input_password.setPlaceholderText("Enter 4-character token sequence")

        form_vbox_labels = PyQt5.QtWidgets.QVBoxLayout()
        form_vbox_labels.addWidget(self.label_username)
        form_vbox_labels.addWidget(self.label_password)

        form_vbox_inputs = PyQt5.QtWidgets.QVBoxLayout()
        form_vbox_inputs.addWidget(self.input_username)
        form_vbox_inputs.addWidget(self.input_password)

        form_hbox = PyQt5.QtWidgets.QHBoxLayout()
        form_hbox.addLayout(form_vbox_labels)
        form_hbox.addLayout(form_vbox_inputs)

        # --- Action Buttons ---
        self.btn_login = PyQt5.QtWidgets.QPushButton("Login")
        self.btn_register = PyQt5.QtWidgets.QPushButton("Set Password / Register")
        self.btn_login.setFont(QFont("Arial", 11, QFont.Bold))
        self.btn_register.setFont(QFont("Arial", 11))

        self.btn_login.setDisabled(True)
        self.btn_login.clicked.connect(self.verify_login)
        self.btn_register.clicked.connect(self.open_register_window)

        btn_hbox = PyQt5.QtWidgets.QHBoxLayout()
        btn_hbox.addWidget(self.btn_register)
        btn_hbox.addWidget(self.btn_login)

        # Status Banner
        self.label_status = PyQt5.QtWidgets.QLabel("")
        self.label_status.setAlignment(Qt.AlignCenter)
        self.label_status.setFont(QFont("Arial", 12))

        # Footer
        self.label_footer = PyQt5.QtWidgets.QLabel("DynamicPass - Changing Passwords Concept Demo | Engin Uzunoğlu")
        self.label_footer.setAlignment(Qt.AlignCenter)
        self.label_footer.setStyleSheet("color: #666; font-size: 11px;")

        # Assemble Form Box
        v_box_form = PyQt5.QtWidgets.QVBoxLayout()
        v_box_form.addWidget(self.label_timer)
        v_box_form.addWidget(self.btn_generate)
        v_box_form.addSpacing(10)
        v_box_form.addLayout(form_hbox)
        v_box_form.addLayout(btn_hbox)
        v_box_form.addWidget(self.label_status)

        h_box_center = PyQt5.QtWidgets.QHBoxLayout()
        h_box_center.addStretch()
        h_box_center.addLayout(v_box_form)
        h_box_center.addStretch()

        # Overall Layout
        main_layout = PyQt5.QtWidgets.QVBoxLayout()
        main_layout.addLayout(header_box)
        main_layout.addSpacing(10)
        main_layout.addLayout(self.v_box_top)
        main_layout.addStretch()
        main_layout.addLayout(h_box_center)
        main_layout.addStretch()
        main_layout.addWidget(self.label_footer)

        self.setLayout(main_layout)

    def start_timer(self):
        if not self.saniye_baslangic:
            self.timer = QTimer(self)
            self.timer.timeout.connect(self.update_countdown)
            self.timer.start(1000)
            self.saniye_baslangic = True

    def update_countdown(self):
        self.sayac_say -= 1
        self.label_timer.setText(f"Tokens will refresh in {self.sayac_say} seconds.")
        if self.sayac_say <= 0:
            self.generate_tokens()

    def generate_tokens(self):
        self.sayac_say = 120
        self.start_timer()
        self.btn_login.setEnabled(True)

        # Pool of 1-character tokens (Digits, Letters, Symbols)
        symbols_pool = "1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZ!@#$%&*"
        chosen_tokens = random.sample(symbols_pool, len(ITEMS_POOL))

        self.current_tokens = {}
        for idx, token in enumerate(chosen_tokens, start=1):
            self.current_tokens[idx] = token
            self.token_labels[idx - 1].setText(token)
            self.token_labels[idx - 1].setStyleSheet("background-color: #ffff7f; border: 1px solid #999; border-radius: 4px;")

    def show_message(self, message, is_error=False, is_blocked=False):
        self.label_status.setText(message)
        if is_blocked:
            self.label_status.setStyleSheet("background-color: #ff4d4d; color: white; padding: 6px; font-weight: bold; border-radius: 4px;")
        elif is_error:
            self.label_status.setStyleSheet("background-color: #ff9999; color: black; padding: 6px; border-radius: 4px;")
        else:
            self.label_status.setStyleSheet("background-color: #4CAF50; color: white; padding: 6px; font-weight: bold; border-radius: 4px;")

    def verify_login(self):
        username = self.input_username.text().strip()
        entered_password = self.input_password.text().strip()

        if not username or not entered_password:
            self.show_message("Please fill in all fields!", is_error=True)
            return

        conn = sqlite3.connect("veriler.db")
        cursor = conn.cursor()

        cursor.execute("SELECT first_name, last_name, password_sequence, is_blocked FROM users WHERE username=?", (username,))
        user_data = cursor.fetchone()

        if not user_data:
            # Check legacy table schema
            try:
                cursor.execute("SELECT Ad, Soyad, Parola, Parola_Iptal FROM bilgi WHERE TC=?", (username,))
                user_data = cursor.fetchone()
            except sqlite3.OperationalError:
                pass

        if not user_data:
            self.show_message("User not found!", is_error=True)
            conn.close()
            return

        first_name, last_name, seq_str, is_blocked = user_data

        if int(is_blocked) == 1:
            self.show_message(f"Account for '{first_name} {last_name}' is BLOCKED!", is_blocked=True)
            conn.close()
            return

        # Parse stored password sequence string e.g. "[1, 3, 5, 7, 8]"
        try:
            seq_clean = seq_str.strip("[]").replace(" ", "").split(",")
            sequence = [int(x) for x in seq_clean if x]
        except (ValueError, AttributeError):
            self.show_message("Invalid user password sequence format in DB!", is_error=True)
            conn.close()
            return

        if len(sequence) < 5:
            self.show_message("Corrupted password sequence in DB!", is_error=True)
            conn.close()
            return

        password_item_indices = sequence[:4]  # First 4 choices = true password
        trap_item_index = sequence[4]          # 5th choice = security trap

        # 1. Trap Token Validation
        expected_trap_token = self.current_tokens.get(trap_item_index, "")
        if expected_trap_token and expected_trap_token in entered_password:
            cursor.execute("UPDATE users SET is_blocked=1 WHERE username=?", (username,))
            try:
                cursor.execute("UPDATE bilgi SET Parola_Iptal='1' WHERE TC=?", (username,))
            except sqlite3.OperationalError:
                pass
            conn.commit()
            conn.close()
            self.show_message(f"SECURITY ALERT: Trap token entered!\nAccount for '{first_name}' has been BLOCKED.", is_blocked=True)
            return

        # 2. Expected 4-character Token Sequence Validation
        expected_tokens = "".join([self.current_tokens.get(idx, "") for idx in password_item_indices])

        if entered_password == expected_tokens:
            self.show_message(f"Welcome, {first_name} {last_name}! Login Successful.", is_error=False)
        else:
            self.show_message("Invalid dynamic password! Please try again.", is_error=True)

        conn.close()

    def open_register_window(self):
        self.close()
        self.register_window = RegisterWindow(self)
        self.register_window.show()


class RegisterWindow(PyQt5.QtWidgets.QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window

        self.input_fname = None
        self.input_lname = None
        self.input_uname = None
        self.combos = []
        self.lbl_status = None
        self.btn_cancel = None
        self.btn_confirm = None

        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Set Password & Registration - DynamicPass")
        self.showMaximized()

        # Top Section: 8 Card Previews (4x2)
        v_box_top = PyQt5.QtWidgets.QVBoxLayout()
        h_box_row1 = PyQt5.QtWidgets.QHBoxLayout()
        h_box_row2 = PyQt5.QtWidgets.QHBoxLayout()

        for index, (code, title, img_name) in enumerate(ITEMS_POOL, start=1):
            card_hbox = PyQt5.QtWidgets.QHBoxLayout()
            lbl_code = PyQt5.QtWidgets.QLabel(code)
            lbl_code.setFont(QFont("Arial", 14, QFont.Bold))

            lbl_img = PyQt5.QtWidgets.QLabel()
            img_path = os.path.join("resimler", img_name)
            if os.path.exists(img_path):
                lbl_img.setPixmap(QPixmap(img_path).scaled(50, 50, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            else:
                lbl_img.setText("[Img]")

            card_hbox.addWidget(lbl_code)
            card_hbox.addWidget(lbl_img)

            if index <= 4:
                h_box_row1.addLayout(card_hbox)
            else:
                h_box_row2.addLayout(card_hbox)

        v_box_top.addLayout(h_box_row1)
        v_box_top.addLayout(h_box_row2)

        # Form Controls
        lbl_info = PyQt5.QtWidgets.QLabel("Enter User Details and Select Password Steps")
        lbl_info.setFont(QFont("Arial", 13, QFont.Bold))
        lbl_info.setAlignment(Qt.AlignCenter)

        self.input_fname = PyQt5.QtWidgets.QLineEdit()
        self.input_lname = PyQt5.QtWidgets.QLineEdit()
        self.input_uname = PyQt5.QtWidgets.QLineEdit()

        self.input_fname.setPlaceholderText("First Name")
        self.input_lname.setPlaceholderText("Last Name")
        self.input_uname.setPlaceholderText("Username")

        form_grid = PyQt5.QtWidgets.QGridLayout()
        form_grid.addWidget(PyQt5.QtWidgets.QLabel("First Name:"), 0, 0)
        form_grid.addWidget(self.input_fname, 0, 1)
        form_grid.addWidget(PyQt5.QtWidgets.QLabel("Last Name:"), 1, 0)
        form_grid.addWidget(self.input_lname, 1, 1)
        form_grid.addWidget(PyQt5.QtWidgets.QLabel("Username:"), 2, 0)
        form_grid.addWidget(self.input_uname, 2, 1)

        # Dropdowns setup
        self.combos = [PyQt5.QtWidgets.QComboBox() for _ in range(5)]
        combo_options = ["Select Item"] + [f"{code} - {title.split('-')[1]}" for code, title, _ in ITEMS_POOL]

        for cb in self.combos:
            cb.addItems(combo_options)
            cb.setFont(QFont("Arial", 10))

        # 5th combo is Trap combo
        self.combos[4].setDisabled(True)
        self.combos[4].setStyleSheet("background-color: #ffe6e6; color: #b30000; font-weight: bold;")

        combo_hbox = PyQt5.QtWidgets.QHBoxLayout()
        for i, cb in enumerate(self.combos):
            lbl_step = PyQt5.QtWidgets.QLabel(f"Step {i+1}:" if i < 4 else "Trap Step 5:")
            if i == 4:
                lbl_step.setStyleSheet("color: red; font-weight: bold;")
            vbox_cb = PyQt5.QtWidgets.QVBoxLayout()
            vbox_cb.addWidget(lbl_step)
            vbox_cb.addWidget(cb)
            combo_hbox.addLayout(vbox_cb)

        for i in range(4):
            self.combos[i].activated.connect(self.on_combo_selected)

        lbl_instructions = PyQt5.QtWidgets.QLabel(
            "• Steps 1 to 4 form your true graphical password sequence.\n"
            "• Step 5 is a SECURITY TRAP item. If anyone enters the character for Step 5, the account will be BLOCKED immediately!"
        )
        lbl_instructions.setStyleSheet("background-color: #e6f2ff; padding: 10px; border-radius: 5px; font-size: 11px;")

        self.lbl_status = PyQt5.QtWidgets.QLabel("")
        self.lbl_status.setAlignment(Qt.AlignCenter)

        self.btn_cancel = PyQt5.QtWidgets.QPushButton("Back to Login")
        self.btn_confirm = PyQt5.QtWidgets.QPushButton("Confirm & Save")
        self.btn_confirm.setFont(QFont("Arial", 11, QFont.Bold))

        self.btn_cancel.clicked.connect(self.go_back)
        self.btn_confirm.clicked.connect(self.save_user)

        btn_hbox = PyQt5.QtWidgets.QHBoxLayout()
        btn_hbox.addWidget(self.btn_cancel)
        btn_hbox.addWidget(self.btn_confirm)

        center_vbox = PyQt5.QtWidgets.QVBoxLayout()
        center_vbox.addWidget(lbl_info)
        center_vbox.addLayout(form_grid)
        center_vbox.addSpacing(10)
        center_vbox.addLayout(combo_hbox)
        center_vbox.addWidget(lbl_instructions)
        center_vbox.addWidget(self.lbl_status)
        center_vbox.addLayout(btn_hbox)

        center_hbox = PyQt5.QtWidgets.QHBoxLayout()
        center_hbox.addStretch()
        center_hbox.addLayout(center_vbox)
        center_hbox.addStretch()

        main_layout = PyQt5.QtWidgets.QVBoxLayout()
        main_layout.addLayout(v_box_top)
        main_layout.addStretch()
        main_layout.addLayout(center_hbox)
        main_layout.addStretch()

        self.setLayout(main_layout)

    def on_combo_selected(self):
        selected_indices = [cb.currentIndex() for cb in self.combos[:4]]
        if all(idx > 0 for idx in selected_indices):
            self.combos[4].setEnabled(True)
            model = self.combos[4].model()

            if isinstance(model, QStandardItemModel):
                for i in range(len(ITEMS_POOL) + 1):
                    item = model.item(i)
                    if item:
                        item.setEnabled(True)

                for idx in selected_indices:
                    item = model.item(idx)
                    if item:
                        item.setEnabled(False)

    def save_user(self):
        fname = self.input_fname.text().strip()
        lname = self.input_lname.text().strip()
        uname = self.input_uname.text().strip()

        choices = [cb.currentIndex() for cb in self.combos]

        if not fname or not lname or not uname or any(c == 0 for c in choices):
            self.lbl_status.setText("Please fill in all details and select all 5 items!")
            self.lbl_status.setStyleSheet("color: red; font-weight: bold;")
            return

        conn = sqlite3.connect("veriler.db")
        cursor = conn.cursor()

        cursor.execute("SELECT username FROM users WHERE username=?", (uname,))
        if cursor.fetchone():
            self.lbl_status.setText("This username is already registered!")
            self.lbl_status.setStyleSheet("color: red; font-weight: bold;")
            conn.close()
            return

        seq_str = str(choices)  # Store list as string e.g. "[1, 3, 5, 2, 8]"
        cursor.execute("INSERT INTO users (first_name, last_name, username, password_sequence, is_blocked) VALUES (?, ?, ?, ?, 0)",
                       (fname, lname, uname, seq_str))
        conn.commit()
        conn.close()

        PyQt5.QtWidgets.QMessageBox.information(
            self,
            "Registration Successful",
            f"User '{fname} {lname}' registered successfully!\n\n"
            f"Remember your sequence:\nSteps 1-4: Password\nStep 5: Security Trap Item"
        )
        self.go_back()

    def go_back(self):
        self.close()
        self.main_window.show()


if __name__ == "__main__":
    app = PyQt5.QtWidgets.QApplication(sys.argv)
    window = LoginWindow()
    sys.exit(app.exec_())
