import re

def fix_column_mismatches(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Fix cold_chain_alerts unescaped quotes
    # Pattern: 'Temperature ... out of range (0.0C - 8.0C')
    # Change to: 'Temperature ... out of range (0.0C - 8.0C\')
    content = content.replace("8.0C')", "8.0C\\')")

    # 2. Fix app_dicts split JSON values
    # This is more complex because it's a multi-value INSERT.
    # We look for the INSERT INTO `app_dicts` block.
    
    def fix_app_dicts_line(match):
        table_name = "app_dicts"
        values_str = match.group(1)
        
        # We need to parse rows manually to handle the split strings
        # A simple split by '),(' is often enough but let's be careful.
        # Given we know it's app_dicts and has 4 columns: (id, key, items_json, updated_at)
        
        # Actually, let's use a regex to find values that should be joined.
        # Values like '{"...": "..."', '"...": "..."}'
        # We want to replace "','" with "," BUT only inside what should be the items_json column.
        
        # Better approach: parse the rows, and for each row, if len > 4, join inner elements.
        fixed_rows = []
        
        # Basic parser for rows
        in_string = False
        string_char = None
        escaped = False
        depth = 0
        buf = ""
        rows = []
        current_row = []
        
        for char in values_str:
            if escaped:
                buf += char
                escaped = False
                continue
            if char == '\\':
                buf += char
                escaped = True
                continue
            if char in ("'", '"'):
                if not in_string:
                    in_string = True
                    string_char = char
                elif char == string_char:
                    in_string = False
                    string_char = None
                buf += char
            elif not in_string:
                if char == '(':
                    depth += 1
                    if depth == 1: buf = ""
                    else: buf += char
                elif char == ')':
                    depth -= 1
                    if depth == 0:
                        current_row.append(buf.strip())
                        rows.append(current_row)
                        current_row = []
                    else: buf += char
                elif char == ',' and depth == 1:
                    current_row.append(buf.strip())
                    buf = ""
                else:
                    buf += char
            else:
                buf += char
        
        for row in rows:
            if len(row) > 4:
                # Merge row[2] to row[-2]
                id_val = row[0]
                key_val = row[1]
                json_parts = row[2:-1]
                updated_at = row[-1]
                
                # Strip leading/trailing quotes from each part and join with comma
                # items_json should be wrapped in single quotes
                new_json = []
                for p in json_parts:
                    if p.startswith("'") and p.endswith("'"):
                        new_json.append(p[1:-1])
                    else:
                        new_json.append(p)
                merged_json = "'" + ",".join(new_json) + "'"
                fixed_rows.append(f"({id_val},{key_val},{merged_json},{updated_at})")
            else:
                fixed_rows.append("(" + ",".join(row) + ")")
                
        return "INSERT INTO `app_dicts` VALUES " + ",".join(fixed_rows) + ";"

    content = re.sub(r"INSERT INTO `app_dicts` VALUES (.*?);", fix_app_dicts_line, content, flags=re.DOTALL)

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)

if __name__ == "__main__":
    fix_column_mismatches('e:/low-altitude-cold-chain/db/init.sql')
