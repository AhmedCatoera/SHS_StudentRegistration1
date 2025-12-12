from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QPushButton, QHBoxLayout, QHeaderView
)
from PyQt6.QtCore import Qt


class RegistrarDashboard(QWidget):
    def __init__(self, app_main=None):
        super().__init__()
        self.app_main = app_main
        self.setWindowTitle("Registrar Dashboard")
        self.resize(1100, 600)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)

        title = QLabel("REGISTRAR DASHBOARD")
        title.setStyleSheet("font-size: 22px; font-weight: 700;")
        layout.addWidget(title)

        # -------------------------------------------------------
        # TABLE SETUP
        # -------------------------------------------------------
        self.table = QTableWidget()
        self.table.setColumnCount(8)  # Without delete column yet
        self.table.setHorizontalHeaderLabels([
            "RegistrationID", "LRN", "First Name", "Last Name",
            "Date Submitted", "Status", "Remarks", "ReviewAt"
        ])

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QTableWidget {
                background: white;
                gridline-color: #ccc;
            }
            QHeaderView::section {
                background: #111;
                color: white;
                font-weight: 600;
                padding: 6px;
            }
            QTableWidget::item {
                padding: 4px;
            }
        """)

        layout.addWidget(self.table)

        # -------------------------------------------------------
        # BOTTOM AREA (Right side)
        # -------------------------------------------------------
        bottom = QHBoxLayout()
        bottom.addStretch()

        # VIEW DOCUMENT BUTTON
        self.btn_view = QPushButton("VIEW DOCUMENT")
        self.btn_view.setStyleSheet("""
            QPushButton {
                background: #222;
                color: white;
                padding: 10px 20px;
                border-radius: 10px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #000;
            }
        """)
        bottom.addWidget(self.btn_view)

        layout.addLayout(bottom)

        self.setLayout(layout)

        # For demo, fill fake data
        self.load_sample_data()

    # -------------------------------------------------------
    # Sample data to demonstrate the UI (remove later)
    # -------------------------------------------------------
    def load_sample_data(self):
        sample = [
            [1, "558621", "Ahmed", "Catoera", "2025-01-10", "Declined", "Incomplete", "2025-02-14 09:32:10"],
            [3, "55617", "Red", "Pajela", "2025-01-11", "Approved", "Complete", "2025-03-01 15:45:00"],
            [2, "24612", "Karl", "Lasap", "2025-01-15", "Pending", "Incomplete", "2024-11-20 08:12:55"]
        ]

        self.table.setRowCount(len(sample))

        for row_index, row_data in enumerate(sample):
            for col_index, val in enumerate(row_data):
                self.table.setItem(row_index, col_index, QTableWidgetItem(str(val)))

            # Add DELETE (X) BUTTON on the right side of row
            btn_delete = QPushButton("X")
            btn_delete.setStyleSheet("""
                QPushButton {
                    background: #ff4444;
                    color: white;
                    font-weight: 800;
                    border-radius: 8px;
                    padding: 4px 10px;
                }
                QPushButton:hover {
                    background: #cc0000;
                }
            """)
            btn_delete.clicked.connect(lambda checked, row=row_index: self.delete_row(row))

            # Add the button to the last column dynamically
            col = self.table.columnCount()
            self.table.insertColumn(col)
            self.table.setCellWidget(row_index, col, btn_delete)

    # -------------------------------------------------------
    # Deleting a table row (UI only for now)
    # -------------------------------------------------------
    def delete_row(self, row):
        self.table.removeRow(row)
        print(f"Deleted row {row}")  # Replace with actual DB delete logic later
