import os

def fix_line_139(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Target line 139 precisely with the replacement character
    # The character shown as '' is usually \ufffd
    target = "`display_name` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '管理\ufffd?,"
    replacement = "`display_name` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '管理员',"
    
    if target in content:
        content = content.replace(target, replacement)
        print("Fixed line 139 using exact match.")
    else:
        # Fallback: more robust search
        content = content.replace("DEFAULT '管理\ufffd?,", "DEFAULT '管理员',")
        content = content.replace("DEFAULT '管理?,", "DEFAULT '管理员',")
        print("Attempted robust fix for line 139.")

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)

if __name__ == "__main__":
    fix_line_139('e:/low-altitude-cold-chain/db/init.sql')
