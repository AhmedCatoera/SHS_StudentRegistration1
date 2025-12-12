from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QPushButton, QHBoxLayout, QHeaderView, QTabWidget, QMessageBox
)
from PyQt6.QtCore import Qt
from models.database import get_pending_registrars, approve_registrar, reject_registrar, get_registration_reports
from models.utils import show_message


class AdminDashboard(QWidget):
    def __init__(self, app_main=None, user=None):
        super().__init__()
        self.app_main = app_main
        self.user = user
        self.setWindowTitle("Admin Dashboard")
        self.resize(1200, 700)
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(20)

        # Header
        header_layout = QHBoxLayout()
        title = QLabel("ADMIN DASHBOARD")
        title.setStyleSheet("font-size: 24px; font-weight: 700;")
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        if self.user:
            user_label = QLabel(f"Logged in as: {self.user.get('Username', 'Admin')}")
            user_label.setStyleSheet("font-size: 14px; color: #666;")
            header_layout.addWidget(user_label)
        
        main_layout.addLayout(header_layout)

        # Tab widget
        tabs = QTabWidget()
        tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #ddd;
                background: white;
            }
            QTabBar::tab {
                background: #f0f0f0;
                color: #333;
                padding: 10px 20px;
                border: 1px solid #ddd;
                border-bottom: none;
            }
            QTabBar::tab:selected {
                background: white;
                color: #000;
                font-weight: 600;
            }
        """)

        # Tab 1: Registrar Approvals
        registrar_tab = QWidget()
        registrar_layout = QVBoxLayout(registrar_tab)
        registrar_layout.setContentsMargins(20, 20, 20, 20)
        registrar_layout.setSpacing(15)

        registrar_title = QLabel("PENDING REGISTRAR ACCOUNT APPROVALS")
        registrar_title.setStyleSheet("font-size: 18px; font-weight: 700;")
        registrar_layout.addWidget(registrar_title)

        self.registrar_table = QTableWidget()
        self.registrar_table.setColumnCount(6)
        self.registrar_table.setHorizontalHeaderLabels([
            "Registrar ID", "First Name", "Last Name", "Email", "Username", "Actions"
        ])
        self.registrar_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.registrar_table.setAlternatingRowColors(True)
        self.registrar_table.setStyleSheet("""
            QTableWidget {
                background: white;
                gridline-color: #ccc;
            }
            QHeaderView::section {
                background: #111;
                color: white;
                font-weight: 600;
                padding: 8px;
            }
            QTableWidget::item {
                padding: 6px;
            }
        """)
        registrar_layout.addWidget(self.registrar_table)

        refresh_btn = QPushButton("REFRESH")
        refresh_btn.setStyleSheet("""
            QPushButton {
                background: #222;
                color: white;
                padding: 8px 20px;
                border-radius: 10px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #000;
            }
        """)
        refresh_btn.clicked.connect(self.load_pending_registrars)
        registrar_layout.addWidget(refresh_btn, alignment=Qt.AlignmentFlag.AlignRight)

        tabs.addTab(registrar_tab, "Registrar Approvals")

        # Tab 2: Registration Reports
        reports_tab = QWidget()
        reports_layout = QVBoxLayout(reports_tab)
        reports_layout.setContentsMargins(20, 20, 20, 20)
        reports_layout.setSpacing(15)

        reports_title = QLabel("REGISTRATION REPORTS")
        reports_title.setStyleSheet("font-size: 18px; font-weight: 700;")
        reports_layout.addWidget(reports_title)

        self.reports_table = QTableWidget()
        self.reports_table.setColumnCount(8)
        self.reports_table.setHorizontalHeaderLabels([
            "Registration ID", "LRN", "First Name", "Last Name", 
            "Date Submitted", "Status", "Remarks", "Birthdate"
        ])
        self.reports_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.reports_table.setAlternatingRowColors(True)
        self.reports_table.setStyleSheet("""
            QTableWidget {
                background: white;
                gridline-color: #ccc;
            }
            QHeaderView::section {
                background: #111;
                color: white;
                font-weight: 600;
                padding: 8px;
            }
            QTableWidget::item {
                padding: 6px;
            }
        """)
        reports_layout.addWidget(self.reports_table)

        refresh_reports_btn = QPushButton("REFRESH REPORTS")
        refresh_reports_btn.setStyleSheet("""
            QPushButton {
                background: #222;
                color: white;
                padding: 8px 20px;
                border-radius: 10px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #000;
            }
        """)
        refresh_reports_btn.clicked.connect(self.load_registration_reports)
        reports_layout.addWidget(refresh_reports_btn, alignment=Qt.AlignmentFlag.AlignRight)

        tabs.addTab(reports_tab, "Registration Reports")

        main_layout.addWidget(tabs)
        self.setLayout(main_layout)

        # Load initial data
        self.load_pending_registrars()
        self.load_registration_reports()

    def load_pending_registrars(self):
        """Load pending registrar accounts into the table"""
        try:
            registrars = get_pending_registrars()
            self.registrar_table.setRowCount(len(registrars))

            for row_index, reg in enumerate(registrars):
                self.registrar_table.setItem(row_index, 0, QTableWidgetItem(str(reg.get('RegistrarID', reg.get('AccountID', 'N/A')))))
                self.registrar_table.setItem(row_index, 1, QTableWidgetItem(str(reg.get('FirstName', 'N/A'))))
                self.registrar_table.setItem(row_index, 2, QTableWidgetItem(str(reg.get('LastName', 'N/A'))))
                self.registrar_table.setItem(row_index, 3, QTableWidgetItem(str(reg.get('Email', 'N/A'))))
                self.registrar_table.setItem(row_index, 4, QTableWidgetItem(str(reg.get('Username', 'N/A'))))

                # Actions column with buttons
                actions_widget = QWidget()
                actions_layout = QHBoxLayout(actions_widget)
                actions_layout.setContentsMargins(5, 2, 5, 2)
                actions_layout.setSpacing(5)

                btn_approve = QPushButton("APPROVE")
                btn_approve.setStyleSheet("""
                    QPushButton {
                        background: #28a745;
                        color: white;
                        border-radius: 6px;
                        padding: 4px 12px;
                        font-size: 11px;
                        font-weight: 600;
                    }
                    QPushButton:hover {
                        background: #218838;
                    }
                """)
                registrar_id = reg.get('RegistrarID') or reg.get('AccountID')
                btn_approve.clicked.connect(lambda checked, rid=registrar_id: self.approve_registrar_account(rid))

                btn_reject = QPushButton("REJECT")
                btn_reject.setStyleSheet("""
                    QPushButton {
                        background: #dc3545;
                        color: white;
                        border-radius: 6px;
                        padding: 4px 12px;
                        font-size: 11px;
                        font-weight: 600;
                    }
                    QPushButton:hover {
                        background: #c82333;
                    }
                """)
                btn_reject.clicked.connect(lambda checked, rid=registrar_id: self.reject_registrar_account(rid))

                actions_layout.addWidget(btn_approve)
                actions_layout.addWidget(btn_reject)
                actions_layout.addStretch()

                self.registrar_table.setCellWidget(row_index, 5, actions_widget)
        except Exception as e:
            show_message(self, "Error", f"Failed to load registrars: {str(e)}", QMessageBox.Icon.Critical)

    def approve_registrar_account(self, registrar_id):
        """Approve a registrar account"""
        reply = QMessageBox.question(
            self, "Confirm Approval",
            f"Are you sure you want to approve registrar account ID {registrar_id}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            success, message = approve_registrar(registrar_id)
            if success:
                show_message(self, "Success", message, QMessageBox.Icon.Information)
                self.load_pending_registrars()
            else:
                show_message(self, "Error", message, QMessageBox.Icon.Critical)

    def reject_registrar_account(self, registrar_id):
        """Reject a registrar account"""
        reply = QMessageBox.question(
            self, "Confirm Rejection",
            f"Are you sure you want to reject registrar account ID {registrar_id}?\n"
            "This action cannot be undone.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            success, message = reject_registrar(registrar_id)
            if success:
                show_message(self, "Success", message, QMessageBox.Icon.Information)
                self.load_pending_registrars()
            else:
                show_message(self, "Error", message, QMessageBox.Icon.Critical)

    def load_registration_reports(self):
        """Load registration reports into the table"""
        try:
            reports = get_registration_reports()
            self.reports_table.setRowCount(len(reports))

            for row_index, report in enumerate(reports):
                self.reports_table.setItem(row_index, 0, QTableWidgetItem(str(report.get('RegistrationID', 'N/A'))))
                self.reports_table.setItem(row_index, 1, QTableWidgetItem(str(report.get('LRN', 'N/A'))))
                self.reports_table.setItem(row_index, 2, QTableWidgetItem(str(report.get('FirstName', 'N/A'))))
                self.reports_table.setItem(row_index, 3, QTableWidgetItem(str(report.get('LastName', 'N/A'))))
                
                date_submitted = report.get('DateSubmitted', 'N/A')
                if date_submitted and date_submitted != 'N/A':
                    if hasattr(date_submitted, 'strftime'):
                        date_submitted = date_submitted.strftime('%Y-%m-%d')
                self.reports_table.setItem(row_index, 4, QTableWidgetItem(str(date_submitted)))
                
                self.reports_table.setItem(row_index, 5, QTableWidgetItem(str(report.get('RegistrationStatus', 'N/A'))))
                self.reports_table.setItem(row_index, 6, QTableWidgetItem(str(report.get('Remarks', 'N/A'))))
                
                birthdate = report.get('Birthdate', 'N/A')
                if birthdate and birthdate != 'N/A':
                    if hasattr(birthdate, 'strftime'):
                        birthdate = birthdate.strftime('%Y-%m-%d')
                self.reports_table.setItem(row_index, 7, QTableWidgetItem(str(birthdate)))
        except Exception as e:
            show_message(self, "Error", f"Failed to load reports: {str(e)}", QMessageBox.Icon.Critical)



