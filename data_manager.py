"""数据管理模块：负责用户、物品类型、物品的存储和加载"""
import os
import json
from typing import Dict, List, Any, Optional

# 数据文件路径
ADMINS_FILE = "admins.json"  # 管理员数据文件
USERS_FILE = "users.json"     # 普通用户数据文件
ITEM_TYPES_FILE = "item_types.json"
ITEMS_FILE = "items.json"

def load_json(file_path: str, default: Any = None) -> Any:
    """从 JSON 文件读取数据，出错时返回默认值"""
    if os.path.exists(file_path):
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"加载 {file_path} 出错: {e}")
    return default if default is not None else []

def save_json(file_path: str, data: Any):
    """将数据保存到 JSON 文件"""
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"保存 {file_path} 出错: {e}")

class DataManager:
    """数据管理器"""
    
    def __init__(self):
        self.admins = load_json(ADMINS_FILE, [])
        self.users = load_json(USERS_FILE, [])
        self.item_types = load_json(ITEM_TYPES_FILE, [])
        self.items = load_json(ITEMS_FILE, [])
        
        # 数据迁移：如果admins.json不存在但users.json中有管理员，进行迁移
        if not self.admins and self.users:
            # 检查users.json中是否有管理员
            admin_users = [u for u in self.users if u.get("role") == "admin"]
            if admin_users:
                # 迁移管理员到admins.json
                for admin in admin_users:
                    admin_copy = admin.copy()
                    admin_copy.pop("role", None)  # 移除role字段
                    self.admins.append(admin_copy)
                # 从users.json中移除管理员
                self.users = [u for u in self.users if u.get("role") != "admin"]
                self.save_admins()
                self.save_users()
        
        # 初始化默认管理员（如果不存在）
        if not self.admins:
            default_admin = {
                "id": 1,
                "username": "admin",
                "password": "admin123",  # 实际应用中应该加密
                "name": "管理员",
                "address": "",
                "phone": "",
                "email": ""
            }
            self.admins.append(default_admin)
            self.save_admins()
        
        # 初始化默认物品类型（如果不存在）
        if not self.item_types:
            default_types = [
                {
                    "id": 1,
                    "name": "食品",
                    "attributes": ["保质期", "数量"]
                },
                {
                    "id": 2,
                    "name": "书籍",
                    "attributes": ["作者", "出版社"]
                },
                {
                    "id": 3,
                    "name": "工具",
                    "attributes": ["品牌", "使用年限"]
                }
            ]
            self.item_types = default_types
            self.save_item_types()
    
    # 管理员相关方法
    def save_admins(self):
        """保存管理员数据"""
        save_json(ADMINS_FILE, self.admins)
    
    def get_admin_by_username(self, username: str) -> Optional[Dict]:
        """根据用户名获取管理员"""
        for admin in self.admins:
            if admin.get("username") == username:
                admin_dict = admin.copy()
                admin_dict["role"] = "admin"  # 添加角色标识
                return admin_dict
        return None

    def get_admin_by_id(self, admin_id: int) -> Optional[Dict]:
        """根据ID获取管理员"""
        for admin in self.admins:
            if admin.get("id") == admin_id:
                admin_dict = admin.copy()
                admin_dict["role"] = "admin"
                return admin_dict
        return None
    
    def add_admin(self, admin_data: Dict) -> int:
        """添加新管理员，返回管理员ID（无需审核）"""
        username = admin_data.get("username")
        
        # 只检查admins.json中是否已存在
        if self.get_admin_by_username(username):
            raise ValueError("管理员用户名已存在！")
        
        max_id = max([a.get("id", 0) for a in self.admins], default=0)
        admin_data["id"] = max_id + 1
        self.admins.append(admin_data)
        self.save_admins()
        return admin_data["id"]

    def update_admin(self, admin_id: int, admin_data: Dict) -> bool:
        """更新管理员信息（无审批逻辑）"""
        for admin in self.admins:
            if admin.get("id") == admin_id:
                admin_data["id"] = admin_id
                # 更新管理员信息
                admin.update(admin_data)
                self.save_admins()
                return True
        return False
    
    # 用户相关方法
    def save_users(self):
        """保存用户数据"""
        save_json(USERS_FILE, self.users)
    
    def get_user_by_username(self, username: str) -> Optional[Dict]:
        """根据用户名获取用户（包括管理员和普通用户）"""
        # 先检查管理员
        admin = self.get_admin_by_username(username)
        if admin:
            return admin
        # 再检查普通用户
        for user in self.users:
            if user.get("username") == username:
                user_dict = user.copy()
                user_dict["role"] = "user"  # 添加角色标识
                return user_dict
        return None
    
    def add_user(self, user_data: Dict) -> int:
        """添加新用户，返回用户ID"""
        username = user_data.get("username")
        
        # 只检查users.json中是否已存在
        for user in self.users:
            if user.get("username") == username:
                raise ValueError("用户名已存在！")
        
        max_id = max([u.get("id", 0) for u in self.users], default=0)
        user_data["id"] = max_id + 1
        user_data["approved"] = False  # 新用户默认未批准
        self.users.append(user_data)
        self.save_users()
        return user_data["id"]
    
    def delete_user(self, user_id: int) -> bool:
        """注销用户"""
        original_count = len(self.users)
        self.users = [u for u in self.users if u.get("id") != user_id]
        if len(self.users) < original_count:
            self.save_users()
            return True
        return False
    
    def get_all_users(self) -> List[Dict]:
        """获取所有用户（包括已批准和待批准的）"""
        return self.users.copy()
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """根据ID获取用户"""
        for user in self.users:
            if user.get("id") == user_id:
                user_dict = user.copy()
                user_dict["role"] = "user"
                return user_dict
        return None
    
    def update_user(self, user_id: int, user_data: Dict) -> bool:
        """更新用户信息"""
        for user in self.users:
            if user.get("id") == user_id:
                # 保留原有ID和approved状态
                user_data["id"] = user_id
                user_data["approved"] = user.get("approved", False)
                # 更新用户信息
                user.update(user_data)
                self.save_users()
                return True
        return False
    
    def approve_user(self, user_id: int) -> bool:
        """批准用户"""
        for user in self.users:
            if user.get("id") == user_id:
                user["approved"] = True
                self.save_users()
                return True
        return False
    
    def get_pending_users(self) -> List[Dict]:
        """获取待批准的用户列表"""
        return [u for u in self.users if not u.get("approved", False)]
    
    # 物品类型相关方法
    def save_item_types(self):
        """保存物品类型数据"""
        save_json(ITEM_TYPES_FILE, self.item_types)
    
    def get_item_type_by_id(self, type_id: int) -> Optional[Dict]:
        """根据ID获取物品类型"""
        for item_type in self.item_types:
            if item_type.get("id") == type_id:
                return item_type
        return None
    
    def add_item_type(self, name: str, attributes: List[str]) -> int:
        """添加新物品类型，返回类型ID"""
        max_id = max([t.get("id", 0) for t in self.item_types], default=0)
        new_type = {
            "id": max_id + 1,
            "name": name,
            "attributes": attributes
        }
        self.item_types.append(new_type)
        self.save_item_types()
        return new_type["id"]
    
    def update_item_type(self, type_id: int, name: str, attributes: List[str]) -> bool:
        """更新物品类型"""
        for item_type in self.item_types:
            if item_type.get("id") == type_id:
                item_type["name"] = name
                item_type["attributes"] = attributes
                self.save_item_types()
                return True
        return False
    
    # 物品相关方法
    def save_items(self):
        """保存物品数据"""
        save_json(ITEMS_FILE, self.items)
    
    def add_item(self, item_data: Dict) -> int:
        """添加新物品，返回物品ID"""
        max_id = max([i.get("id", 0) for i in self.items], default=0)
        item_data["id"] = max_id + 1
        # 如果没有指定owner_id，默认为None（表示系统物品）
        if "owner_id" not in item_data:
            item_data["owner_id"] = None
        self.items.append(item_data)
        self.save_items()
        return item_data["id"]
    
    def get_items_by_owner(self, owner_id: int) -> List[Dict]:
        """获取指定用户拥有的物品"""
        return [i for i in self.items if i.get("owner_id") == owner_id]
    
    def get_all_public_items(self) -> List[Dict]:
        """获取所有公开物品（包括有所有者和无所有者的）"""
        return self.items.copy()
    
    def transfer_item(self, item_id: int, new_owner_id: int) -> bool:
        """转移物品所有权（交易）"""
        for item in self.items:
            if item.get("id") == item_id:
                item["owner_id"] = new_owner_id
                self.save_items()
                return True
        return False
    
    def remove_item_from_system(self, item_id: int) -> bool:
        """从系统中删除物品（交易完成后）"""
        return self.delete_item(item_id)
    
    def delete_item(self, item_id: int) -> bool:
        """删除物品"""
        original_count = len(self.items)
        self.items = [i for i in self.items if i.get("id") != item_id]
        if len(self.items) < original_count:
            self.save_items()
            return True
        return False
    
    def search_items(self, type_id: Optional[int], keyword: str) -> List[Dict]:
        """搜索物品
        Args:
            type_id: 物品类型ID，None表示不限制类型
            keyword: 搜索关键词
        Returns:
            匹配的物品列表
        """
        results = self.items
        keyword_lower = keyword.lower().strip()
        
        # 先按类型过滤
        if type_id is not None:
            results = [i for i in results if i.get("type_id") == type_id]
        
        # 再按关键词过滤（在名称和说明中搜索）
        if keyword_lower:
            filtered = []
            for item in results:
                name = str(item.get("name", "")).lower()
                desc = str(item.get("description", "")).lower()
                if keyword_lower in name or keyword_lower in desc:
                    filtered.append(item)
            results = filtered
        
        return results

