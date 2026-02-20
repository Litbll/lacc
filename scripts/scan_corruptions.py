import re
import os

def scan_corruptions(file_path):
    corrupt_pattern = re.compile(r'[^\x00-\x7F\u4e00-\u9fa5，。？！（）“”：；、\s]+')
    # 另一种更直接的探测 \ufffd 的方式
    ufffd_pattern = re.compile(r'\ufffd|\?')

    results = []
    with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
        for line_num, line in enumerate(f, 1):
            if '\ufffd' in line or '?' in line:
                # 过滤掉注释和空行
                if line.strip() and not line.strip().startswith('--'):
                    results.append(f"Line {line_num}: {line.strip()}")

    with open('scripts/all_corruptions.txt', 'w', encoding='utf-8') as out:
        for res in results:
            out.write(res + '\n')

    print(f"扫描完成，共发现 {len(results)} 行潜在异常。结果已保存至 scripts/all_corruptions.txt")

if __name__ == "__main__":
    scan_corruptions('db/init.sql')
