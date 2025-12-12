from PyQt6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout,
    QHBoxLayout, QFrame, QMessageBox
)
from PyQt6.QtCore import Qt
from models.database import login
from models.utils import show_message


class LoginWindow(QWidget):
    def __init__(self, app_main=None):
        super().__init__()
        self.app_main = app_main
        self.setWindowTitle("PROGRAHMED - Login")
        self.resize(950, 520)
        self.init_ui()

    def init_ui(self):
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(40, 40, 40, 40)

        # ---------------------------------------------
        # LEFT PANEL
        # ---------------------------------------------
        left = QVBoxLayout()

        logo = QLabel("PROGRAHMED")
        logo.setStyleSheet("""
            font-size: 38px;
            font-weight: 800;
            border: 3px solid black;
            padding: 8px 20px;
        """)

        welcome = QLabel(
            "Hello and welcome! PROGRAHMED is here\n"
            "to guide you through your Senior High\n"
            "School journey."
        )
        welcome.setStyleSheet("font-size: 18px;")

        left.addWidget(logo)
        left.addSpacing(20)
        left.addWidget(welcome)
        left.addStretch()

        # ---------------------------------------------
        # RIGHT PANEL (LOGIN BOX)
        # ---------------------------------------------
        right = QVBoxLayout()

        box = QFrame()
        box.setStyleSheet("""
            QFrame {
                background: #dcdcdc;
                border-radius: 25px;
            }
            QLineEdit {
                background: #ffffff;
                border: 2px solid #bfbfbf;
                border-radius: 20px;
                padding: 10px 15px;
                font-size: 14px;
            }
            QPushButton {
                background: white;
                border: 2px solid #444;
                border-radius: 18px;
                padding: 7px;
                font-size: 14px;
                font-weight: 600;
                color: black;        /* TEXT IS NOW BLACK ✔ */
            }
            QPushButton:hover {
                background: #f5f5f5;
            }
        """)

        box_layout = QVBoxLayout(box)
        box_layout.setContentsMargins(40, 40, 40, 40)
        box_layout.setSpacing(18)

        self.username = QLineEdit()
        self.username.setPlaceholderText("Username")

        self.password = QLineEdit()
        self.password.setPlaceholderText("Password")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)

        btn_login = QPushButton("LOG IN")
        btn_create = QPushButton("CREATE NEW ACCOUNT")

        btn_login.clicked.connect(self.login_clicked)
        btn_create.clicked.connect(self.create_account_clicked)

        forgot = QLabel("Forgot Password?")
        forgot.setAlignment(Qt.AlignmentFlag.AlignCenter)
        forgot.setStyleSheet("font-size: 13px; color: #333;")

        box_layout.addWidget(self.username)
        box_layout.addWidget(self.password)
        box_layout.addSpacing(10)
        box_layout.addWidget(btn_login)
        box_layout.addWidget(btn_create)
        box_layout.addSpacing(10)
        box_layout.addWidget(forgot)

        right.addWidget(box)
        right.addStretch()

        main_layout.addLayout(left, 2)
        main_layout.addLayout(right, 3)

        self.setLayout(main_layout)

    # ------------------------------
    # BUTTON ACTIONS
    # ------------------------------
    def login_clicked(self):
        username = self.username.text().strip()
        password = self.password.text()

        if not username or not password:
            show_message(self, "Error", "Please enter both username and password.", QMessageBox.Icon.Warning)
            return

        user = login(username, password)
        if not user:
            show_message(self, "Error", "Invalid username or password.", QMessageBox.Icon.Warning)
            return

        # Route based on role
        role = user.get('Role', '').lower()
        try:
            if role == 'student':
                if self.app_main:
                    self.app_main.show_student_dashboard(user)
            elif role == 'registrar':
                if self.app_main:
                    self.app_main.show_registrar_dashboard(user)
            elif role == 'admin':
                if self.app_main:
                    self.app_main.show_admin_dashboard(user)
            else:
                show_message(self, "Error", "Unknown user role.", QMessageBox.Icon.Warning)
        except Exception as e:
            # Prevent the app from closing on navigation errors
            import traceback
            print(traceback.format_exc())
            show_message(self, "Error", f"Failed to open dashboard: {e}", QMessageBox.Icon.Critical)

    def create_account_clicked(self):
        if self.app_main:
            self.app_main.show_account_type_selection()
