"""管理员界面模块"""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QPushButton, QLineEdit, QTextEdit, QMessageBox,
    QLabel, QDialog, QTableWidget, QTableWidgetItem, QTabWidget,
    QComboBox, QListWidget
)
from data_manager import DataManager
from user_window import UserWindow
from user_window import EditProfileDialog, ItemDetailDialog, TradeDialog


class EditUserDialog(QDialog):
    """编辑用户信息对话框"""
    
    def __init__(self, data_manager: DataManager, user: dict, parent=None):
        super().__init__(parent)
        self.data_manager = data_manager
        self.user = user
        self.setWindowTitle("编辑用户信息")
        self.setModal(True)
        self.resize(400, 350)
        
        layout = QVBoxLayout()
        
        # 表单
        form_layout = QGridLayout()
        
        form_layout.addWidget(QLabel("用户名:"), 0, 0)
        self.username_input = QLineEdit()
        self.username_input.setText(user.get("username", ""))
        self.username_input.setReadOnly(True)  # 用户名不可修改
        form_layout.addWidget(self.username_input, 0, 1)
        
        form_layout.addWidget(QLabel("密码:"), 1, 0)
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("留空则不修改密码")
        form_layout.addWidget(self.password_input, 1, 1)
        
        form_layout.addWidget(QLabel("姓名:"), 2, 0)
        self.name_input = QLineEdit()
        self.name_input.setText(user.get("name", ""))
        form_layout.addWidget(self.name_input, 2, 1)
        
        form_layout.addWidget(QLabel("住址:"), 3, 0)
        self.address_input = QLineEdit()
        self.address_input.setText(user.get("address", ""))
        form_layout.addWidget(self.address_input, 3, 1)
        
        form_layout.addWidget(QLabel("手机:"), 4, 0)
        self.phone_input = QLineEdit()
        self.phone_input.setText(user.get("phone", ""))
        form_layout.addWidget(self.phone_input, 4, 1)
        
        form_layout.addWidget(QLabel("邮箱:"), 5, 0)
        self.email_input = QLineEdit()
        self.email_input.setText(user.get("email", ""))
        form_layout.addWidget(self.email_input, 5, 1)
        
        layout.addLayout(form_layout)
        
        # 按钮
        button_layout = QHBoxLayout()
        self.save_button = QPushButton("保存")
        self.save_button.clicked.connect(self.save)
        self.cancel_button = QPushButton("取消")
        self.cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.cancel_button)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def save(self):
        """保存用户信息"""
        name = self.name_input.text().strip()
        address = self.address_input.text().strip()
        phone = self.phone_input.text().strip()
        email = self.email_input.text().strip()
        password = self.password_input.text().strip()
        
        user_data = {
            "username": self.user.get("username"),
            "name": name,
            "address": address,
            "phone": phone,
            "email": email
        }
        
        # 如果输入了密码，则更新密码
        if password:
            user_data["password"] = password
        else:
            # 保留原密码
            user_data["password"] = self.user.get("password", "")
        
        if self.data_manager.update_user(self.user.get("id"), user_data):
            QMessageBox.information(self, "成功", "用户信息更新成功！")
            self.accept()
        else:
            QMessageBox.warning(self, "错误", "更新失败！")


