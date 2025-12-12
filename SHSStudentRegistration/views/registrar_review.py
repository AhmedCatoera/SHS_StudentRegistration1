# registrar_review.py
from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout, QPushButton, QTextEdit, QHBoxLayout, QTableWidget, QTableWidgetItem
from PyQt6.QtCore import QDateTime
from models import database
from models.utils import show_message

class RegistrarReviewWindow(QWidget):
    def __init__(self, parent, registration_id, user):
        super().__init__(parent)
        self.registration_id = registration_id
        self.user = user
        self.setWindowTitle(f"Review Registration #{registration_id}")
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        self.info_label = QLabel()
        layout.addWidget(self.info_label)

        # documents table
        self.docs = QTableWidget()
        self.docs.setColumnCount(3)
        self.docs.setHorizontalHeaderLabels(["DocumentID","Type","FilePath"])
        layout.addWidget(self.docs)

        self.remarks = QTextEdit()
        layout.addWidget(self.remarks)

        btn_accept = QPushButton("Approve")
        btn_reject = QPushButton("Reject")
        btn_pending = QPushButton("Mark Pending")

        btn_accept.clicked.connect(lambda: self.update_status("Approved"))
        btn_reject.clicked.connect(lambda: self.update_status("Rejected"))
        btn_pending.clicked.connect(lambda: self.update_status("Pending"))

        h = QHBoxLayout()
        h.addWidget(btn_accept); h.addWidget(btn_reject); h.addWidget(btn_pending)
        layout.addLayout(h)

        self.setLayout(layout)
        self.load()

    def load(self):
        conn = database.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT rr.RegistrationID, s.LRN, CONCAT(s.FirstName,' ', s.LastName), rr.RegistrationDate, rr.RegistrationStatus, rr.Remarks
            FROM RegistrationRecord rr
            JOIN Student s ON rr.StudentID = s.StudentID
            WHERE rr.RegistrationID=%s
        """, (self.registration_id,))
        row = cur.fetchone()
        cur.execute("SELECT DocumentID, DocumentType, FilePath FROM Document WHERE RegistrationID=%s", (self.registration_id,))
        docs = cur.fetchall()
        cur.close()
        conn.close()

        if row:
            self.info_label.setText(f"RegistrationID: {row[0]} \nStudent: {row[2]} (LRN {row[1]})\nDate: {row[3]}\nStatus: {row[4]}\nRemarks: {row[5]}")
        self.docs.setRowCount(len(docs))
        for i, d in enumerate(docs):
            for j, val in enumerate(d):
                self.docs.setItem(i, j, QTableWidgetItem(str(val) if val else ""))

    def update_status(self, status):
        remark_text = self.remarks.toPlainText().strip()
        import datetime
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn = database.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                UPDATE RegistrationRecord
                SET RegistrationStatus=%s, Remarks=%s, ReviewedByRegistrarID=%s, ReviewAt=%s
                WHERE RegistrationID=%s
            """, (status, remark_text, self.user.get('AccountID'), now, self.registration_id))
            conn.commit()
            show_message(self, "Updated", f"Status updated to {status}")
            self.close()
        except Exception as e:
            conn.rollback()
            show_message(self, "Error", str(e))
        finally:
            cur.close(); conn.close()
