import re

def check_column_counts(file_path):
    table_counts = {}
    current_table = None
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Find CREATE TABLE statements
    create_matches = re.finditer(r"CREATE TABLE `(.*?)` \((.*?)\) ENGINE", content, re.DOTALL)
    for match in create_matches:
        table_name = match.group(1)
        # Count non-constraint columns
        cols = match.group(2).split('\n')
        count = 0
        for col in cols:
            col = col.strip()
            if col and not col.startswith(('PRIMARY KEY', 'UNIQUE KEY', 'KEY', 'CONSTRAINT', 'FOREIGN KEY')):
                count += 1
        table_counts[table_name] = count

    # Find INSERT statements
    insert_matches = re.finditer(r"INSERT INTO `(.*?)` VALUES (.*?);", content, re.DOTALL)
    errors = []
    for match in insert_matches:
        table_name = match.group(1)
        expected = table_counts.get(table_name)
        if expected is None: continue
        
        values_str = match.group(2)
        # This is tricky because values can contain commas in strings
        # We need a basic parser for (val1, val2, ...), (val1, val2, ...)
        
        rows = []
        current_row = []
        in_string = False
        string_char = None
        escaped = False
        depth = 0
        buf = ""
        
        # Simple finite state machine to split rows and columns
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
                    if depth == 1: buf = "" # Start of row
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
                
        for i, row in enumerate(rows):
            if len(row) != expected:
                errors.append(f"Table `{table_name}` Row {i+1}: Expected {expected} columns, found {len(row)}. Content: {row}")

    with open('scripts/column_scan_results.txt', 'w', encoding='utf-8') as f:
        if errors:
            f.write("Column Mismatch Errors Found:\n")
            for err in errors:
                f.write(err + "\n")
        else:
            f.write("No column mismatches found.\n")

if __name__ == "__main__":
    check_column_counts('e:/low-altitude-cold-chain/db/init.sql')
