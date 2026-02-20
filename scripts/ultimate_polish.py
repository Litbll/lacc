import os
import re

def ultimate_polish(file_path):
    with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
        content = f.read()

    # 1. 补全 products 描述残缺
    product_fixes = {
        "浓?丝滑?添加蔗糖": "浓郁丝滑无添加蔗糖",
        "健身必?": "健身必备",
        "酸甜?，即食零食蔬": "酸甜爽口，即食零食蔬",
        "新鲜翠绿，焯水即'": "新鲜翠绿，焯水即食'",
        "西兰花 2颗装','vegetable',12.8,400,'cold',4.3,165,2112,'新鲜翠绿，焯水即'": "西兰花 2颗装','vegetable',12.8,400,'cold',4.3,165,2112,'新鲜翠绿，焯水即食'",
        "手工制'": "手工制作'",
        "北海道吐司 200g','bakery',29.9,200,'normal',4.4,160,4784,'松软拉丝，早餐?'": "北海道吐司 200g','bakery',29.9,200,'normal',4.4,160,4784,'松软拉丝，早餐首选'",
    }
    for old, new in product_fixes.items():
        content = content.replace(old, new)

    # 2. 补全 app_dicts 残缺
    content = content.replace('\\"resolved\\", \\"label\\": \\"已解?\\"', '\\"resolved\\", \\"label\\": \\"已解决\\"')
    content = content.replace('"label": "已解?"', '"label": "已解决"')

    # 3. 补全 admin_accounts (如果之前没改好)
    content = content.replace("(1,'admin','系统管理", "(1,'admin','系统管理员")

    # 4. 彻底移除所有 Unicode 替换符
    content = content.replace('\ufffd', '')

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Ultimate polish completed.")

if __name__ == "__main__":
    ultimate_polish('db/init.sql')
