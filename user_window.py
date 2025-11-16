"""普通用户界面模块"""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QPushButton, QListWidget, QLineEdit, QTextEdit,
    QMessageBox, QLabel, QComboBox, QDialog, QCheckBox, QTabWidget, QRadioButton, QButtonGroup
)
from PyQt5.QtCore import Qt
from data_manager import DataManager


class EditProfileDialog(QDialog):
    """编辑个人信息对话框"""
    
    def __init__(self, data_manager: DataManager, current_user: dict, parent=None):
        super().__init__(parent)
        self.data_manager = data_manager
        self.current_user = current_user
        self.setWindowTitle("修改个人信息")
        self.setModal(True)
        self.resize(400, 350)
        
        layout = QVBoxLayout()
        
        # 表单
        form_layout = QGridLayout()
        
        form_layout.addWidget(QLabel("用户名:"), 0, 0)
        self.username_input = QLineEdit()
        self.username_input.setText(current_user.get("username", ""))
        self.username_input.setReadOnly(True)  # 用户名不可修改
        form_layout.addWidget(self.username_input, 0, 1)
        
        form_layout.addWidget(QLabel("密码:"), 1, 0)
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("留空则不修改密码")
        form_layout.addWidget(self.password_input, 1, 1)
        
        form_layout.addWidget(QLabel("姓名:"), 2, 0)
        self.name_input = QLineEdit()
        self.name_input.setText(current_user.get("name", ""))
        form_layout.addWidget(self.name_input, 2, 1)
        
        form_layout.addWidget(QLabel("住址:"), 3, 0)
        self.address_input = QLineEdit()
        self.address_input.setText(current_user.get("address", ""))
        form_layout.addWidget(self.address_input, 3, 1)
        
        form_layout.addWidget(QLabel("手机:"), 4, 0)
        self.phone_input = QLineEdit()
        self.phone_input.setText(current_user.get("phone", ""))
        form_layout.addWidget(self.phone_input, 4, 1)
        
        form_layout.addWidget(QLabel("邮箱:"), 5, 0)
        self.email_input = QLineEdit()
        self.email_input.setText(current_user.get("email", ""))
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
        """保存个人信息"""
        name = self.name_input.text().strip()
        address = self.address_input.text().strip()
        phone = self.phone_input.text().strip()
        email = self.email_input.text().strip()
        password = self.password_input.text().strip()
        
        user_data = {
            "username": self.current_user.get("username"),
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
            user_data["password"] = self.current_user.get("password", "")
        
        # 根据角色更新不同的数据源（管理员无审批状态）
        role = self.current_user.get("role")
        if role == "admin":
            ok = self.data_manager.update_admin(self.current_user.get("id"), user_data)
        else:
            ok = self.data_manager.update_user(self.current_user.get("id"), user_data)

        if ok:
            QMessageBox.information(self, "成功", "个人信息更新成功！")
            self.accept()
        else:
            QMessageBox.warning(self, "错误", "更新失败！")


class ItemDetailDialog(QDialog):
    """物品详细信息对话框"""
    
    def __init__(self, item: dict, data_manager: DataManager, parent=None):
        super().__init__(parent)
        self.item = item
        self.data_manager = data_manager
        self.setWindowTitle("物品详细信息")
        self.setModal(True)
        self.resize(500, 400)
        
        layout = QVBoxLayout()
        
        # 详细信息文本
        detail_text = QTextEdit()
        detail_text.setReadOnly(True)
        
        # 构建详细信息文本
        details = []
        details.append("=" * 50)
        details.append("物品详细信息")
        details.append("=" * 50)
        details.append("")
        
        details.append(f"物品ID：{item.get('id', '')}")
        details.append(f"物品名称：{item.get('name', '')}")
        details.append(f"物品说明：{item.get('description', '')}")
        details.append(f"所在地址：{item.get('address', '')}")
        details.append(f"联系人手机：{item.get('phone', '')}")
        details.append(f"联系人邮箱：{item.get('email', '')}")
        details.append("")
        
        # 物品类型
        type_id = item.get("type_id")
        if type_id:
            item_type = data_manager.get_item_type_by_id(type_id)
            if item_type:
                details.append(f"物品类型：{item_type.get('name', '')}")
                details.append("")
                # 类型特有属性
                attributes = item_type.get("attributes", [])
                if attributes:
                    details.append("类型特有属性：")
                    for attr in attributes:
                        attr_value = item.get(attr, "")
                        details.append(f"  {attr}：{attr_value}")
                    details.append("")
        
        # 所有者信息
        owner_id = item.get("owner_id")
        if owner_id:
            owner = data_manager.get_user_by_id(owner_id)
            if owner:
                details.append(f"所有者：{owner.get('username', '未知')}")
            else:
                details.append("所有者：未知")
        else:
            details.append("所有者：系统")
        
        detail_text.setPlainText("\n".join(details))
        layout.addWidget(detail_text)
        
        # 关闭按钮
        close_button = QPushButton("关闭")
        close_button.clicked.connect(self.accept)
        layout.addWidget(close_button)
        
        self.setLayout(layout)


class TradeDialog(QDialog):
    """物品交易对话框"""
    
    def __init__(self, data_manager: DataManager, item: dict, current_user: dict, parent=None):
        super().__init__(parent)
        self.data_manager = data_manager
        self.item = item
        self.current_user = current_user
        self.setWindowTitle("物品交易")
        self.setModal(True)
        self.resize(400, 300)
        
        layout = QVBoxLayout()
        
        # 物品信息
        info_label = QLabel("交易物品信息：")
        info_label.setStyleSheet("font-weight: bold;")
        layout.addWidget(info_label)
        
        item_info = QTextEdit()
        item_info.setReadOnly(True)
        item_info.setMaximumHeight(100)
        item_info.setPlainText(f"物品名称：{item.get('name', '')}\n物品说明：{item.get('description', '')}")
        layout.addWidget(item_info)
        
        # 交易选项
        options_label = QLabel("是否已经联系当事人完成物品交易")
        options_label.setStyleSheet("font-weight: bold;")
        layout.addWidget(options_label)
        
        self.button_group = QButtonGroup()
        self.transfer_radio = QRadioButton("是，转移所有权")
        self.transfer_radio.setChecked(True)
        self.button_group.addButton(self.transfer_radio, 0)
        layout.addWidget(self.transfer_radio)
        
        self.remove_radio = QRadioButton("是，从系统移除")
        self.button_group.addButton(self.remove_radio, 1)
        layout.addWidget(self.remove_radio)
        
        # 确认信息
        confirm_label = QLabel("确认交易：")
        confirm_label.setStyleSheet("font-weight: bold;")
        layout.addWidget(confirm_label)
        
        owner_id = item.get("owner_id")
        if owner_id:
            owner = data_manager.get_user_by_id(owner_id)
            owner_name = owner.get("username", "未知") if owner else "未知"
            confirm_text = QLabel(f"您将获得物品的所有权（原所有者：{owner_name}）")
        else:
            confirm_text = QLabel("您将获得物品的所有权（原所有者：系统）")
        layout.addWidget(confirm_text)
        
        # 按钮
        button_layout = QHBoxLayout()
        self.confirm_button = QPushButton("确认交易")
        self.confirm_button.clicked.connect(self.confirm_trade)
        self.cancel_button = QPushButton("取消")
        self.cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(self.confirm_button)
        button_layout.addWidget(self.cancel_button)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def confirm_trade(self):
        """确认交易"""
        current_user_id = self.current_user.get("id")
        item_id = self.item.get("id")

        if self.remove_radio.isChecked():
            # 从系统中删除物品
            if self.data_manager.remove_item_from_system(item_id):
                QMessageBox.information(self, "成功", "交易完成！物品已从系统中删除。")
                self.accept()
            else:
                QMessageBox.warning(self, "错误", "交易失败！")
        else:
            # 转移所有权
            if self.data_manager.transfer_item(item_id, current_user_id):
                # 更新状态为已联系完成物品交易
                self.item["status"] = "已联系完成物品交易"
                self.data_manager.save_items()
                QMessageBox.information(self, "成功", "交易完成！物品所有权已转移给您。")
                self.accept()
            else:
                QMessageBox.warning(self, "错误", "交易失败！")


class AddItemDialog(QDialog):
    """添加物品对话框"""
    
    def __init__(self, data_manager: DataManager, current_user: dict, parent=None):
        super().__init__(parent)
        self.data_manager = data_manager
        # 保存当前用户，避免添加物品时出现所有者为空导致异常
        self.current_user = current_user
        self.setWindowTitle("添加物品")
        self.setModal(True)
        self.resize(500, 500)
        
        layout = QVBoxLayout()
        
        # 物品类型选择
        type_layout = QHBoxLayout()
        type_layout.addWidget(QLabel("物品类型:"))
        self.type_combo = QComboBox()
        for item_type in self.data_manager.item_types:
            self.type_combo.addItem(item_type.get("name"), item_type.get("id"))
        self.type_combo.currentIndexChanged.connect(self.on_type_changed)
        type_layout.addWidget(self.type_combo)
        layout.addLayout(type_layout)
        
        # 公共信息
        layout.addWidget(QLabel("公共信息:"))
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("物品名称")
        layout.addWidget(self.name_input)
        
        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("物品说明")
        self.description_input.setMaximumHeight(80)
        layout.addWidget(self.description_input)
        
        self.address_input = QLineEdit()
        self.address_input.setPlaceholderText("物品所在地址")
        layout.addWidget(self.address_input)
        
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("联系人手机")
        layout.addWidget(self.phone_input)
        
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("邮箱")
        layout.addWidget(self.email_input)
        
        # 动态属性区域
        self.attributes_layout = QVBoxLayout()
        self.attributes_widget = QWidget()
        self.attributes_widget.setLayout(self.attributes_layout)
        layout.addWidget(self.attributes_widget)
        
        # 初始化属性输入
        self.attribute_inputs = {}
        # 初始化时触发类型改变事件，创建属性输入框
        if self.type_combo.count() > 0:
            self.on_type_changed(0)
        
        # 按钮
        button_layout = QHBoxLayout()
        self.add_button = QPushButton("添加")
        self.add_button.clicked.connect(self.add_item)
        self.cancel_button = QPushButton("取消")
        self.cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(self.add_button)
        button_layout.addWidget(self.cancel_button)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def on_type_changed(self, index):
        """当物品类型改变时，更新属性输入框"""
        # 清除旧的属性输入框
        for i in reversed(range(self.attributes_layout.count())):
            item = self.attributes_layout.itemAt(i)
            if item:
                widget = item.widget()
                if widget:
                    widget.deleteLater()
                else:
                    # 如果是布局，也需要清理
                    layout = item.layout()
                    if layout:
                        while layout.count():
                            child = layout.takeAt(0)
                            if child.widget():
                                child.widget().deleteLater()
        
        self.attribute_inputs = {}
        
        # 获取选中的类型
        type_id = self.type_combo.currentData()
        if type_id:
            item_type = self.data_manager.get_item_type_by_id(type_id)
            if item_type:
                attributes = item_type.get("attributes", [])
                if attributes:
                    # 添加标题标签
                    title_label = QLabel("类型特有属性:")
                    self.attributes_layout.addWidget(title_label)
                    # 添加属性输入框
                    for attr in attributes:
                        attr_layout = QHBoxLayout()
                        attr_label = QLabel(f"{attr}:")
                        attr_input = QLineEdit()
                        attr_input.setPlaceholderText(f"请输入{attr}")
                        attr_layout.addWidget(attr_label)
                        attr_layout.addWidget(attr_input)
                        attr_widget = QWidget()
                        attr_widget.setLayout(attr_layout)
                        self.attributes_layout.addWidget(attr_widget)
                        self.attribute_inputs[attr] = attr_input
    
    def add_item(self):
        """添加物品"""
        type_id = self.type_combo.currentData()
        name = self.name_input.text().strip()
        description = self.description_input.toPlainText().strip()
        address = self.address_input.text().strip()
        phone = self.phone_input.text().strip()
        email = self.email_input.text().strip()
        
        if not name:
            QMessageBox.warning(self, "警告", "物品名称不能为空！")
            return
        
        # 构建物品数据
        item_data = {
            "type_id": type_id,
            "name": name,
            "description": description,
            "address": address,
            "phone": phone,
            "email": email
        }
        
        # 添加类型特有属性
        for attr_name, attr_input in self.attribute_inputs.items():
            item_data[attr_name] = attr_input.text().strip()
        
        # 设置物品所有者
        item_data["owner_id"] = self.current_user.get("id")
        
        self.data_manager.add_item(item_data)
        QMessageBox.information(self, "成功", "物品添加成功！")
        self.accept()


class UserWindow(QWidget):
    """普通用户主窗口"""
    
    def __init__(self, data_manager: DataManager, current_user: dict, show_refresh_button=True,
                 show_profile_tab=True, show_my_items_tab=True, show_all_items_tab=True):
        super().__init__()
        self.data_manager = data_manager
        self.current_user = current_user
        self.show_refresh_button = show_refresh_button
        # 搜索状态标志
        self.my_search_active = False
        self.my_last_results = None
        self.all_search_active = False
        self.all_last_results = None
        self.setWindowTitle("物品复活系统")
        self.resize(900, 600)
        
        layout = QVBoxLayout()
        
        # 标题
        title_label = QLabel(f"欢迎，{current_user.get('username')}")
        title_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title_label)
        
        # 标签页
        self.tabs = QTabWidget()
        
        # 个人信息标签页
        if show_profile_tab:
            profile_tab = self.create_profile_tab()
            self.tabs.addTab(profile_tab, "个人信息")
        
        # 我的物品标签页
        if show_my_items_tab:
            my_items_tab = self.create_my_items_tab()
            self.tabs.addTab(my_items_tab, "我的物品")
        
        # 浏览所有物品标签页
        if show_all_items_tab:
            all_items_tab = self.create_all_items_tab()
            self.tabs.addTab(all_items_tab, "浏览物品")
        
        layout.addWidget(self.tabs)
        
        self.setLayout(layout)
    
    def create_profile_tab(self):
        """创建个人信息标签页"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        info_label = QLabel("个人信息")
        info_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(info_label)
        
        # 显示个人信息
        self.profile_text = QTextEdit()
        self.profile_text.setReadOnly(True)
        layout.addWidget(self.profile_text)
        
        # 按钮
        button_layout = QHBoxLayout()
        edit_profile_button = QPushButton("修改个人信息")
        edit_profile_button.clicked.connect(self.edit_profile)
        refresh_profile_button = QPushButton("刷新")
        refresh_profile_button.clicked.connect(self.refresh_profile)
        button_layout.addWidget(edit_profile_button)
        button_layout.addWidget(refresh_profile_button)
        layout.addLayout(button_layout)
        
        tab.setLayout(layout)
        self.refresh_profile()
        return tab
    
    def create_my_items_tab(self):
        """创建我的物品标签页"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        # 搜索区域
        search_layout = QHBoxLayout()
        search_layout.addWidget(QLabel("物品类型:"))
        self.my_type_combo = QComboBox()
        self.my_type_combo.addItem("全部类型", None)
        for item_type in self.data_manager.item_types:
            self.my_type_combo.addItem(item_type.get("name"), item_type.get("id"))
        search_layout.addWidget(self.my_type_combo)
        # 类型搜索输入与按钮（按类型名称快速定位）
        self.my_type_search_input = QLineEdit()
        self.my_type_search_input.setPlaceholderText("输入类型名称搜索")
        search_layout.addWidget(self.my_type_search_input)
        my_type_search_button = QPushButton("搜索类型")
        my_type_search_button.clicked.connect(self.search_type_for_my)
        search_layout.addWidget(my_type_search_button)
        
        search_layout.addWidget(QLabel("关键词:"))
        self.my_search_input = QLineEdit()
        self.my_search_input.setPlaceholderText("输入关键词搜索我的物品")
        search_layout.addWidget(self.my_search_input)
        
        search_button = QPushButton("搜索")
        search_button.clicked.connect(self.search_my_items)
        search_layout.addWidget(search_button)
        
        layout.addLayout(search_layout)
        
        # 物品列表（支持多选）
        self.my_list_widget = QListWidget()
        self.my_list_widget.setAlternatingRowColors(True)
        self.my_list_widget.setSelectionMode(QListWidget.ExtendedSelection)
        layout.addWidget(self.my_list_widget)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        add_button = QPushButton("添加物品")
        add_button.clicked.connect(self.add_item)
        delete_button = QPushButton("删除选中物品")
        delete_button.clicked.connect(self.delete_my_item)
        delete_all_button = QPushButton("批量删除")
        delete_all_button.clicked.connect(self.delete_selected_my_items)
        
        button_layout.addWidget(add_button)
        button_layout.addWidget(delete_button)
        button_layout.addWidget(delete_all_button)
        
        if self.show_refresh_button:
            refresh_button = QPushButton("刷新")
            refresh_button.clicked.connect(self._refresh_my_items_button)
            button_layout.addWidget(refresh_button)
        
        layout.addLayout(button_layout)
        
        tab.setLayout(layout)
        self.refresh_my_items()
        return tab
    
    def create_all_items_tab(self):
        """创建浏览所有物品标签页"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        # 搜索区域
        search_layout = QHBoxLayout()
        search_layout.addWidget(QLabel("物品类型:"))
        self.all_type_combo = QComboBox()
        self.all_type_combo.addItem("全部类型", None)
        for item_type in self.data_manager.item_types:
            self.all_type_combo.addItem(item_type.get("name"), item_type.get("id"))
        search_layout.addWidget(self.all_type_combo)
        # 类型搜索输入与按钮（按类型名称快速定位）
        self.all_type_search_input = QLineEdit()
        self.all_type_search_input.setPlaceholderText("输入类型名称搜索")
        search_layout.addWidget(self.all_type_search_input)
        all_type_search_button = QPushButton("搜索类型")
        all_type_search_button.clicked.connect(self.search_type_for_all)
        search_layout.addWidget(all_type_search_button)
        
        search_layout.addWidget(QLabel("关键词:"))
        self.all_search_input = QLineEdit()
        self.all_search_input.setPlaceholderText("输入关键词搜索所有物品")
        search_layout.addWidget(self.all_search_input)
        
        search_button = QPushButton("搜索")
        search_button.clicked.connect(self.search_all_items)
        search_layout.addWidget(search_button)
        
        layout.addLayout(search_layout)
        
        # 物品列表（只读，不支持多选）
        self.all_list_widget = QListWidget()
        self.all_list_widget.setAlternatingRowColors(True)
        self.all_list_widget.setSelectionMode(QListWidget.SingleSelection)
        self.all_list_widget.itemDoubleClicked.connect(self.view_item_detail)
        layout.addWidget(self.all_list_widget)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        view_detail_button = QPushButton("查看详细信息")
        view_detail_button.clicked.connect(self.view_item_detail)
        trade_button = QPushButton("交易物品")
        trade_button.clicked.connect(self.trade_item)
        
        button_layout.addWidget(view_detail_button)
        button_layout.addWidget(trade_button)
        
        if self.show_refresh_button:
            refresh_button = QPushButton("刷新")
            refresh_button.clicked.connect(self._refresh_all_items_button)
            button_layout.addWidget(refresh_button)
        
        layout.addLayout(button_layout)
        
        tab.setLayout(layout)
        self.refresh_all_items()
        return tab
    
    def refresh_profile(self):
        """刷新个人信息显示"""
        user = self.current_user
        profile_info = []
        profile_info.append("=" * 50)
        profile_info.append("个人信息")
        profile_info.append("=" * 50)
        profile_info.append("")
        profile_info.append(f"用户名：{user.get('username', '')}")
        profile_info.append(f"姓名：{user.get('name', '')}")
        profile_info.append(f"住址：{user.get('address', '')}")
        profile_info.append(f"手机：{user.get('phone', '')}")
        profile_info.append(f"邮箱：{user.get('email', '')}")
        profile_info.append(f"状态：{'已批准' if user.get('approved', False) else '待审批'}")
        self.profile_text.setPlainText("\n".join(profile_info))
    
    def edit_profile(self):
        """编辑个人信息"""
        dialog = EditProfileDialog(self.data_manager, self.current_user, parent=self)
        if dialog.exec_() == QDialog.Accepted:
            # 更新当前用户信息
            user_id = self.current_user.get("id")
            updated_user = self.data_manager.get_user_by_id(user_id)
            if updated_user:
                self.current_user = updated_user
            self.refresh_profile()
    
    def refresh_my_items(self, display_items=None):
        """刷新我的物品列表"""
        self.my_list_widget.clear()
        
        if display_items is None:
            # 获取当前用户拥有的物品
            user_id = self.current_user.get("id")
            display_items = self.data_manager.get_items_by_owner(user_id)
        
        if not display_items:
            self.my_list_widget.addItem("暂无物品信息")
            return
        
        for item in display_items:
            self._add_item_to_list(self.my_list_widget, item)
    
    def search_my_items(self):
        """搜索我的物品"""
        type_id = self.my_type_combo.currentData()
        keyword = self.my_search_input.text().strip()
        
        # 先获取我的物品
        user_id = self.current_user.get("id")
        my_items = self.data_manager.get_items_by_owner(user_id)
        
        # 按类型过滤
        if type_id is not None:
            my_items = [i for i in my_items if i.get("type_id") == type_id]
        
        # 按关键词过滤
        if keyword:
            keyword_lower = keyword.lower()
            filtered = []
            for item in my_items:
                name = str(item.get("name", "")).lower()
                desc = str(item.get("description", "")).lower()
                if keyword_lower in name or keyword_lower in desc:
                    filtered.append(item)
            my_items = filtered
        
        # 标记搜索状态与缓存结果
        self.my_search_active = bool(keyword) or (type_id is not None)
        self.my_last_results = my_items if my_items else None
        self.refresh_my_items(my_items)
        if keyword and not my_items:
            QMessageBox.information(self, "搜索结果", "未找到匹配的物品")
    
    def delete_my_item(self):
        """删除我的物品（单个）"""
        row = self.my_list_widget.currentRow()
        if row < 0:
            QMessageBox.warning(self, "警告", "请选择要删除的物品！")
            return
        
        item_id = self._get_item_id_from_text(self.my_list_widget.item(row).text())
        if item_id is None:
            QMessageBox.warning(self, "错误", "无法解析物品ID！")
            return
        
        reply = QMessageBox.question(
            self, "确认删除", f"确定要删除该物品吗？",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            if self.data_manager.delete_item(item_id):
                QMessageBox.information(self, "成功", "物品删除成功！")
                self.refresh_my_items()
            else:
                QMessageBox.warning(self, "错误", "删除失败！")
    
    def delete_selected_my_items(self):
        """批量删除我的物品"""
        selected_items = self.my_list_widget.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "警告", "请选择要删除的物品！")
            return
        
        item_ids = []
        for item in selected_items:
            item_id = self._get_item_id_from_text(item.text())
            if item_id:
                item_ids.append(item_id)
        
        if not item_ids:
            QMessageBox.warning(self, "错误", "无法解析物品ID！")
            return
        
        reply = QMessageBox.question(
            self, "确认删除", f"确定要删除选中的 {len(item_ids)} 个物品吗？",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            success_count = 0
            for item_id in item_ids:
                if self.data_manager.delete_item(item_id):
                    success_count += 1
            
            if success_count > 0:
                QMessageBox.information(self, "成功", f"成功删除 {success_count} 个物品！")
                self.refresh_my_items()
            else:
                QMessageBox.warning(self, "错误", "删除失败！")
    
    def refresh_all_items(self, display_items=None):
        """刷新所有物品列表（只读）"""
        self.all_list_widget.clear()
        
        if display_items is None:
            display_items = self.data_manager.get_all_public_items()
        
        if not display_items:
            self.all_list_widget.addItem("暂无物品信息")
            return
        
        for item in display_items:
            self._add_item_to_list(self.all_list_widget, item, show_owner=True)
    
    def search_all_items(self):
        """搜索所有物品"""
        type_id = self.all_type_combo.currentData()
        keyword = self.all_search_input.text().strip()
        results = self.data_manager.search_items(type_id, keyword)
        # 标记搜索状态与缓存结果
        self.all_search_active = bool(keyword) or (type_id is not None)
        self.all_last_results = results if results else None
        self.refresh_all_items(results)
        if keyword and not results:
            QMessageBox.information(self, "搜索结果", "未找到匹配的物品")

    def _refresh_my_items_button(self):
        """根据搜索状态刷新我的物品"""
        if self.my_search_active:
            if self.my_last_results:
                self.refresh_my_items(self.my_last_results)
            else:
                # 搜索结果为空时，返回未搜索状态并显示全部
                self.my_search_active = False
                self.my_last_results = None
                self.refresh_my_items()
        else:
            self.refresh_my_items()

    def _refresh_all_items_button(self):
        """根据搜索状态刷新所有物品"""
        if self.all_search_active:
            if self.all_last_results:
                self.refresh_all_items(self.all_last_results)
            else:
                # 搜索结果为空时，返回未搜索状态并显示全部
                self.all_search_active = False
                self.all_last_results = None
                self.refresh_all_items()
        else:
            self.refresh_all_items()

    def search_type_for_my(self):
        """在“我的物品”页按类型名称搜索并定位类型下拉框"""
        keyword = self.my_type_search_input.text().strip()
        if not keyword:
            QMessageBox.information(self, "提示", "请输入类型名称关键词")
            return
        kw = keyword.lower()
        matched = [t for t in self.data_manager.item_types if kw in str(t.get("name", "")).lower()]
        if not matched:
            QMessageBox.information(self, "搜索结果", "未找到匹配的类型")
            return
        # 设置为第一个匹配类型
        target_id = matched[0].get("id")
        index = self.my_type_combo.findData(target_id)
        if index >= 0:
            self.my_type_combo.setCurrentIndex(index)
        # 触发物品搜索
        self.search_my_items()

    def search_type_for_all(self):
        """在“浏览物品”页按类型名称搜索并定位类型下拉框"""
        keyword = self.all_type_search_input.text().strip()
        if not keyword:
            QMessageBox.information(self, "提示", "请输入类型名称关键词")
            return
        kw = keyword.lower()
        matched = [t for t in self.data_manager.item_types if kw in str(t.get("name", "")).lower()]
        if not matched:
            QMessageBox.information(self, "搜索结果", "未找到匹配的类型")
            return
        # 设置为第一个匹配类型
        target_id = matched[0].get("id")
        index = self.all_type_combo.findData(target_id)
        if index >= 0:
            self.all_type_combo.setCurrentIndex(index)
        # 触发物品搜索
        self.search_all_items()
    
    def view_item_detail(self):
        """查看物品详细信息"""
        row = self.all_list_widget.currentRow()
        if row < 0:
            QMessageBox.warning(self, "警告", "请选择要查看的物品！")
            return
        
        item_id = self._get_item_id_from_text(self.all_list_widget.item(row).text())
        if item_id is None:
            QMessageBox.warning(self, "错误", "无法解析物品ID！")
            return
        
        # 查找物品
        item = None
        for i in self.data_manager.items:
            if i.get("id") == item_id:
                item = i
                break
        
        if not item:
            QMessageBox.warning(self, "错误", "物品不存在！")
            return
        
        # 显示详细信息对话框
        dialog = ItemDetailDialog(item, self.data_manager, parent=self)
        dialog.exec_()
    
    def trade_item(self):
        """交易物品"""
        row = self.all_list_widget.currentRow()
        if row < 0:
            QMessageBox.warning(self, "警告", "请选择要交易的物品！")
            return
        
        item_id = self._get_item_id_from_text(self.all_list_widget.item(row).text())
        if item_id is None:
            QMessageBox.warning(self, "错误", "无法解析物品ID！")
            return
        
        # 查找物品
        item = None
        for i in self.data_manager.items:
            if i.get("id") == item_id:
                item = i
                break
        
        if not item:
            QMessageBox.warning(self, "错误", "物品不存在！")
            return
        
        # 检查是否是自己的物品
        owner_id = item.get("owner_id")
        current_user_id = self.current_user.get("id")
        if owner_id == current_user_id:
            QMessageBox.warning(self, "提示", "这是您自己的物品，无需交易！")
            return
        
        dialog = TradeDialog(self.data_manager, item, self.current_user, parent=self)
        if dialog.exec_() == QDialog.Accepted:
            self.refresh_all_items()
            self.refresh_my_items()
    
    def _add_item_to_list(self, list_widget, item, show_owner=False):
        """将物品添加到列表"""
        item_id = item.get("id", "")
        name = item.get("name", "")
        description = item.get("description", "")
        address = item.get("address", "")
        phone = item.get("phone", "")
        email = item.get("email", "")
        
        # 获取类型名称
        type_id = item.get("type_id")
        type_name = "未知类型"
        if type_id:
            item_type = self.data_manager.get_item_type_by_id(type_id)
            if item_type:
                type_name = item_type.get("name")
        
        # 构建显示文本
        text = f"[{type_name}] ID:{item_id} | 名称:{name}"
        if description:
            text += f" | 说明:{description}"
        if address:
            text += f" | 地址:{address}"
        if phone:
            text += f" | 电话:{phone}"
        if email:
            text += f" | 邮箱:{email}"
        
        # 显示所有者信息
        if show_owner:
            owner_id = item.get("owner_id")
            if owner_id:
                # 查找所有者用户名
                owner = self.data_manager.get_user_by_id(owner_id)
                if owner:
                    text += f" | 所有者:{owner.get('username', '未知')}"
                else:
                    text += " | 所有者:未知"
            else:
                text += " | 所有者:系统"
        
        # 添加类型特有属性
        item_type = self.data_manager.get_item_type_by_id(type_id) if type_id else None
        if item_type:
            attributes = item_type.get("attributes", [])
            attr_texts = []
            for attr in attributes:
                attr_value = item.get(attr, "")
                if attr_value:
                    attr_texts.append(f"{attr}:{attr_value}")
            if attr_texts:
                text += " | " + ", ".join(attr_texts)
        
        list_widget.addItem(text)
    
    def _get_item_id_from_text(self, text):
        """从显示文本中提取物品ID"""
        try:
            item_id_str = text.split("ID:")[1].split("|")[0].strip()
            return int(item_id_str)
        except:
            return None
    
    def add_item(self):
        """添加物品"""
        dialog = AddItemDialog(self.data_manager, self.current_user, parent=self)
        if dialog.exec_() == QDialog.Accepted:
            self.refresh_my_items()

