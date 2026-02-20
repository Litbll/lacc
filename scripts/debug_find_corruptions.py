import os

def debug_find(file_path):
    with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
        lines = f.readlines()
    
    found = False
    for i, line in enumerate(lines):
        # 寻找真正的问号，或者 Unicode 替换字符，或者看起来像乱码的模式
        if '?' in line or '\ufffd' in line:
            # 过滤掉注释中的合法问号（如果有）
            if 'INSERT INTO' in line or 'VALUES' in line:
                print(f"Line {i+1}: {line.strip()}")
                found = True
    
    if not found:
        print("No corruption markers (?, \ufffd) found in data lines.")

if __name__ == "__main__":
    debug_find('db/init.sql')