class ItemTypeDialog(QDialog):
    """物品类型对话框（用于创建和编辑）"""
    
    def __init__(self, data_manager: DataManager, item_type=None, parent=None):
        super().__init__(parent)
        self.data_manager = data_manager
        self.item_type = item_type
        self.setWindowTitle("编辑物品类型" if item_type else "新建物品类型")
        self.setModal(True)
        self.resize(400, 300)
        
        layout = QVBoxLayout()
        
        # 类型名称
        name_layout = QHBoxLayout()
        name_layout.addWidget(QLabel("类型名称:"))
        self.name_input = QLineEdit()
        if item_type:
            self.name_input.setText(item_type.get("name", ""))
        name_layout.addWidget(self.name_input)
        layout.addLayout(name_layout)
        
        # 属性列表
        layout.addWidget(QLabel("属性列表（每行一个）:"))
        self.attributes_input = QTextEdit()
        if item_type:
            attributes = item_type.get("attributes", [])
            self.attributes_input.setPlainText("\n".join(attributes))
        layout.addWidget(self.attributes_input)
        
        # 按钮
        button_layout = QHBoxLayout()
        self.save_button = QPushButton("保存")
        self.save_button.clicked.connect(self.save)
        self.cancel_button = QPushButton("取消")
        self.cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.cancel_button)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def save(self):
        """保存物品类型"""
        name = self.name_input.text().strip()
        attributes_text = self.attributes_input.toPlainText().strip()
        
        if not name:
            QMessageBox.warning(self, "警告", "类型名称不能为空！")
            return
        
        attributes = [a.strip() for a in attributes_text.split("\n") if a.strip()]
        
        if self.item_type:
            # 更新
            type_id = self.item_type.get("id")
            if self.data_manager.update_item_type(type_id, name, attributes):
                QMessageBox.information(self, "成功", "物品类型更新成功！")
                self.accept()
            else:
                QMessageBox.warning(self, "错误", "更新失败！")
        else:
            # 新建
            self.data_manager.add_item_type(name, attributes)
            QMessageBox.information(self, "成功", "物品类型创建成功！")
            self.accept()


