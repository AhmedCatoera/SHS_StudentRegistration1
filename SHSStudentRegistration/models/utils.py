# utils.py
import os
from PyQt6.QtWidgets import QFileDialog, QMessageBox, QWidget

def show_message(parent: QWidget, title: str, message: str, icon=QMessageBox.Icon.Information):
    mb = QMessageBox(parent)
    mb.setWindowTitle(title)
    mb.setText(message)
    mb.setIcon(icon)
    mb.exec()

def choose_file(parent: QWidget, caption: str='Select file', file_filter: str='All Files (*)'):
    path, _ = QFileDialog.getOpenFileName(parent, caption, os.getcwd(), file_filter)
    return path
