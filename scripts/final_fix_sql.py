import re

def final_fix_sql_syntax(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    fixed_lines = []
    error_patterns = [
        (r"DEFAULT '管理员(?!,)", "DEFAULT '管理员',"),
        (r"DEFAULT '8(?!,)", "DEFAULT '8',"),
        (r"DEFAULT '0\.00(?!,)", "DEFAULT '0.00',"),
    ]

    for line in lines:
        new_line = line
        # Use regex to find and fix the missing quotes in DEFAULT '...
        # We match DEFAULT ' followed by any non-quote characters, and then a comma or end of string, 
        # but ONLY if there isn't a closing quote already.
        
        # Simpler approach: direct replacement for the known problematic lines found by scanner
        if "DEFAULT '管理?," in new_line:
            new_line = new_line.replace("DEFAULT '管理?,", "DEFAULT '管理员',")
        if "DEFAULT '8," in new_line:
            new_line = new_line.replace("DEFAULT '8,", "DEFAULT '8',")
        if "DEFAULT '0.00," in new_line:
            new_line = new_line.replace("DEFAULT '0.00,", "DEFAULT '0.00',")
            
        fixed_lines.append(new_line)

    with open(file_path, 'w', encoding='utf-8') as f:
        f.writelines(fixed_lines)

if __name__ == "__main__":
    final_fix_sql_syntax('e:/low-altitude-cold-chain/db/init.sql')