class AdminWindow(QWidget):
    """管理员主窗口"""
    
    def __init__(self, data_manager: DataManager, current_user: dict):
        super().__init__()
        self.data_manager = data_manager
        self.current_user = current_user
        self.setWindowTitle("物品复活系统 - 管理员")
        self.resize(900, 600)
        
        layout = QVBoxLayout()
        
        # 标题
        title_label = QLabel(f"欢迎，管理员 {current_user.get('username')}")
        title_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title_label)

        # 标签页
        self.tabs = QTabWidget()

        # 管理员个人信息标签页
        admin_profile_tab = QWidget()
        admin_profile_layout = QVBoxLayout()
        admin_info_title = QLabel("管理员个人信息")
        admin_info_title.setStyleSheet("font-size: 14px; font-weight: bold;")
        admin_profile_layout.addWidget(admin_info_title)
        self.admin_profile_text = QTextEdit()
        self.admin_profile_text.setReadOnly(True)
        admin_profile_layout.addWidget(self.admin_profile_text)
        admin_buttons = QHBoxLayout()
        edit_admin_button = QPushButton("修改个人信息")
        edit_admin_button.clicked.connect(self.edit_admin_profile)
        refresh_admin_button = QPushButton("刷新个人信息")
        refresh_admin_button.clicked.connect(self.refresh_admin_profile)
        admin_buttons.addWidget(edit_admin_button)
        admin_buttons.addWidget(refresh_admin_button)
        admin_profile_layout.addLayout(admin_buttons)
        admin_profile_tab.setLayout(admin_profile_layout)
        self.tabs.addTab(admin_profile_tab, "个人信息")
        # 初始化展示
        self.refresh_admin_profile()
        
        # 物品类型管理标签页
        type_tab = QWidget()
        type_layout = QVBoxLayout()
        type_button_layout = QHBoxLayout()
        add_type_button = QPushButton("新建物品类型")
        add_type_button.clicked.connect(self.add_item_type)
        type_button_layout.addWidget(add_type_button)
        # 添加类型搜索输入与按钮
        self.type_search_input = QLineEdit()
        self.type_search_input.setPlaceholderText("输入关键词搜索物品类型")
        type_button_layout.addWidget(self.type_search_input)
        search_type_button = QPushButton("搜索类型")
        search_type_button.clicked.connect(self.search_item_types)
        type_button_layout.addWidget(search_type_button)
        reset_type_button = QPushButton("重置")
        reset_type_button.clicked.connect(self.refresh_type_table)
        type_button_layout.addWidget(reset_type_button)
        type_layout.addLayout(type_button_layout)
        
        self.type_table = QTableWidget()
        self.type_table.setColumnCount(3)
        self.type_table.setHorizontalHeaderLabels(["ID", "类型名称", "属性"])
        self.type_table.horizontalHeader().setStretchLastSection(True)
        self.type_table.setSelectionBehavior(QTableWidget.SelectRows)
        type_layout.addWidget(self.type_table)
        
        type_button_layout2 = QHBoxLayout()
        edit_type_button = QPushButton("编辑选中类型")
        edit_type_button.clicked.connect(self.edit_item_type)
        type_button_layout2.addWidget(edit_type_button)
        type_layout.addLayout(type_button_layout2)
        
        type_tab.setLayout(type_layout)
        self.tabs.addTab(type_tab, "物品类型管理")
        
        # 用户审批标签页
        user_approve_tab = QWidget()
        user_approve_layout = QVBoxLayout()
        self.user_table = QTableWidget()
        self.user_table.setColumnCount(6)
        self.user_table.setHorizontalHeaderLabels(["ID", "用户名", "姓名", "住址", "手机", "邮箱"])
        self.user_table.horizontalHeader().setStretchLastSection(True)
        self.user_table.setSelectionBehavior(QTableWidget.SelectRows)
        user_approve_layout.addWidget(self.user_table)
        
        approve_button = QPushButton("批准选中用户")
        approve_button.clicked.connect(self.approve_user)
        user_approve_layout.addWidget(approve_button)
        
        user_approve_tab.setLayout(user_approve_layout)
        self.tabs.addTab(user_approve_tab, "用户审批")
        
        # 用户管理标签页（显示所有用户，可注销）
        user_manage_tab = QWidget()
        user_manage_layout = QVBoxLayout()
        
        info_label = QLabel("所有用户列表（包括已批准和待批准）")
        info_label.setStyleSheet("font-weight: bold;")
        user_manage_layout.addWidget(info_label)
        
        self.all_user_table = QTableWidget()
        self.all_user_table.setColumnCount(7)
        self.all_user_table.setHorizontalHeaderLabels(["ID", "用户名", "姓名", "住址", "手机", "邮箱", "状态"])
        self.all_user_table.horizontalHeader().setStretchLastSection(True)
        self.all_user_table.setSelectionBehavior(QTableWidget.SelectRows)
        user_manage_layout.addWidget(self.all_user_table)
        
        user_manage_buttons = QHBoxLayout()
        edit_user_button = QPushButton("修改选中用户")
        edit_user_button.clicked.connect(self.edit_user)
        delete_user_button = QPushButton("注销选中用户")
        delete_user_button.clicked.connect(self.delete_user)
        user_manage_buttons.addWidget(edit_user_button)
        user_manage_buttons.addWidget(delete_user_button)
        user_manage_layout.addLayout(user_manage_buttons)
        
        user_manage_tab.setLayout(user_manage_layout)
        self.tabs.addTab(user_manage_tab, "用户管理")
        
        # 物品管理标签页（直接显示物品列表与搜索，无子标签）
        item_manage_tab = QWidget()
        item_manage_layout = QVBoxLayout()

        # 搜索区域
        admin_search_layout = QHBoxLayout()
        admin_search_layout.addWidget(QLabel("物品类型:"))
        self.admin_all_type_combo = QTableWidgetItem  # placeholder to ensure import stays; replaced below
        self.admin_all_type_combo = QLineEdit  # placeholder (will be real combo); replaced below
        # 真实控件
        self.admin_all_type_combo = QComboBox()
        self.admin_all_type_combo.addItem("全部类型", None)
        for item_type in self.data_manager.item_types:
            self.admin_all_type_combo.addItem(item_type.get("name"), item_type.get("id"))
        admin_search_layout.addWidget(self.admin_all_type_combo)

        self.admin_all_type_search_input = QLineEdit()
        self.admin_all_type_search_input.setPlaceholderText("输入类型名称搜索")
        admin_search_layout.addWidget(self.admin_all_type_search_input)
        admin_type_search_button = QPushButton("搜索类型")
        admin_type_search_button.clicked.connect(self.admin_search_type_for_all)
        admin_search_layout.addWidget(admin_type_search_button)

        admin_search_layout.addWidget(QLabel("关键词:"))
        self.admin_all_search_input = QLineEdit()
        self.admin_all_search_input.setPlaceholderText("输入关键词搜索所有物品")
        admin_search_layout.addWidget(self.admin_all_search_input)
        admin_search_button = QPushButton("搜索")
        admin_search_button.clicked.connect(self.admin_search_all_items)
        admin_search_layout.addWidget(admin_search_button)
        item_manage_layout.addLayout(admin_search_layout)

        # 物品列表
        self.admin_all_list_widget = QListWidget()
        self.admin_all_list_widget.setAlternatingRowColors(True)
        self.admin_all_list_widget.setSelectionMode(QListWidget.SingleSelection)
        self.admin_all_list_widget.itemDoubleClicked.connect(self.admin_view_item_detail)
        item_manage_layout.addWidget(self.admin_all_list_widget)

        # 按钮区域
        admin_button_layout = QHBoxLayout()
        admin_view_detail_button = QPushButton("查看详细信息")
        admin_view_detail_button.clicked.connect(self.admin_view_item_detail)
        admin_trade_button = QPushButton("交易物品")
        admin_trade_button.clicked.connect(self.admin_trade_item)
        admin_refresh_button = QPushButton("刷新")
        admin_refresh_button.clicked.connect(self.admin_refresh_items_button)
        admin_button_layout.addWidget(admin_view_detail_button)
        admin_button_layout.addWidget(admin_trade_button)
        admin_button_layout.addWidget(admin_refresh_button)
        item_manage_layout.addLayout(admin_button_layout)

        item_manage_tab.setLayout(item_manage_layout)
        self.tabs.addTab(item_manage_tab, "物品管理")
        
        # 统计信息标签页
        stats_tab = QWidget()
        stats_layout = QVBoxLayout()
        
        stats_title = QLabel("系统统计信息")
        stats_title.setStyleSheet("font-size: 14px; font-weight: bold;")
        stats_layout.addWidget(stats_title)
        
        self.stats_text = QTextEdit()
        self.stats_text.setReadOnly(True)
        stats_layout.addWidget(self.stats_text)
        
        export_button = QPushButton("导出统计数据")
        export_button.clicked.connect(self.export_stats)
        stats_layout.addWidget(export_button)
        
        stats_tab.setLayout(stats_layout)
        self.tabs.addTab(stats_tab, "统计信息")
        
        layout.addWidget(self.tabs)
        
        # 底部全局刷新按钮移除，改为各标签页内的刷新/重置按钮
        # 仍保留初始化时的全局刷新以填充数据
        self.setLayout(layout)
        self.refresh_all()
        self.refresh_admin_profile()
    
    def refresh_all(self):
        """刷新所有数据"""
        self.refresh_type_table()
        self.refresh_user_table()
        self.refresh_all_user_table()
        self.refresh_stats()
        # 刷新物品管理列表（保持搜索状态）
        try:
            self.admin_refresh_items_button()
        except Exception:
            self.refresh_items_for_admin()

    def refresh_admin_profile(self):
        """刷新管理员个人信息（无审批状态）"""
        admin = self.current_user
        lines = []
        lines.append("=" * 50)
        lines.append("管理员个人信息")
        lines.append("=" * 50)
        lines.append("")
        lines.append(f"用户名：{admin.get('username', '')}")
        lines.append(f"姓名：{admin.get('name', '')}")
        lines.append(f"住址：{admin.get('address', '')}")
        lines.append(f"手机：{admin.get('phone', '')}")
        lines.append(f"邮箱：{admin.get('email', '')}")
        self.admin_profile_text.setPlainText("\n".join(lines))

    def edit_admin_profile(self):
        """编辑管理员个人信息"""
        admin_data = self.current_user.copy()
        admin_data["role"] = "admin"
        dialog = EditProfileDialog(self.data_manager, admin_data, parent=self)
        if dialog.exec_() == QDialog.Accepted:
            # 更新当前管理员信息
            admin_id = self.current_user.get("id")
            updated_admin = self.data_manager.get_admin_by_id(admin_id)
            if updated_admin:
                self.current_user = updated_admin
            self.refresh_admin_profile()

    # ===== 物品管理（管理员直显） =====
    def refresh_items_for_admin(self, display_items=None):
        """刷新管理员物品列表（只读）"""
        self.admin_all_list_widget.clear()
        if display_items is None:
            display_items = self.data_manager.get_all_public_items()
        if not display_items:
            self.admin_all_list_widget.addItem("暂无物品信息")
            return
        for item in display_items:
            self._add_item_to_admin_list(item)

    def admin_search_all_items(self):
        """管理员搜索所有物品"""
        type_id = self.admin_all_type_combo.currentData()
        keyword = self.admin_all_search_input.text().strip()
        results = self.data_manager.search_items(type_id, keyword)
        # 搜索状态缓存
        self.admin_search_active = bool(keyword) or (type_id is not None)
        self.admin_last_results = results if results else None
        self.refresh_items_for_admin(results)
        if keyword and not results:
            QMessageBox.information(self, "搜索结果", "未找到匹配的物品")

    def admin_refresh_items_button(self):
        """刷新为查看全部：清空搜索条件并显示所有物品"""
        # 清空搜索输入与状态
        try:
            # 还原类型为“全部类型”
            if self.admin_all_type_combo.count() > 0:
                self.admin_all_type_combo.setCurrentIndex(0)
            # 清空类型搜索与关键词搜索
            self.admin_all_type_search_input.clear()
            self.admin_all_search_input.clear()
        except Exception:
            pass
        self.admin_search_active = False
        self.admin_last_results = None
        # 刷新为全量
        self.refresh_items_for_admin()

    def admin_search_type_for_all(self):
        """管理员按类型名称搜索并定位类型下拉框"""
        keyword = self.admin_all_type_search_input.text().strip()
        if not keyword:
            QMessageBox.information(self, "提示", "请输入类型名称关键词")
            return
        kw = keyword.lower()
        matched = [t for t in self.data_manager.item_types if kw in str(t.get("name", "")).lower()]
        if not matched:
            QMessageBox.information(self, "搜索结果", "未找到匹配的类型")
            return
        target_id = matched[0].get("id")
        # 设置到下拉框
        for i in range(self.admin_all_type_combo.count()):
            if self.admin_all_type_combo.itemData(i) == target_id:
                self.admin_all_type_combo.setCurrentIndex(i)
                break

    def admin_view_item_detail(self):
        """管理员查看物品详细信息"""
        row = self.admin_all_list_widget.currentRow()
        if row < 0:
            QMessageBox.warning(self, "警告", "请选择一个物品！")
            return
        text = self.admin_all_list_widget.item(row).text()
        item_id = self._get_item_id_from_text(text)
        if item_id is None:
            QMessageBox.warning(self, "错误", "无法解析物品ID！")
            return
        item = next((i for i in self.data_manager.items if i.get("id") == item_id), None)
        if not item:
            QMessageBox.warning(self, "错误", "未找到该物品！")
            return
        dialog = ItemDetailDialog(item, self.data_manager, parent=self)
        dialog.exec_()

    def admin_trade_item(self):
        """管理员交易物品"""
        row = self.admin_all_list_widget.currentRow()
        if row < 0:
            QMessageBox.warning(self, "警告", "请选择一个物品！")
            return
        text = self.admin_all_list_widget.item(row).text()
        item_id = self._get_item_id_from_text(text)
        if item_id is None:
            QMessageBox.warning(self, "错误", "无法解析物品ID！")
            return
        item = next((i for i in self.data_manager.items if i.get("id") == item_id), None)
        if not item:
            QMessageBox.warning(self, "错误", "未找到该物品！")
            return
        dialog = TradeDialog(self.data_manager, item, self.current_user, parent=self)
        if dialog.exec_() == QDialog.Accepted:
            self.refresh_items_for_admin()

    def _add_item_to_admin_list(self, item):
        """将物品加入管理员列表（含所有者显示）"""
        # 构建显示文本同用户端：名称、类型、所有者
        type_obj = self.data_manager.get_item_type_by_id(item.get("type_id"))
        type_name = type_obj.get("name") if type_obj else "未知类型"
        owner_id = item.get("owner_id")
        if owner_id:
            owner = self.data_manager.get_user_by_id(owner_id)
            owner_name = owner.get("username", "未知") if owner else "未知"
            owner_text = f"所有者：{owner_name}"
        else:
            owner_text = "所有者：系统"
        display_text = f"ID：{item.get('id')} | 名称：{item.get('name', '')} | 类型：{type_name} | {owner_text}"
        self.admin_all_list_widget.addItem(display_text)

    def _get_item_id_from_text(self, text):
        """从列表文本中解析物品ID"""
        try:
            # 文本以 "ID：<num> |" 开头
            prefix = "ID："
            if text.startswith(prefix):
                rest = text[len(prefix):]
                id_part = rest.split("|")[0].strip()
                return int(id_part)
        except Exception:
            return None
        return None
    
    def refresh_type_table(self):
        """刷新物品类型表格"""
        self.type_table.setRowCount(len(self.data_manager.item_types))
        for row, item_type in enumerate(self.data_manager.item_types):
            self.type_table.setItem(row, 0, QTableWidgetItem(str(item_type.get("id"))))
            self.type_table.setItem(row, 1, QTableWidgetItem(item_type.get("name")))
            attributes = ", ".join(item_type.get("attributes", []))
            self.type_table.setItem(row, 2, QTableWidgetItem(attributes))
    
    def refresh_user_table(self):
        """刷新待审批用户表格"""
        pending_users = self.data_manager.get_pending_users()
        self.user_table.setRowCount(len(pending_users))
        for row, user in enumerate(pending_users):
            self.user_table.setItem(row, 0, QTableWidgetItem(str(user.get("id"))))
            self.user_table.setItem(row, 1, QTableWidgetItem(user.get("username")))
            self.user_table.setItem(row, 2, QTableWidgetItem(user.get("name", "")))
            self.user_table.setItem(row, 3, QTableWidgetItem(user.get("address", "")))
            self.user_table.setItem(row, 4, QTableWidgetItem(user.get("phone", "")))
            self.user_table.setItem(row, 5, QTableWidgetItem(user.get("email", "")))
    
    def refresh_all_user_table(self):
        """刷新所有用户表格"""
        all_users = self.data_manager.get_all_users()
        self.all_user_table.setRowCount(len(all_users))
        for row, user in enumerate(all_users):
            self.all_user_table.setItem(row, 0, QTableWidgetItem(str(user.get("id"))))
            self.all_user_table.setItem(row, 1, QTableWidgetItem(user.get("username")))
            self.all_user_table.setItem(row, 2, QTableWidgetItem(user.get("name", "")))
            self.all_user_table.setItem(row, 3, QTableWidgetItem(user.get("address", "")))
            self.all_user_table.setItem(row, 4, QTableWidgetItem(user.get("phone", "")))
            self.all_user_table.setItem(row, 5, QTableWidgetItem(user.get("email", "")))
            status = "已批准" if user.get("approved", False) else "待审批"
            self.all_user_table.setItem(row, 6, QTableWidgetItem(status))
    
    def add_item_type(self):
        """添加物品类型"""
        dialog = ItemTypeDialog(self.data_manager, parent=self)
        if dialog.exec_() == QDialog.Accepted:
            self.refresh_type_table()
    
    def edit_item_type(self):
        """编辑物品类型"""
        row = self.type_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "警告", "请选择要编辑的物品类型！")
            return
        
        type_id = int(self.type_table.item(row, 0).text())
        item_type = self.data_manager.get_item_type_by_id(type_id)
        if item_type:
            dialog = ItemTypeDialog(self.data_manager, item_type, parent=self)
            if dialog.exec_() == QDialog.Accepted:
                self.refresh_type_table()

    def search_item_types(self):
        """按关键词搜索物品类型（匹配名称或属性）"""
        keyword = self.type_search_input.text().strip()
        if not keyword:
            QMessageBox.information(self, "提示", "请输入关键词")
            return
        kw = keyword.lower()
        matched = []
        for t in self.data_manager.item_types:
            name = str(t.get("name", "")).lower()
            attrs = ",".join(t.get("attributes", [])).lower()
            if kw in name or kw in attrs:
                matched.append(t)
        # 使用匹配结果刷新表格
        self.type_table.setRowCount(len(matched))
        for row, item_type in enumerate(matched):
            self.type_table.setItem(row, 0, QTableWidgetItem(str(item_type.get("id"))))
            self.type_table.setItem(row, 1, QTableWidgetItem(item_type.get("name")))
            attributes = ", ".join(item_type.get("attributes", []))
            self.type_table.setItem(row, 2, QTableWidgetItem(attributes))
        if not matched:
            QMessageBox.information(self, "搜索结果", "未找到匹配的物品类型")
    
    def approve_user(self):
        """批准用户"""
        row = self.user_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "警告", "请选择要批准的用户！")
            return
        
        user_id = int(self.user_table.item(row, 0).text())
        if self.data_manager.approve_user(user_id):
            QMessageBox.information(self, "成功", "用户批准成功！")
            self.refresh_user_table()
            self.refresh_all_user_table()
        else:
            QMessageBox.warning(self, "错误", "批准失败！")
    
    def edit_user(self):
        """编辑用户信息"""
        row = self.all_user_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "警告", "请选择要编辑的用户！")
            return
        
        user_id = int(self.all_user_table.item(row, 0).text())
        user = self.data_manager.get_user_by_id(user_id)
        if not user:
            QMessageBox.warning(self, "错误", "用户不存在！")
            return
        
        dialog = EditUserDialog(self.data_manager, user, parent=self)
        if dialog.exec_() == QDialog.Accepted:
            self.refresh_all_user_table()
            self.refresh_user_table()
    
    def delete_user(self):
        """注销用户"""
        row = self.all_user_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "警告", "请选择要注销的用户！")
            return
        
        user_id = int(self.all_user_table.item(row, 0).text())
        username = self.all_user_table.item(row, 1).text()
        
        reply = QMessageBox.question(
            self, "确认注销", f"确定要注销用户 {username} 吗？此操作不可恢复！",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            if self.data_manager.delete_user(user_id):
                QMessageBox.information(self, "成功", f"用户 {username} 已被注销！")
                self.refresh_all_user_table()
                self.refresh_user_table()  # 同时刷新待审批列表
                self.refresh_stats()  # 刷新统计信息
            else:
                QMessageBox.warning(self, "错误", "注销失败！")
    
    def refresh_stats(self):
        """刷新统计信息"""
        stats_text = []
        stats_text.append("=" * 50)
        stats_text.append("系统统计信息")
        stats_text.append("=" * 50)
        stats_text.append("")
        
        # 用户统计
        all_users = self.data_manager.get_all_users()
        approved_users = [u for u in all_users if u.get("approved", False)]
        pending_users = [u for u in all_users if not u.get("approved", False)]
        
        stats_text.append(f"用户统计：")
        stats_text.append(f"  总用户数：{len(all_users)}")
        stats_text.append(f"  已批准用户：{len(approved_users)}")
        stats_text.append(f"  待审批用户：{len(pending_users)}")
        stats_text.append("")
        
        # 管理员统计
        admins_count = len(self.data_manager.admins)
        stats_text.append(f"管理员统计：")
        stats_text.append(f"  管理员总数：{admins_count}")
        stats_text.append("")
        
        # 物品类型统计
        types_count = len(self.data_manager.item_types)
        stats_text.append(f"物品类型统计：")
        stats_text.append(f"  物品类型总数：{types_count}")
        for item_type in self.data_manager.item_types:
            type_name = item_type.get("name", "")
            type_id = item_type.get("id", 0)
            type_items_count = len([i for i in self.data_manager.items if i.get("type_id") == type_id])
            stats_text.append(f"  - {type_name}：{type_items_count} 件")
        stats_text.append("")
        
        # 物品统计
        items_count = len(self.data_manager.items)
        stats_text.append(f"物品统计：")
        stats_text.append(f"  物品总数：{items_count}")
        stats_text.append("")
        
        # 系统信息
        stats_text.append("=" * 50)
        stats_text.append("数据文件：")
        stats_text.append("  - admins.json：管理员数据")
        stats_text.append("  - users.json：用户数据")
        stats_text.append("  - item_types.json：物品类型数据")
        stats_text.append("  - items.json：物品数据")
        
        self.stats_text.setPlainText("\n".join(stats_text))
    
    def export_stats(self):
        """导出统计数据"""
        from PyQt5.QtWidgets import QFileDialog
        import os
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出统计数据", "系统统计信息.txt", "文本文件 (*.txt);;所有文件 (*)"
        )
        
        if file_path:
            try:
                stats_content = self.stats_text.toPlainText()
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(stats_content)
                QMessageBox.information(self, "成功", f"统计数据已导出到：{file_path}")
            except Exception as e:
                QMessageBox.warning(self, "错误", f"导出失败：{str(e)}")

