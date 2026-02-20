
encoding = 'utf-8'
line_to_find = "INSERT INTO `delivery_points`"

try:
    with open('db/init.sql', 'r', encoding=encoding) as f:
        for i, line in enumerate(f):
            if line_to_find in line:
                print(f"Line {i+1}: {line.strip()}")
except Exception as e:
    print(e)
