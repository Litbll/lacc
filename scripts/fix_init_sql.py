import re
import os

def fix_init_sql(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Remove LOCK TABLES / UNLOCK TABLES
    content = re.sub(r'LOCK TABLES `.*?` WRITE;\n', '', content)
    content = re.sub(r'UNLOCK TABLES;\n', '', content)
    content = re.sub(r'UNLOCK TABLES;', '', content) # In case of no newline at end

    # 2. Fix corruptions
    replacements = {
        # Addresses
        "'山东'": "'山东省'",
        "'济南'": "'济南市'",
        "'历城'": "'历城区'",
        "'历下'": "'历下区'",
        "'华山街道御景台小'": "'华山街道御景台小区'",
        "'泺源大?翡翠外滩'": "'泺源大街翡翠外滩'",
        "'山东大'": "'山东大学'",
        
        # Departments
        "'市场'": "'市场部'",
        "'采购'": "'采购部'",
        "'财务'": "'财务部'",
        "'配?管理部'": "'配送管理部'", # Catch partial
        "'配??理部'": "'配送管理部'", 
        "'仓储'": "'仓储部'",
        "'??'": "'综合部'", # Guessing for department 6 based on context (market, procurement, finance, delivery, warehouse... usually HR/Admin/General)
        
        # Accounts/Roles
        "'管理?'": "'管理员'",
        "'系统管理'": "'系统管理员'",
        "'超级管理'": "'超级管理员'",
        "'市场部经'": "'市场部经理'",
        "'市场部员'": "'市场部员工'",
        "'采购部经'": "'采购部经理'",
        "'采购部员'": "'采购部员工'",
        "'财务部经'": "'财务部经理'",
        "'财务部员'": "'财务部员工'",
        "'配?管理部主?'": "'配送管理部主管'",
        "'配??理部主?'": "'配送管理部主管'",
        "'配?调度员'": "'配送调度员'",
        "'仓储管理'": "'仓储管理员'",
        "'拥有全部权限'": "'拥有全部权限'", # Seems ok but let's be sure
        
        # App Dicts
        "'全部'": "'全部'",
        "'? '": "'启用'", # Often '?' -> '启用' in status context? checking context 'active' tag 'success'
         # Wait, line 293: 'active', 'label': '??' -> '启用'
         # Actually looking at dicts, the corruption is inside JSON text which is messy.
         # Let's target specific known bad strings from the view
        
        # Fixes based on "view_file" lines validation
        
        # Dicts:
        "'\"label\": \"?\"'": "'\"label\": \"启用\"'", # status active
        "'\"label\": \"停用\"'": "'\"label\": \"停用\"'", # status inactive (seems ok?)
        "'\"label\": \"配?中\"'": "'\"label\": \"配送中\"'",
        "'\"label\": \"已?达\"'": "'\"label\": \"已送达\"'",
        "'\"label\": \"默?\"'": "'\"label\": \"默认\"'",
        "'\"label\": \"?量\"'": "'\"label\": \"销量\"'",
        "'\"label\": \"?门\"'": "'\"label\": \"本部门\"'",
        "'\"label\": \"待?理\"'": "'\"label\": \"待处理\"'",
        "'\"label\": \"已确?\"'": "'\"label\": \"已确认\"'",
        "'\"label\": \"待?核\"'": "'\"label\": \"待审核\"'",
        "'\"label\": \"已?过\"'": "'\"label\": \"已通过\"'",
        "'\"label\": \"待?批\"'": "'\"label\": \"待审批\"'",
        "'\"label\": \"已?批\"'": "'\"label\": \"已审批\"'",
        "'\"label\": \"已到?\"'": "'\"label\": \"已到货\"'",
        "'\"label\": \"?用\"'": "'\"label\": \"未使用\"'",
        "'\"label\": \"草?\"'": "'\"label\": \"草稿\"'",
        "'\"label\": \"进?中\"'": "'\"label\": \"进行中\"'",
        
        # Products
        "'智利车厘?2kg'": "'智利车厘子 2kg'",
        "'甜度超'": "'甜度超高'",
        "'?甜?'": "'香甜可口'",
        "'海南金煌?5'": "'海南金煌芒果 5kg'", # Guessing 5kg or 5斤
        "'海南金煌?5?'": "'海南金煌芒果 5kg'",
        "'浓郁果'": "'浓郁果香'",
        "'阳光?青提 2'": "'阳光玫瑰青提 2kg'",
        "'冰糖口'": "'冰糖口感'",
        "'阳澄湖大闸蟹 8??'": "'阳澄湖大闸蟹 8只装'",
        "'冷链直'": "'冷链直达'",
        "'三文鱼刺?500g'": "'三文鱼刺身 500g'",
        "'冷链锁'": "'冷链锁鲜'",
        "'虾肉Q'": "'虾肉Q弹'",
        "'即?刺身级'": "'即食刺身级'",
        "'安佳??12'": "'安佳纯牛奶 1L*12盒'", # Best guess
        "'烘焙常?'": "'烘焙常备'",
        "'明治鲜牛?950ml'": "'明治鲜牛乳 950ml'",
        "'卡士鲜酪?6??'": "'卡士鲜酪乳 6杯装'",
        "'?添加蔗糖'": "'无添加蔗糖'",
        "'黑猪五花?1kg'": "'黑猪五花肉 1kg'",
        "'?合煎炒炖煮'": "'适合煎炒炖煮'",
        "'鸡胸?1kg'": "'鸡胸肉 1kg'",
        "'健身必?'": "'健身必备'",
        "'有机小番?500g'": "'有机小番茄 500g'",
        "'酸甜?'": "'酸甜可口'",
        "'西兰?2颗?'": "'西兰花 2颗装'",
        "'焯水即'": "'焯水即食'",
        "'千层蛋糕 6'": "'千层蛋糕 6寸'",
        "'手工制'": "'手工制作'",
        "'北海道吐?2'": "'北海道吐司 200g'",
        "'早餐?'": "'早餐首选'",
        "'椰子?6瓶?'": "'椰子水 6瓶装'",
        
        # Permissions
        "'查看?'": "'查看仪表盘'", # dashboard:read
        "'管理消费?'": "'管理消费者'",
        "'查看/禁用/重置消费者账?'": "'查看/禁用/重置消费者账号'",
        "'商品列表与??'": "'商品列表与详情'",
        "'新?商品'": "'新增商品'",
        "'查看库存与库存流?'": "'查看库存与库存流水'",
        "'订单列表与??'": "'订单列表与详情'",
        "'派单配??'": "'派单配送'",
        "'订单派单/分配无人?'": "'订单派单/分配无人机'",
        "'更新订单状?'": "'更新订单状态'",
        "'??订单地址'": "'修改订单地址'",
        "'订单地址调整与改?'": "'订单地址调整与修改'",
        "'配??点管理'": "'配送点管理'",
        "'配??点维护'": "'配送点维护'",
        "'查看无人?'": "'查看无人机'",
        "'新?无人?'": "'新增无人机'",
        "'编辑无人?'": "'编辑无人机'",
        "'查看告?'": "'查看告警'",
        "'冷链告?与系统提?'": "'冷链告警与系统提醒'",
        "'活动创建与维?'": "'活动创建与维护'",
        "'优惠券??'": "'优惠券管理'",
        "'优惠券模板维?'": "'优惠券模板维护'",
        "'发放优惠?'": "'发放优惠券'",
        "'查看会员等级与积?'": "'查看会员等级与积分'",
        "'查看评价与反?'": "'查看评价与反馈'",
        "'阈?与负责人??'": "'阈值与负责人管理'",
        "'采购提醒查看与??'": "'采购提醒查看与处理'",
        "'采购申?'": "'采购申请'",
        "'创建采购申?'": "'创建采购申请'",
        "'采购申?审批'": "'采购申请审批'",
        "'审核采购申?'": "'审核采购申请'",
        "'采购单??'": "'采购单管理'",
        "'审批采购?'": "'审批采购单'",
        "'配???'": "'配送管理'",
        "'活动/优惠?/会员/上新'": "'活动/优惠券/会员/上新'",
        
        # Categories
        "'?'": "'果蔬'", # vegetable? id 1. 'vegetable', '??', '新鲜有机??'. 
        "'新鲜有机?'": "'新鲜有机果蔬'",
        "'?'": "'饮料'", # beverage? id 3.
        
        # Specific unicode replacements if direct string match fails
        # '' seems to be the replacement character.
        # However, in Python string literals, we need to be careful.
        # The file likely contains actual replacement characters (U+FFFD).
    }
    
    # Specific fix for '' which might be the character
    for k, v in replacements.items():
        # Try both literal '?' and U+FFFD just in case
        content = content.replace(k, v)
        k_fffd = k.replace('?', '\ufffd')
        content = content.replace(k_fffd, v)
        
        # Also try fixing the weird '?' patterns
        if '' in k:
             content = content.replace(k, v)

    # Manual fixes for things that regex might miss or overlap
    content = content.replace("DEFAULT '1,", "DEFAULT '1',") # Fix quote error
    content = content.replace("DEFAULT '0,", "DEFAULT '0',")
    content = content.replace("DEFAULT 'N,", "DEFAULT 'N',")
    content = content.replace("DEFAULT 'Y,", "DEFAULT 'Y',")
    content = content.replace("DEFAULT 'admin,", "DEFAULT 'admin',")
    content = content.replace("DEFAULT 'all,", "DEFAULT 'all',")
    content = content.replace("DEFAULT 'active,", "DEFAULT 'active',")
    content = content.replace("DEFAULT 'pending,", "DEFAULT 'pending',")
    content = content.replace("DEFAULT 'unused,", "DEFAULT 'unused',")
    content = content.replace("DEFAULT 'open,", "DEFAULT 'open',")
    content = content.replace("DEFAULT 'draft,", "DEFAULT 'draft',")
    content = content.replace("DEFAULT 'management,", "DEFAULT 'management',") # if any
    content = content.replace("DEFAULT '管理?,", "DEFAULT '管理员',")
    
    # Fix category names specifically
    # 1, 'vegetable', '?' -> '果蔬'
    content = content.replace("'vegetable','?'", "'vegetable','果蔬'")
    content = content.replace("'vegetable','??'", "'vegetable','果蔬'")
    content = content.replace("'新鲜有机?'", "'新鲜有机果蔬'")
    content = content.replace("'新鲜有机??'", "'新鲜有机果蔬'")
    
    # 3, 'beverage', '?' -> '饮料'
    content = content.replace("'beverage','?'", "'beverage','饮料'")
    content = content.replace("'beverage','??'", "'beverage','饮料'")
    
    # Address tag
    content = content.replace("'',36.721", "'家',36.721") # User 1 address
    content = content.replace("'',36.6605", "'公司',36.6605") # User 2 address
    
    # Department 6
    content = content.replace("(6,'??',NULL", "(6,'综合部',NULL")
    content = content.replace("(6,'??',NULL", "(6,'综合部',NULL")
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)

if __name__ == "__main__":
    fix_init_sql('e:/low-altitude-cold-chain/db/init.sql')
