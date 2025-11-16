"""物品复活系统 - 主程序入口"""
import sys
from PyQt5.QtWidgets import QApplication, QWidget
from data_manager import DataManager
from login_dialog import LoginDialog
from admin_window import AdminWindow
from user_window import UserWindow


class MainWindow(QWidget):
    """主窗口（启动后显示登录界面）"""
    
    def __init__(self):
        super().__init__()
        self.data_manager = DataManager()
        self.current_user = None
        self.user_window = None
        
        # 显示登录对话框
        self.show_login()
    
    def show_login(self):
        """显示登录对话框"""
        dialog = LoginDialog(self.data_manager, self)
        if dialog.exec_() == LoginDialog.Accepted:
            self.current_user = dialog.current_user
            self.open_user_window()
        else:
            sys.exit(0)
    
    def open_user_window(self):
        """打开用户窗口"""
        if self.current_user.get("role") == "admin":
            self.user_window = AdminWindow(self.data_manager, self.current_user)
        else:
            self.user_window = UserWindow(self.data_manager, self.current_user)
        
        self.user_window.show()
        self.hide()


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
