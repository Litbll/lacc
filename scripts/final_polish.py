import os

def final_polish(file_path):
    with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
        content = f.read()

    # 1. 强制角色修复 - 使用更直接的替换
    role_map = [
        ("'super_admin','超级管理'", "'super_admin','超级管理员'"),
        ("'market_manager','市场部经'", "'market_manager','市场部经理'"),
        ("'market_staff','市场部员'", "'market_staff','市场部员工'"),
        ("'procurement_manager','采购部经'", "'procurement_manager','采购部经理'"),
        ("'procurement_staff','采购部员'", "'procurement_staff','采购部员工'"),
        ("'finance_manager','财务部经'", "'finance_manager','财务部经理'"),
        ("'finance_staff','财务部员'", "'finance_staff','财务部员工'"),
        ("'warehouse_manager','仓储管理'", "'warehouse_manager','仓储管理员'"),
    ]
    for old, new in role_map:
        content = content.replace(old, new)

    # 2. 描述修复
    desc_map = [
        ("可管理?门", "可管理本部门"),
        ("活动执?、上新", "活动执行、上新"),
        ("??批采?", "审批采购申请"),
        ("审批采购?", "审批采购申请"),
        ("配?负责人", "配送负责人"),
        ("配?任", "配送任务"),
        ("异常?", "异常处理"),
        ("?看与导出", "查看与导出"),
        ("财务?", "财务核算"),
        ("对账与日常财务?", "对账与日常财务核算"),
    ]
    for old, new in desc_map:
        content = content.replace(old, new)

    # 3. 字典全量 label 修复
    dict_map = {
        '\"配?中\"': '\"配送中\"',
        '\"已?达\"': '\"已送达\"',
        '\"在?\"': '\"在飞\"',
        '\"默?\"': '\"默认\"',
        '\"?量\"': '\"销量\"',
        '\"待?理\"': '\"待处理\"',
        '\"已确?\"': '\"已确认\"',
        '\"待?核\"': '\"待审核\"',
        '\"已?过\"': '\"已通过\"',
        '\"待?批\"': '\"待审批\"',
        '\"已?批\"': '\"已审批\"',
        '\"已到?\"': '\"已到货\"',
        '\"草?\"': '\"草稿\"',
        '\"进?中\"': '\"进行中\"',
        '\"?用\"': '\"启用\"',
    }
    for old, new in dict_map.items():
        content = content.replace(old, new)

    # 4. 补充产品与分类
    product_map = [
        ("新鲜有机?", "新鲜有机蔬果"),
        ("甜度超", "甜度超高"),
        ("?甜?", "酸甜适中"),
        ("浓郁果", "浓郁果香"),
        ("冰糖口", "冰糖口味"),
        ("冷链直", "冷链直达"),
        ("冷链锁", "冷链锁鲜"),
        ("虾肉Q", "虾肉Q弹"),
        ("即?刺身级", "即食刺身级"),
        ("巴氏?菌", "巴氏杀菌"),
        ("当日", "当日达"),
        ("肉质细?", "肉质细腻"),
        ("?合煎炒", "适合煎炒"),
    ]
    for old, new in product_map:
        content = content.replace(old, new)

    # 5. 清理残留的所有问号（如果它们夹在中文中间）
    # 但由于 SQL 可能有合法的 ?，我们只处理特定模式
    content = content.replace("", "")

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Final polish completed.")

if __name__ == "__main__":
    final_polish('db/init.sql')
