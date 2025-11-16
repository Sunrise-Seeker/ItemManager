"""登录和注册对话框模块"""
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGridLayout,
    QPushButton, QLineEdit, QLabel, QMessageBox
)
from data_manager import DataManager


class LoginDialog(QDialog):
    """登录对话框"""
    
    def __init__(self, data_manager: DataManager, parent=None, allowed_role=None):
        """
        初始化登录对话框
        Args:
            data_manager: 数据管理器
            parent: 父窗口
            allowed_role: 允许登录的角色（"admin" 或 "user"），None表示允许所有角色
        """
        super().__init__(parent)
        self.data_manager = data_manager
        self.current_user = None
        self.allowed_role = allowed_role
        
        # 设置窗口标题
        if allowed_role == "admin":
            self.setWindowTitle("管理员登录")
        elif allowed_role == "user":
            self.setWindowTitle("用户登录")
        else:
            self.setWindowTitle("登录")
        
        self.setModal(True)
        self.resize(300, 200)
        
        layout = QVBoxLayout()
        
        # 用户名
        username_layout = QHBoxLayout()
        username_layout.addWidget(QLabel("用户名:"))
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("输入用户名")
        username_layout.addWidget(self.username_input)
        layout.addLayout(username_layout)
        
        # 密码
        password_layout = QHBoxLayout()
        password_layout.addWidget(QLabel("密码:"))
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("输入密码")
        password_layout.addWidget(self.password_input)
        layout.addLayout(password_layout)
        
        # 按钮
        button_layout = QHBoxLayout()
        self.login_button = QPushButton("登录")
        self.login_button.clicked.connect(self.login)
        # 用户端显示用户注册按钮，管理员端显示管理员注册按钮
        if self.allowed_role == "admin":
            self.register_button = QPushButton("注册管理员")
            self.register_button.clicked.connect(self.show_admin_register)
            button_layout.addWidget(self.register_button)
        elif self.allowed_role != "admin":
            self.register_button = QPushButton("注册")
            self.register_button.clicked.connect(self.show_register)
            button_layout.addWidget(self.register_button)
        button_layout.addWidget(self.login_button)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def login(self):
        """登录处理"""
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        
        if not username or not password:
            QMessageBox.warning(self, "警告", "请输入用户名和密码！")
            return
        
        user = self.data_manager.get_user_by_username(username)
        if not user:
            QMessageBox.warning(self, "错误", "用户名不存在！")
            return
        
        if user.get("password") != password:
            QMessageBox.warning(self, "错误", "密码错误！")
            return
        
        # 检查角色限制
        if self.allowed_role is not None:
            if user.get("role") != self.allowed_role:
                role_name = "管理员" if self.allowed_role == "admin" else "普通用户"
                QMessageBox.warning(self, "错误", f"此登录窗口仅允许{role_name}登录！")
                return
        
        if user.get("role") == "user" and not user.get("approved", False):
            QMessageBox.warning(self, "提示", "您的账号尚未被管理员批准，请等待审核！")
            return
        
        self.current_user = user
        self.accept()
    
    def show_register(self):
        """显示用户注册对话框"""
        dialog = RegisterDialog(self.data_manager, self)
        if dialog.exec_() == QDialog.Accepted:
            QMessageBox.information(self, "成功", "注册成功！请等待管理员批准。")
    
    def show_admin_register(self):
        """显示管理员注册对话框"""
        dialog = AdminRegisterDialog(self.data_manager, self)
        if dialog.exec_() == QDialog.Accepted:
            QMessageBox.information(self, "成功", "管理员注册成功！可以直接登录。")


