# student_dashboard.py
from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout, QPushButton, QTableWidget, QTableWidgetItem
from models import database
from models.utils import show_message

class StudentDashboard(QWidget):
    def __init__(self, app_main, user):
        super().__init__()
        self.app_main = app_main
        self.user = user
        self.setWindowTitle("Student Dashboard")
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        lbl = QLabel(f"Welcome, {self.user.get('student', {}).get('FirstName', 'Student')}")
        layout.addWidget(lbl)

        # Show latest registration
        reg_table = QTableWidget(1,4)
        reg_table.setHorizontalHeaderLabels(["RegistrationID","Status","Remarks","ReviewAt"])
        # fetch latest registration
        conn = database.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("SELECT RegistrationID, RegistrationStatus, Remarks, ReviewAt FROM RegistrationRecord WHERE StudentID=%s ORDER BY RegistrationDate DESC LIMIT 1", (self.user.get('StudentID'),))
            r = cur.fetchone()
            if r:
                for c, val in enumerate(r):
                    reg_table.setItem(0, c, QTableWidgetItem(str(val) if val else ""))
            else:
                reg_table.setItem(0,0, QTableWidgetItem("No registration"))
        finally:
            cur.close(); conn.close()

        layout.addWidget(reg_table)
        layout.addWidget(QPushButton("Refresh", clicked=self.refresh))
        self.setLayout(layout)

    def refresh(self):
        show_message(self, "Info", "Refreshed (demo).")
