"""物品复活系统 - 用户端程序入口"""
import sys
from PyQt5.QtWidgets import QApplication, QWidget
from data_manager import DataManager
from login_dialog import LoginDialog
from user_window import UserWindow


class UserMainWindow(QWidget):
    """用户端主窗口（启动后显示登录界面）"""
    
    def __init__(self):
        super().__init__()
        self.data_manager = DataManager()
        self.current_user = None
        self.user_window = None
        
        # 显示登录对话框（仅允许普通用户登录）
        self.show_login()
    
    def show_login(self):
        """显示登录对话框（仅允许普通用户）"""
        dialog = LoginDialog(self.data_manager, self, allowed_role="user")
        if dialog.exec_() == LoginDialog.Accepted:
            self.current_user = dialog.current_user
            # 确保是普通用户
            if self.current_user.get("role") != "admin":
                self.open_user_window()
            else:
                sys.exit(0)
        else:
            sys.exit(0)
    
    def open_user_window(self):
        """打开用户窗口"""
        self.user_window = UserWindow(self.data_manager, self.current_user)
        self.user_window.show()
        self.hide()


def main():
    """用户端主函数"""
    app = QApplication(sys.argv)
    app.setApplicationName("物品复活系统 - 用户端")
    window = UserMainWindow()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()

