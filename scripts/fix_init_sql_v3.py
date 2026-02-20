import re

def fix_init_sql_v3(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Final cleanup
    content = re.sub(r'权限分[\ufffd?]+', '权限分配', content)
    content = re.sub(r'优惠[\ufffd?]+会员', '优惠券/会员', content) # Fix missing delimiter if any
    
    # Just in case
    content = content.replace("优惠?会员", "优惠券/会员")
    content = content.replace("权限分?", "权限分配")

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)

if __name__ == "__main__":
    fix_init_sql_v3('e:/low-altitude-cold-chain/db/init.sql')
