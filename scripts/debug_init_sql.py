def debug_init_sql(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        for i, line in enumerate(f):
            if "dashboard:read" in line:
                print(f"Line {i+1}: {repr(line)}")
                break

if __name__ == "__main__":
    debug_init_sql('e:/low-altitude-cold-chain/db/init.sql')
