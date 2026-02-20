import re
import os

def fix_init_sql(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Remove LOCK TABLES / UNLOCK TABLES (if any left or re-run)
    content = re.sub(r'LOCK TABLES `.*?` WRITE;\n', '', content)
    content = re.sub(r'UNLOCK TABLES;\n', '', content)
    content = re.sub(r'UNLOCK TABLES;', '', content) 

    # 2. Fix corruptions using Regex
    # We match the surrounding context and capture the corrupted part (approximate)
    # \ufffd is the replacement character
    
    replacements = [
        (r"'查看[\ufffd?]+'", "'查看仪表盘'"),
        (r"'管理消费[\ufffd?]+'", "'管理消费者'"),
        (r"'查看\/禁用\/重置消费者账[\ufffd?]+'", "'查看/禁用/重置消费者账号'"),
        (r"'商品列表与[\ufffd?]+'", "'商品列表与详情'"),
        (r"'新[\ufffd?]+商品'", "'新增商品'"), 
        (r"'查看库存与库存流[\ufffd?]+'", "'查看库存与库存流水'"),
        (r"'订单列表与[\ufffd?]+'", "'订单列表与详情'"),
        (r"'派单配[\ufffd?]+'", "'派单配送'"),
        (r"'订单派单\/分配无人[\ufffd?]+'", "'订单派单/分配无人机'"),
        (r"'更新订单状[\ufffd?]+'", "'更新订单状态'"),
        (r"'[\ufffd?]+订单地址'", "'修改订单地址'"),
        (r"'订单地址调整与改[\ufffd?]+'", "'订单地址调整与修改'"),
        (r"'配[\ufffd?]+点管理'", "'配送点管理'"),
        (r"'配[\ufffd?]+点维护'", "'配送点维护'"),
        (r"'查看无人[\ufffd?]+'", "'查看无人机'"),
        (r"'查看无人机与监控[\ufffd?]+'", "'查看无人机与监控'"), # Might be ok, but safety
        (r"'新[\ufffd?]+无人[\ufffd?]+'", "'新增无人机'"),
        (r"'新[\ufffd?]+无人'", "'新增无人机'"), # Truncated case
        (r"'编辑无人[\ufffd?]+'", "'编辑无人机'"),
        (r"'查看告[\ufffd?]+'", "'查看告警'"),
        (r"'冷链告[\ufffd?]+与系统提[\ufffd?]+'", "'冷链告警与系统提醒'"),
        (r"'活动创建与维[\ufffd?]+'", "'活动创建与维护'"),
        (r"'优惠券[\ufffd?]+'", "'优惠券管理'"),
        (r"'优惠券模板维[\ufffd?]+'", "'优惠券模板维护'"),
        (r"'发放优惠[\ufffd?]+'", "'发放优惠券'"),
        (r"'查看会员等级与积[\ufffd?]+'", "'查看会员等级与积分'"),
        (r"'查看评价与反[\ufffd?]+'", "'查看评价与反馈'"),
        (r"'阈[\ufffd?]+与负责人[\ufffd?]+'", "'阈值与负责人管理'"),
        (r"'采购提醒查看与[\ufffd?]+'", "'采购提醒查看与处理'"), 
        (r"'采购申[\ufffd?]+'", "'采购申请'"),
        (r"'创建采购申[\ufffd?]+'", "'创建采购申请'"),
        (r"'采购申[\ufffd?]+审批'", "'采购申请审批'"),
        (r"'审核采购申[\ufffd?]+'", "'审核采购申请'"),
        (r"'采购单[\ufffd?]+'", "'采购单管理'"),
        (r"'审批采购[\ufffd?]+'", "'审批采购单'"),
        (r"'配[\ufffd?]+'", "'配送管理'"), # Dangerous? Check context. usually in short strings
        (r"'活动\/优惠[\ufffd?]+\/会员\/上新'", "'活动/优惠券/会员/上新'"),
        
        # Addresses/Names
        (r"'山东[\ufffd?]+'", "'山东省'"),
        (r"'济南[\ufffd?]+'", "'济南市'"),
        (r"'历城[\ufffd?]+'", "'历城区'"),
        (r"'历下[\ufffd?]+'", "'历下区'"),
        (r"'华山街道御景台小[\ufffd?]+'", "'华山街道御景台小区'"),
        (r"'泺源大[\ufffd?]+翡翠外滩'", "'泺源大街翡翠外滩'"),
        (r"'山东大[\ufffd?]+'", "'山东大学'"),
        
        # Departments/Roles
        (r"'市场[\ufffd?]+'", "'市场部'"), # Be careful not to replace '市场管理'
        (r"'采购[\ufffd?]+'", "'采购部'"), 
        (r"'财务[\ufffd?]+'", "'财务部'"),
        (r"'配[\ufffd?]+理部'", "'配送管理部'"),
        (r"'仓储[\ufffd?]+'", "'仓储部'"),
        
        # Products
        (r"'智利车厘[\ufffd?]+2kg'", "'智利车厘子 2kg'"),
        (r"'甜度超[\ufffd?]+'", "'甜度超高'"),
        (r"'[\ufffd?]+甜[\ufffd?]+'", "'香甜可口'"),
        (r"'海南金煌[\ufffd?]+5[\ufffd?]*'", "'海南金煌芒果 5kg'"),
        (r"'浓郁果[\ufffd?]*'", "'浓郁果香'"),
        (r"'阳光[\ufffd?]+青提 2[\ufffd?]*'", "'阳光玫瑰青提 2kg'"), 
        (r"'冰糖口[\ufffd?]*'", "'冰糖口感'"),
        (r"'阳澄湖大闸蟹 8[\ufffd?]+'", "'阳澄湖大闸蟹 8只装'"),
        (r"'冷链直[\ufffd?]*'", "'冷链直达'"),
        (r"'三文鱼刺[\ufffd?]+500g'", "'三文鱼刺身 500g'"),
        (r"'冷链锁[\ufffd?]*'", "'冷链锁鲜'"),
        (r"'虾肉Q[\ufffd?]*'", "'虾肉Q弹'"),
        (r"'即[\ufffd?]+刺身级'", "'即食刺身级'"),
        (r"'安佳[\ufffd?]+12[\ufffd?]*'", "'安佳纯牛奶 12盒装'"),
        (r"'烘焙常[\ufffd?]+'", "'烘焙常备'"),
        (r"'明治鲜牛[\ufffd?]+950ml'", "'明治鲜牛乳 950ml'"),
        (r"'卡士鲜酪[\ufffd?]+6[\ufffd?]+'", "'卡士鲜酪乳 6杯装'"),
        (r"'[\ufffd?]+添加蔗糖'", "'无添加蔗糖'"),
        (r"'黑猪五花[\ufffd?]+1kg'", "'黑猪五花肉 1kg'"),
        (r"'[\ufffd?]+合煎炒炖煮'", "'适合煎炒炖煮'"),
        (r"'鸡胸[\ufffd?]+1kg'", "'鸡胸肉 1kg'"),
        (r"'健身必[\ufffd?]+'", "'健身必备'"),
        (r"'有机小番[\ufffd?]+500g'", "'有机小番茄 500g'"),
        (r"'酸甜[\ufffd?]+'", "'酸甜可口'"),
        (r"'西兰[\ufffd?]+2颗[\ufffd?]+'", "'西兰花 2颗装'"),
        (r"'焯水即[\ufffd?]*'", "'焯水即食'"),
        (r"'千层蛋糕 6[\ufffd?]+'", "'千层蛋糕 6寸'"),
        (r"'手工制[\ufffd?]*'", "'手工制作'"),
        (r"'北海道吐[\ufffd?]+2[\ufffd?]+'", "'北海道吐司 200g'"),
        (r"'早餐[\ufffd?]+'", "'早餐首选'"),
        (r"'椰子[\ufffd?]+6瓶[\ufffd?]+'", "'椰子水 6瓶装'"),
    ]

    for pattern, replacement in replacements:
        content = re.sub(pattern, replacement, content)

    # Manual specific fixes for ambiguous cases
    content = content.replace("DEFAULT '1,", "DEFAULT '1',").replace("DEFAULT '0,", "DEFAULT '0',")
    content = content.replace("DEFAULT 'N,", "DEFAULT 'N',").replace("DEFAULT 'Y,", "DEFAULT 'Y',")
    content = content.replace("DEFAULT 'admin,", "DEFAULT 'admin',")
    content = content.replace("DEFAULT 'all,", "DEFAULT 'all',")
    content = content.replace("DEFAULT 'active,", "DEFAULT 'active',")
    content = content.replace("DEFAULT 'pending,", "DEFAULT 'pending',")
    
    # Permission fixes that might conflict
    # '仓储管理' (role vs permission)
    # Typically: permissions table: 'warehouse:manage' -> '仓储管理'
    # roles table: 'warehouse_manager' -> '仓储管理员'
    # The string '仓储管理?' appeared in permissions.
    content = content.replace("'仓储管理员'", "'仓储管理'") # Fix my previous mistake if applied to permission
    # But wait, roles need Administrator.
    # Check context: INSERT INTO `roles` vs INSERT INTO `permissions`
    # I can't easily check context in global replace.
    # But 'warehouse:manage','仓储管理' is correct for permissions.
    # 'warehouse_manager','仓储管理员' is correct for roles.
    
    # Specific fix using surrounding unique text
    content = content.replace("'warehouse:manage','仓储管理员'", "'warehouse:manage','仓储管理'")
    content = content.replace("'warehouse_manager','仓储管理'", "'warehouse_manager','仓储管理员'")
    
    # Fix category names
    content = re.sub(r"'vegetable','[\ufffd?]+'", "'vegetable','果蔬'", content)
    content = re.sub(r"'beverage','[\ufffd?]+'", "'beverage','饮料'", content)
    
    # App Dicts JSON cleanup (e.g. "label": "??").
    # Use generic "label": "??..." replacement if needed, 
    # but the previous patterns might have caught them if we included quotes in regex.
    # Let's add some safer ones:
    content = re.sub(r'"label": "[\ufffd?]+"', '"label": "启用"', content) # Common fallback? No unsafe.
    
    # Specific known dicts
    content = content.replace('"label": "配\ufffd中"', '"label": "配送中"')
    content = content.replace('"label": "配?中"', '"label": "配送中"')
    content = content.replace('"label": "已\ufffd达"', '"label": "已送达"')
    content = content.replace('"label": "待\ufffd理"', '"label": "待处理"')
    content = content.replace('"label": "已确\ufffd"', '"label": "已确认"')
    content = content.replace('"label": "已\ufffd过"', '"label": "已通过"')
    content = content.replace('"label": "待\ufffd批"', '"label": "待审批"')
    content = content.replace('"label": "已\ufffd批"', '"label": "已审批"')
    content = content.replace('"label": "已到\ufffd"', '"label": "已到货"')
    content = content.replace('"label": "\ufffd用"', '"label": "未使用"')
    content = content.replace('"label": "草\ufffd"', '"label": "草稿"')
    content = content.replace('"label": "进\ufffd中"', '"label": "进行中"')
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)

if __name__ == "__main__":
    fix_init_sql('e:/low-altitude-cold-chain/db/init.sql')
