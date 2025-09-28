import sys, os, json
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QListWidget, QLineEdit, QInputDialog, QMessageBox, QLabel
)

DATA_FILE = "items.json"

def load_items():
    """从 JSON 文件读取物品列表，返回 list（出错时返回空列表）。"""
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
        except Exception as e:
            print("加载 JSON 出错:", e)
    return []

def save_items(items):
    """将物品列表保存到 JSON 文件。"""
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(items, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print("保存 JSON 出错:", e)

class RevivalApp(QWidget):
    """主窗口：显示物品列表，支持添加、删除、搜索、刷新。"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("物品复活系统")
        self.resize(700, 400)

        # 全局数据与当前显示, 搜索时 current_display != items
        self.items = load_items()
        self.current_display = self.items.copy()

        # UI
        main_layout = QVBoxLayout()

        # 搜索栏
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("输入关键词搜索物品（名称或描述）")
        self.search_button = QPushButton("搜索")
        self.search_button.clicked.connect(self.search_items)
        search_layout.addWidget(QLabel("搜索:"))
        search_layout.addWidget(self.search_input)
        search_layout.addWidget(self.search_button)
        main_layout.addLayout(search_layout)

        # 列表区域
        self.list_widget = QListWidget()
        main_layout.addWidget(self.list_widget)

        # 按钮栏
        btn_layout = QHBoxLayout()
        self.add_button = QPushButton("添加物品")
        self.add_button.clicked.connect(self.add_item)
        self.delete_button = QPushButton("删除物品")
        self.delete_button.clicked.connect(self.delete_item)
        self.refresh_button = QPushButton("刷新列表")
        # 不直接连接 refresh_list，使用专门槽
        self.refresh_button.clicked.connect(self.on_refresh_clicked)
        btn_layout.addWidget(self.add_button)
        btn_layout.addWidget(self.delete_button)
        btn_layout.addWidget(self.refresh_button)
        main_layout.addLayout(btn_layout)

        self.setLayout(main_layout)
        # 初始渲染
        self.refresh_list()

    def refresh_list(self, display_items=None):
        """
        刷新显示列表。
        display_items: 可选的显示列表（搜索结果）；若为 None 则显示 self.items
        """
        self.list_widget.clear()
        
        if isinstance(display_items, bool):
            display_items = None

        self.current_display = display_items if display_items is not None else self.items

        if not self.current_display:
            self.list_widget.addItem("暂无物品信息")
            return

        for item in self.current_display:
            _id = item.get("id", "")
            _name = item.get("name", "")
            _desc = item.get("desc", "")
            _contact = item.get("contact", "")
            self.list_widget.addItem(f"ID:{_id} | 名称:{_name} | 描述:{_desc} | 联系:{_contact}")

    def on_refresh_clicked(self):
        """刷新按钮槽：从文件重新加载全局数据并显示全部项。"""
        self.items = load_items()
        self.refresh_list()

    def add_item(self):
        """弹窗添加新物品并保存。"""
        name, ok = QInputDialog.getText(self, "添加物品", "物品名称:")
        if not ok or not name.strip():
            return
        desc, _ = QInputDialog.getText(self, "添加物品", "物品描述:")
        contact, _ = QInputDialog.getText(self, "添加物品", "联系人信息:")

        # 使用最大 id + 1 保证 id 唯一（即使之前删除过）
        max_id = max([it.get("id", 0) for it in self.items], default=0)
        new_item = {
            "id": max_id + 1,
            "name": name.strip(),
            "desc": desc.strip() if desc else "",
            "contact": contact.strip() if contact else ""
        }
        self.items.append(new_item)
        save_items(self.items)
        # 添加后显示全局数据
        self.refresh_list()

    def delete_item(self):
        """删除当前显示列表中选中的物品,支持搜索状态下删除"""
        row = self.list_widget.currentRow()
        if row < 0 or not self.current_display:
            QMessageBox.warning(self, "警告", "请选择要删除的物品！")
            return

        item_to_delete = self.current_display[row]
        reply = QMessageBox.question(
            self, "确认删除", f"确定要删除 ID {item_to_delete.get('id')} 吗？",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        # 全局删除：按 id 删除，避免索引错位
        del_id = item_to_delete.get("id")
        self.items = [it for it in self.items if it.get("id") != del_id]

        # 重新编号
        for idx, it in enumerate(self.items):
            it["id"] = idx + 1

        save_items(self.items)
        # 删除后回到全局列表显示
        self.refresh_list()

    def search_items(self):
        """根据关键词搜索（匹配 name 或 desc），显示搜索结果但不修改 self.items"""
        keyword = self.search_input.text().strip().lower()
        if not keyword:
            self.refresh_list()
            return
        results = [it for it in self.items
                if keyword in str(it.get("name", "")).lower() or keyword in str(it.get("desc", "")).lower()]
        if not results:
            QMessageBox.information(self, "搜索结果", "未找到匹配的物品")
        self.refresh_list(results)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = RevivalApp()
    window.show()
    sys.exit(app.exec_())