class RegisterDialog(QDialog):
    """注册对话框"""
    
    def __init__(self, data_manager: DataManager, parent=None):
        super().__init__(parent)
        self.data_manager = data_manager
        self.setWindowTitle("用户注册")
        self.setModal(True)
        self.resize(400, 350)
        
        layout = QVBoxLayout()
        
        # 表单
        form_layout = QGridLayout()
        
        form_layout.addWidget(QLabel("用户名:"), 0, 0)
        self.username_input = QLineEdit()
        form_layout.addWidget(self.username_input, 0, 1)
        
        form_layout.addWidget(QLabel("密码:"), 1, 0)
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        form_layout.addWidget(self.password_input, 1, 1)
        
        form_layout.addWidget(QLabel("姓名:"), 2, 0)
        self.name_input = QLineEdit()
        form_layout.addWidget(self.name_input, 2, 1)
        
        form_layout.addWidget(QLabel("住址:"), 3, 0)
        self.address_input = QLineEdit()
        form_layout.addWidget(self.address_input, 3, 1)
        
        form_layout.addWidget(QLabel("手机:"), 4, 0)
        self.phone_input = QLineEdit()
        form_layout.addWidget(self.phone_input, 4, 1)
        
        form_layout.addWidget(QLabel("邮箱:"), 5, 0)
        self.email_input = QLineEdit()
        form_layout.addWidget(self.email_input, 5, 1)
        
        layout.addLayout(form_layout)
        
        # 按钮
        button_layout = QHBoxLayout()
        self.submit_button = QPushButton("提交")
        self.submit_button.clicked.connect(self.register)
        self.cancel_button = QPushButton("取消")
        self.cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(self.submit_button)
        button_layout.addWidget(self.cancel_button)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def register(self):
        """注册处理"""
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        name = self.name_input.text().strip()
        address = self.address_input.text().strip()
        phone = self.phone_input.text().strip()
        email = self.email_input.text().strip()
        
        if not username or not password:
            QMessageBox.warning(self, "警告", "用户名和密码不能为空！")
            return
        
        # 检查用户名是否已存在
        if self.data_manager.get_user_by_username(username):
            QMessageBox.warning(self, "错误", "用户名已存在！")
            return
        
        user_data = {
            "username": username,
            "password": password,
            "name": name,
            "address": address,
            "phone": phone,
            "email": email
        }
        
        try:
            self.data_manager.add_user(user_data)
            QMessageBox.information(self, "成功", "注册成功！请等待管理员批准。")
            self.accept()
        except ValueError as e:
            QMessageBox.warning(self, "错误", str(e))


class AdminRegisterDialog(QDialog):
    """管理员注册对话框"""
    
    def __init__(self, data_manager: DataManager, parent=None):
        super().__init__(parent)
        self.data_manager = data_manager
        self.setWindowTitle("管理员注册")
        self.setModal(True)
        self.resize(400, 350)
        
        layout = QVBoxLayout()
        
        # 表单
        form_layout = QGridLayout()
        
        form_layout.addWidget(QLabel("用户名:"), 0, 0)
        self.username_input = QLineEdit()
        form_layout.addWidget(self.username_input, 0, 1)
        
        form_layout.addWidget(QLabel("密码:"), 1, 0)
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        form_layout.addWidget(self.password_input, 1, 1)
        
        form_layout.addWidget(QLabel("姓名:"), 2, 0)
        self.name_input = QLineEdit()
        form_layout.addWidget(self.name_input, 2, 1)
        
        form_layout.addWidget(QLabel("住址:"), 3, 0)
        self.address_input = QLineEdit()
        form_layout.addWidget(self.address_input, 3, 1)
        
        form_layout.addWidget(QLabel("手机:"), 4, 0)
        self.phone_input = QLineEdit()
        form_layout.addWidget(self.phone_input, 4, 1)
        
        form_layout.addWidget(QLabel("邮箱:"), 5, 0)
        self.email_input = QLineEdit()
        form_layout.addWidget(self.email_input, 5, 1)
        
        layout.addLayout(form_layout)
        
        # 按钮
        button_layout = QHBoxLayout()
        self.submit_button = QPushButton("提交")
        self.submit_button.clicked.connect(self.register)
        self.cancel_button = QPushButton("取消")
        self.cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(self.submit_button)
        button_layout.addWidget(self.cancel_button)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def register(self):
        """注册处理"""
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        name = self.name_input.text().strip()
        address = self.address_input.text().strip()
        phone = self.phone_input.text().strip()
        email = self.email_input.text().strip()
        
        if not username or not password:
            QMessageBox.warning(self, "警告", "用户名和密码不能为空！")
            return
        
        admin_data = {
            "username": username,
            "password": password,
            "name": name,
            "address": address,
            "phone": phone,
            "email": email
        }
        
        try:
            self.data_manager.add_admin(admin_data)
            QMessageBox.information(self, "成功", "管理员注册成功！可以直接登录。")
            self.accept()
        except ValueError as e:
            QMessageBox.warning(self, "错误", str(e))

