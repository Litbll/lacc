import re
import os

def regex_json_fix(file_path):
    with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
        content = f.read()

    # 1. 修复 active 标签 (忽略空格)
    content = re.sub(r'"value":\s*"active",\s*"label":\s*"[\ufffd?]+"', '"value": "active", "label": "启用"', content)
    
    # 2. 修复 unused 标签
    content = re.sub(r'"value":\s*"unused",\s*"label":\s*"[\ufffd?启用]+"', '"value": "unused", "label": "未使用"', content)

    # 3. 修复 draft 标签
    content = re.sub(r'"value":\s*"draft",\s*"label":\s*"[\ufffd?草]+"', '"value": "draft", "label": "草稿"', content)

    # 4. 修复 in_transit 标签
    content = re.sub(r'"value":\s*"in_transit",\s*"label":\s*"[\ufffd?配中]+"', '"value": "in_transit", "label": "配送中"', content)

    # 5. 修复 delivered 标签
    content = re.sub(r'"value":\s*"delivered",\s*"label":\s*"[\ufffd?已达]+"', '"value": "delivered", "label": "已送达"', content)

    # 6. 修复 pending 标签（有的可能是 待处理，有的可能是 待审批）
    # 我们先做宽泛修复
    content = content.replace('"label": "待?理"', '"label": "待处理"')
    content = content.replace('"label": "待?批"', '"label": "待审批"')

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Regex JSON fix completed.")

if __name__ == "__main__":
    regex_json_fix('db/init.sql')
