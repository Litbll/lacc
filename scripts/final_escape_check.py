import os

def final_escape_check(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 针对 app_dicts 的行进行更细致的转义处理
    # 原本是 "label": "全部"
    # 我们想要 \"label\": \"全部\"
    
    # 找到 ID 1 到 16 的 INSERT 行
    lines = content.split('\n')
    new_lines = []
    for line in lines:
        if line.startswith("INSERT INTO `app_dicts` VALUES"):
            # 将未转义的双引号转义，但要注意不要转义已经转义的
            # 或者直接在这个已知正确的行上做一次性替换
            line = line.replace('{"value":', '{\\\"value\\":')
            line = line.replace('"label":', '\\\"label\\\":')
            line = line.replace('"tag":', '\\\"tag\\\":')
            line = line.replace('": "', '\\\": \\\"')
            line = line.replace('"}', '\\\"}')
            line = line.replace('"},', '\\\"},')
            line = line.replace('"]', '\\\"]')
            # 这是一个笨办法，但安全
            # 实际上，上面的替换可能会因为重叠而出错。
            # 直接用之前 Step 779 看到的格式覆盖是最稳妥的。
            correct_escaped = "INSERT INTO `app_dicts` VALUES (1,'common_all','{\\\"value\\\": \\\"\\\",\\\"label\\\": \\\"全部\\\"}','2026-02-19 12:29:01.035183'),(2,'order_status','[{\\\"value\\\": \\\"created\\\",\\\"label\\\": \\\"已创建\\\",\\\"tag\\\": \\\"info\\\"},{\\\"value\\\": \\\"paid\\\",\\\"label\\\": \\\"已支付\\\",\\\"tag\\\": \\\"success\\\"},{\\\"value\\\": \\\"dispatched\\\",\\\"label\\\": \\\"已派单\\\",\\\"tag\\\": \\\"warning\\\"},{\\\"value\\\": \\\"in_transit\\\", \\\"label\\\": \\\"配送中\\\",\\\"tag\\\": \\\"warning\\\"},{\\\"value\\\": \\\"delivered\\\", \\\"label\\\": \\\"已送达\\\",\\\"tag\\\": \\\"success\\\"},{\\\"value\\\": \\\"cancelled\\\",\\\"label\\\": \\\"已取消\\\",\\\"tag\\\": \\\"danger\\\"}]','2026-02-19 12:29:01.035183'),(3,'order_status_filters','[{\\\"value\\\": \\\"\\\",\\\"label\\\": \\\"全部\\\"},{\\\"value\\\": \\\"created\\\",\\\"label\\\": \\\"已创建\\\",\\\"tag\\\": \\\"info\\\"},{\\\"value\\\": \\\"paid\\\",\\\"label\\\": \\\"已支付\\\",\\\"tag\\\": \\\"success\\\"},{\\\"value\\\": \\\"dispatched\\\",\\\"label\\\": \\\"已派单\\\",\\\"tag\\\": \\\"warning\\\"},{\\\"value\\\": \\\"in_transit\\\", \\\"label\\\": \\\"配送中\\\",\\\"tag\\\": \\\"warning\\\"},{\\\"value\\\": \\\"delivered\\\", \\\"label\\\": \\\"已送达\\\",\\\"tag\\\": \\\"success\\\"},{\\\"value\\\": \\\"cancelled\\\",\\\"label\\\": \\\"已取消\\\",\\\"tag\\\": \\\"danger\\\"}]','2026-02-19 12:29:01.035183'),(4,'drone_status','[{\\\"value\\\": \\\"idle\\\",\\\"label\\\": \\\"待命\\\",\\\"tag\\\": \\\"info\\\"},{\\\"value\\\": \\\"in_flight\\\", \\\"label\\\": \\\"在飞\\\",\\\"tag\\\": \\\"success\\\"},{\\\"value\\\": \\\"maintenance\\\",\\\"label\\\": \\\"维护中\\\",\\\"tag\\\": \\\"warning\\\"},{\\\"value\\\": \\\"offline\\\",\\\"label\\\": \\\"离线\\\",\\\"tag\\\": \\\"danger\\\"}]','2026-02-19 12:29:01.035183'),(5,'delivery_point_status','[{\\\"value\\\": \\\"active\\\", \\\"label\\\": \\\"启用\\\",\\\"tag\\\": \\\"success\\\"},{\\\"value\\\": \\\"inactive\\\",\\\"label\\\": \\\"停用\\\",\\\"tag\\\": \\\"info\\\"}]','2026-02-19 12:29:01.035183'),(6,'cold_chain_type','[{\\\"value\\\": \\\"normal\\\",\\\"label\\\": \\\"常温\\\"},{\\\"value\\\": \\\"cold\\\",\\\"label\\\": \\\"冷藏\\\"},{\\\"value\\\": \\\"frozen\\\",\\\"label\\\": \\\"冷冻\\\"}]','2026-02-19 12:29:01.035183'),(7,'product_sort','[{\\\"value\\\": \\\"\\\",\\\"label\\\": \\\"默认\\\"},{\\\"value\\\": \\\"price\\\",\\\"label\\\": \\\"价格\\\"},{\\\"value\\\": \\\"sales\\\",\\\"label\\\": \\\"销量\\\"},{\\\"value\\\": \\\"rating\\\",\\\"label\\\": \\\"评分\\\"}]','2026-02-19 12:29:01.035183'),(8,'role_data_scope','[{\\\"value\\\": \\\"all\\\",\\\"label\\\": \\\"全局\\\"},{\\\"value\\\": \\\"department\\\",\\\"label\\\": \\\"本部门\\\"},{\\\"value\\\": \\\"self\\\",\\\"label\\\": \\\"仅本人\\\"}]','2026-02-19 12:29:01.035183'),(9,'procurement_alert_status','[{\\\"value\\\": \\\"pending\\\", \\\"label\\\": \\\"待处理\\\",\\\"tag\\\": \\\"warning\\\"},{\\\"value\\\": \\\"acknowledged\\\",\\\"label\\\": \\\"已确认\\\",\\\"tag\\\": \\\"info\\\"},{\\\"value\\\": \\\"requested\\\",\\\"label\\\": \\\"已发起采购\\\",\\\"tag\\\": \\\"success\\\"},{\\\"value\\\": \\\"resolved\\\",\\\"label\\\": \\\"已解决\\\",\\\"tag\\\": \\\"success\\\"}]','2026-02-19 12:29:01.035183'),(10,'procurement_request_status','[{\\\"value\\\": \\\"pending\\\", \\\"label\\\": \\\"待处理\\\",\\\"tag\\\": \\\"warning\\\"},{\\\"value\\\": \\\"approved\\\",\\\"label\\\": \\\"已通过\\\",\\\"tag\\\": \\\"success\\\"},{\\\"value\\\": \\\"rejected\\\",\\\"label\\\": \\\"已驳回\\\",\\\"tag\\\": \\\"danger\\\"}]','2026-02-19 12:29:01.035183'),(11,'procurement_order_status','[{\\\"value\\\": \\\"pending\\\", \\\"label\\\": \\\"待处理\\\",\\\"tag\\\": \\\"warning\\\"},{\\\"value\\\": \\\"approved\\\",\\\"label\\\": \\\"已审批\\\",\\\"tag\\\": \\\"success\\\"},{\\\"value\\\": \\\"ordered\\\",\\\"label\\\": \\\"采购中\\\",\\\"tag\\\": \\\"info\\\"},{\\\"value\\\": \\\"received\\\",\\\"label\\\": \\\"已到货\\\",\\\"tag\\\": \\\"success\\\"}]','2026-02-19 12:29:01.035183'),(12,'procurement_receipt_status','[{\\\"value\\\": \\\"pending\\\",\\\"label\\\": \\\"待核验\\\",\\\"tag\\\": \\\"warning\\\"},{\\\"value\\\": \\\"verified\\\",\\\"label\\\": \\\"已核验\\\",\\\"tag\\\": \\\"success\\\"},{\\\"value\\\": \\\"rejected\\\",\\\"label\\\": \\\"已驳回\\\",\\\"tag\\\": \\\"danger\\\"}]','2026-02-19 12:29:01.035183'),(13,'coupon_type','[{\\\"value\\\": \\\"amount\\\",\\\"label\\\": \\\"满减券\\\"},{\\\"value\\\": \\\"discount\\\",\\\"label\\\": \\\"折扣券\\\"},{\\\"value\\\": \\\"shipping\\\",\\\"label\\\": \\\"运费券\\\"}]','2026-02-19 12:29:01.035183'),(14,'coupon_status','[{\\\"value\\\": \\\"active\\\", \\\"label\\\": \\\"启用\\\"},{\\\"value\\\": \\\"inactive\\\",\\\"label\\\": \\\"停用\\\"}]','2026-02-19 12:29:01.035183'),(15,'coupon_issue_status','[{\\\"value\\\": \\\"unused\\\", \\\"label\\\": \\\"未使用\\\"},{\\\"value\\\": \\\"used\\\",\\\"label\\\": \\\"已使用\\\"},{\\\"value\\\": \\\"expired\\\",\\\"label\\\": \\\"已过期\\\"}]','2026-02-19 12:29:01.035183'),(16,'campaign_status','[{\\\"value\\\": \\\"draft\\\", \\\"label\\\": \\\"草稿\\\"},{\\\"value\\\": \\\"active\\\",\\\"label\\\": \\\"进行中\\\"},{\\\"value\\\": \\\"ended\\\",\\\"label\\\": \\\"已结束\\\"}]','2026-02-19 12:29:01.035183');\n"
            new_lines.append(correct_escaped)
        else:
            new_lines.append(line)

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(new_lines))
    print("Final escape check completed.")

if __name__ == "__main__":
    final_escape_check('db/init.sql')
