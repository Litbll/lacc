import re
import os

def regex_json_escape_fix(file_path):
    with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
        content = f.read()

    # 1. 修复 active 标签 (处理转义反斜杠)
    content = re.sub(r'\\"active\\",\s*\\"label\\":\s*\\"[\ufffd?]+\\"', '\\"active\\", \\"label\\": \\"启用\\"', content)
    
    # 2. 修复 unused 标签
    content = re.sub(r'\\"unused\\",\s*\\"label\\":\s*\\"[\ufffd?启用]+\\"', '\\"unused\\", \\"label\\": \\"未使用\\"', content)

    # 3. 修复 draft 标签
    content = re.sub(r'\\"draft\\",\s*\\"label\\":\s*\\"[\ufffd?草]+\\"', '\\"draft\\", \\"label\\": \\"草稿\\"', content)

    # 4. 修复 in_transit 标签
    content = re.sub(r'\\"in_transit\\",\s*\\"label\\":\s*\\"[\ufffd?配中]+\\"', '\\"in_transit\\", \\"label\\": \\"配送中\\"', content)

    # 5. 修复 delivered 标签
    content = re.sub(r'\\"delivered\\",\s*\\"label\\":\s*\\"[\ufffd?已达]+\\"', '\\"delivered\\", \\"label\\": \\"已送达\\"', content)

    # 6. 修复 in_flight 标签
    content = re.sub(r'\\"in_flight\\",\s*\\"label\\":\s*\\"[\ufffd?在]+\\"', '\\"in_flight\\", \\"label\\": \\"在飞\\"', content)

    # 7. 修复 product_sort 标签
    content = re.sub(r'\\"label\\":\s*\\"默[\ufffd?]+\\"', '\\"label\\": \\"默认\\"', content)
    content = re.sub(r'\\"label\\":\s*\\"[\\ufffd?]+量\\"', '\\"label\\": \\"销量\\"', content)

    # 8. 修复 role_data_scope 标签
    content = re.sub(r'\\"label\\":\s*\\"[\\ufffd?]+门\\"', '\\"label\\": \\"本部门\\"', content)

    # 9. 修复进行中等通用状态
    content = re.sub(r'\\"label\\":\s*\\"进[\ufffd?]+中\\"', '\\"label\\": \\"进行中\\"', content)
    content = re.sub(r'\\"label\\":\s*\\"已[\ufffd?]+过\\"', '\\"label\\": \\"已通过\\"', content)
    content = re.sub(r'\\"label\\":\s*\\"已[\ufffd?]+批\\"', '\\"label\\": \\"已审批\\"', content)
    content = re.sub(r'\\"label\\":\s*\\"已解[\ufffd?]+\\"', '\\"label\\": \\"已解决\\"', content)

    # 10. 修复 pending 标签
    content = re.sub(r'\\"pending\\",\s*\\"label\\":\s*\\"[\ufffd?待核理批]+\\"', '\\"pending\\", \\"label\\": \\"待处理\\"', content)
    # 针对 待审核/待审批 进行细化
    content = content.replace('\\"label\\": \\"待?核\\"', '\\"label\\": \\"待审核\\"')
    content = content.replace('\\"label\\": \\"待?批\\"', '\\"label\\": \\"待审批\\"')

    # 7. 全局清理角色名
    content = content.replace("'超级管理'", "'超级管理员'")

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Regex JSON Escape fix completed.")

if __name__ == "__main__":
    regex_json_escape_fix('db/init.sql')
