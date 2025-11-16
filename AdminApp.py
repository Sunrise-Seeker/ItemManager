"""物品复活系统 - 管理员端程序入口"""
import sys
from PyQt5.QtWidgets import QApplication, QWidget
from data_manager import DataManager
from login_dialog import LoginDialog
from admin_window import AdminWindow


class AdminMainWindow(QWidget):
    """管理员端主窗口（启动后显示登录界面）"""
    
    def __init__(self):
        super().__init__()
        self.data_manager = DataManager()
        self.current_user = None
        self.admin_window = None
        
        # 显示登录对话框（仅允许管理员登录）
        self.show_login()
    
    def show_login(self):
        """显示登录对话框（仅允许管理员）"""
        dialog = LoginDialog(self.data_manager, self, allowed_role="admin")
        if dialog.exec_() == LoginDialog.Accepted:
            self.current_user = dialog.current_user
            # 确保是管理员
            if self.current_user.get("role") == "admin":
                self.open_admin_window()
            else:
                sys.exit(0)
        else:
            sys.exit(0)
    
    def open_admin_window(self):
        """打开管理员窗口"""
        self.admin_window = AdminWindow(self.data_manager, self.current_user)
        self.admin_window.show()
        self.hide()


def main():
    """管理员端主函数"""
    app = QApplication(sys.argv)
    app.setApplicationName("物品复活系统 - 管理员端")
    window = AdminMainWindow()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()

