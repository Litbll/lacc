import re
import os

def semantic_fix(file_path):
    with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
        content = f.read()

    # 1. 修复 departments (ID 6)
    content = re.sub(r"\(6,'[\ufffd?]+',NULL", "(6,'研发部',NULL", content)

    # 2. 修复 admin_accounts (ID 1 display_name)
    content = re.sub(r"\(1,'admin','[\ufffd?]+','admin'", "(1,'admin','系统管理员','admin'", content)

    # 3. 修复 roles (精确定位 ID)
    roles_replacements = {
        1: ("'super_admin','超级管理'", "'super_admin','超级管理员'"),
        2: ("'market_manager','市场部经'", "'market_manager','市场部经理'"),
        3: ("'market_staff','市场部员'", "'market_staff','市场部员工'"),
        4: ("'procurement_manager','采购部经'", "'procurement_manager','采购部经理'"),
        5: ("'procurement_staff','采购部员'", "'procurement_staff','采购部员工'"),
        6: ("'finance_manager','财务部经'", "'finance_manager','财务部经理'"),
        7: ("'finance_staff','财务部员'", "'finance_staff','财务部员工'"),
        8: ("'delivery_manager','配[\ufffd?]+理部主[\ufffd?]*'", "'delivery_manager','配送管理部主管'"),
        9: ("'delivery_staff','配[\ufffd?]+调度员'", "'delivery_staff','配送调度员'"),
    }
    for rid, (old, new) in roles_replacements.items():
        content = re.sub(fr"\({rid},{old}", f"({rid},{new}", content)

    # 4. 修复 app_dicts (针对 JSON label)
    dict_labels = {
        "配[\ufffd?]+中": "配送中",
        "已[\ufffd?]+达": "已送达",
        "在[\ufffd?]+": "在飞",
        "默[\ufffd?]+": "默认",
        "[\ufffd?]+量": "销量",
        "待[\ufffd?]+理": "待处理",
        "已确[\ufffd?]+": "已确认",
        "待[\ufffd?]+核": "待审核",
        "已[\ufffd?]+过": "已通过",
        "待[\ufffd?]+批": "待审批",
        "已[\ufffd?]+批": "已审批",
        "已到[\ufffd?]+": "已到货",
        "草[\ufffd?]+": "草稿",
        "进[\ufffd?]+中": "进行中",
        "[\ufffd?]+用": "启用", # 针对 'active'
    }
    for old, new in dict_labels.items():
        content = content.replace(f'"{old}"', f'"{new}"')
        content = content.replace(f"'{old}'", f"'{new}'")

    # 5. 修复 products (针对 description 中文截断)
    content = content.replace("甜度超", "甜度超高")
    content = content.replace("?甜?", "香甜可口")
    content = content.replace("浓郁果", "浓郁果香")
    content = content.replace("冰糖口", "冰糖口感")
    content = content.replace("冷链直", "冷链直达")
    content = content.replace("冷链锁", "冷链锁鲜")
    content = content.replace("虾肉Q", "虾肉Q弹")
    content = content.replace("即?刺身级", "即食刺身级")
    content = content.replace("巴氏?菌", "巴氏杀菌")
    content = content.replace("当日", "当日达")
    content = content.replace("浓?丝滑?添加", "浓郁丝滑无添加")
    content = content.replace("肉质细?", "肉质细腻")
    content = content.replace("健身必?", "健身必备")
    content = content.replace("酸甜?", "酸甜爽口")

    # 6. 地址修复
    content = content.replace("山东?", "山东省").replace("济南?", "济南市")
    content = content.replace("历城?", "历城区").replace("历下?", "历下区")

    # 7. 清理残留 FFFD
    content = content.replace('\ufffd', '')

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Semantic fix completed.")

if __name__ == "__main__":
    semantic_fix('db/init.sql')
