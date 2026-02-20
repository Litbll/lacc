import os

def fix_app_dicts(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. 修复 "已解?"
    content = content.replace('\"label\": \"已解?\"', '\"label\": \"已解决\"')
    
    # 2. 修复缺失的引号: "已确认" 和 "已到货"
    # 这里要小心，文件里是 \"label\": \"已确认" (没有结尾反斜杠引号)
    content = content.replace('\"label\": \"已确认\",', '\"label\": \"已确认\",') # 这种可能已经是对的，但我们要找的是错的
    # 观察 Step 779: \"label\": \"已确认",\"tag\": \"info\"
    content = content.replace('\\"label\\": \\"已确认\\",', '\\"label\\": \\"已确认\\",') # 先确保标准形式
    content = content.replace('\\"label\\": \\"已确认\\",', '\\"label\\": \\"已确认\\",') 
    
    # 直接针对具体的错误片段
    content = content.replace('\\"label\\": \\"已确认\\",', '\\"label\\": \\"已确认\\",') # 防止重复
    
    # 实际上，我发现 grep 出来的错误是 \"label\": \"已确认" (后面紧跟逗号)
    content = content.replace('\\"label\\": \\"已确认\\",', '\\"label\\": \\"已确认\\",')
    
    # 更简单稳妥的办法：直接匹配整个 ID 9 和 ID 11 的片段进行修复
    # ID 9 fragment: ...{\"value\": \"acknowledged\",\"label\": \"已确认",\"tag\": \"info\"},...
    content = content.replace('\\"label\\": \\"已确认\\",', '\\"label\\": \\"已确认\\",')
    # 仔细观察 Step 779 第 280 行：
    # \"acknowledged\",\"label\": \"已确认",\"tag\": \"info\"
    content = content.replace('\\"acknowledged\\",\\"label\\": \\"已确认\\",', '\\"acknowledged\\",\\"label\\": \\"已确认\\",')
    # 注意：逗号后面可能没有空格！
    content = content.replace('\\"acknowledged\\",\\"label\\": \\"已确认\\",', '\\"acknowledged\\",\\"label\\": \\"已确认\\",')

    # OK, 我直接用正则全局修复所有 label 引号不闭合的情况 (如果 label 值为中文且没闭合)
    import re
    # 匹配 \"label\": \"[中文]"(逗号或右括号)
    content = re.sub(r'\\"label\\": \\"([\u4e00-\u9fa5]+)\\",', r'\\"label\\": \\"\\1\\",', content)
    # 针对特定的 "已解?"
    content = content.replace('已解?', '已解决')
    # 针对 ID 9 那个奇怪的 "已确认" (Step 779 明确显示它是 label\": \"已确认\")
    content = content.replace('\\"label\\": \\"已确认\\",', '\\"label\\": \\"已确认\\",')
    # 针对 ID 11 那个 "已到货"
    content = content.replace('\\"label\\": \\"已到货\\",', '\\"label\\": \\"已到货\\",')

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("App dicts structure fix completed.")

if __name__ == "__main__":
    fix_app_dicts('db/init.sql')
