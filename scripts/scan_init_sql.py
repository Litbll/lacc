import re

def find_sql_syntax_errors(file_path):
    errors = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for i, line in enumerate(f):
            # Check for DEFAULT ' without a closing ' before comma or end of line
            # Match: DEFAULT ' followed by non-quote characters, then a comma or end of line
            if re.search(r"DEFAULT '[^']*[,\r\n]", line) and not re.search(r"DEFAULT '[^']*'[,\r\n]", line):
                errors.append((i + 1, repr(line.strip())))
    return errors

if __name__ == "__main__":
    file_path = 'e:/low-altitude-cold-chain/db/init.sql'
    found_errors = find_sql_syntax_errors(file_path)
    with open('scripts/scan_results.txt', 'w', encoding='utf-8') as f:
        if found_errors:
            f.write("Found potential syntax errors:\n")
            for line_num, content in found_errors:
                f.write(f"Line {line_num}: {content}\n")
        else:
            f.write("No simple syntax errors found.\n")
