# app_controller.py
import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from views.login import LoginWindow
from views.student_registration import StudentRegistrationWindow
from views.student_dashboard import StudentDashboard
from views.registrar_dashboard import RegistrarDashboard
from views.account_type_selection import AccountTypeSelectionWindow
from views.registrar_registration import RegistrarRegistrationWindow
from views.admin_dashboard import AdminDashboard

class AppMain:
    def __init__(self):
        self.qtapp = QApplication(sys.argv)
        # apply stylesheet
        try:
            with open("styles.qss", "r") as f:
                self.qtapp.setStyleSheet(f.read())
        except Exception:
            pass

        self.login_win = LoginWindow(self)
        self.current = self.login_win
        self.current.show()

    def show_student_registration(self):
        self._switch(StudentRegistrationWindow(self))

    def show_student_dashboard(self, user):
        # user must contain student info or StudentID
        self._switch(StudentDashboard(self, user))

    def show_registrar_dashboard(self, user):
        self._switch(RegistrarDashboard(self, user))

    def show_admin_dashboard(self, user):
        self._switch(AdminDashboard(self, user))

    def show_account_type_selection(self):
        self._switch(AccountTypeSelectionWindow(self))

    def show_registrar_registration(self):
        self._switch(RegistrarRegistrationWindow(self))

    def show_login(self):
        self._switch(LoginWindow(self))

    def _switch(self, new_win):
        try:
            if self.current and self.current.isVisible():
                self.current.hide()  # Hide first instead of close
        except Exception as e:
            print(f"Error hiding current window: {e}")
        try:
            self.current = new_win
            if self.current:
                self.current.show()
        except Exception as e:
            print(f"Error showing new window: {e}")
            import traceback
            traceback.print_exc()
            # Fallback: try to show login window
            try:
                self.current = LoginWindow(self)
                self.current.show()
            except Exception:
                pass

    def run(self):
        sys.exit(self.qtapp.exec())

if __name__ == "__main__":
    app = AppMain()
    app.run()
