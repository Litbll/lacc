import os

def surgical_fix(file_path):
    with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
        content = f.read()

    # 1. 修正 active 状态的标签
    content = content.replace('\"value\": \"active\",\"label\": \"?\"', '\"value\": \"active\",\"label\": \"启用\"')
    
    # 2. 修正 unused 状态的标签 (之前可能被误改为了 启用)
    content = content.replace('\"value\": \"unused\",\"label\": \"启用\"', '\"value\": \"unused\",\"label\": \"未使用\"')
    content = content.replace('\"value\": \"unused\",\"label\": \"?用\"', '\"value\": \"unused\",\"label\": \"未使用\"')

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Surgical fix completed.")

if __name__ == "__main__":
    surgical_fix('db/init.sql')
