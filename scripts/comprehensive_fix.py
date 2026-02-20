import os

def comprehensive_fix(file_path):
    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found")
        return

    with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
        content = f.read()

    # 1. 部门恢复 - 更加精确
    content = content.replace("(6,'\ufffd?\ufffd?\ufffd\ufffd',NULL", "(6,'技术研发部',NULL)")
    content = content.replace("(6,'??',NULL", "(6,'技术研发部',NULL)")

    # 2. 映射字典
    mapping = {
        "系统管理\ufffd": "系统管理员",
        "超级管理\ufffd": "超级管理员",
        "市场部经\ufffd": "市场部经理",
        "市场部员\ufffd": "市场部员工",
        "采购部经\ufffd": "采购部经理",
        "采购部员\ufffd": "采购部员工",
        "财务部经\ufffd": "财务部经理",
        "财务部员\ufffd": "财务部员工",
        "配\ufffd?\ufffd?\ufffd\ufffd理部主\ufffd?": "配送管理部主管",
        "配\ufffd?\ufffd?\ufffd\ufffd负责人": "配送负责人",
        "配\ufffd?\ufffd?\ufffd\ufffd任务": "配送任务",
        "配\ufffd?\ufffd?\ufffd\ufffd调度员": "配送调度员",
        "?门": "本部门",
        "活动执\ufffd?": "活动执行",
        "\ufffd?\ufffd?批采\ufffd?\ufffd?\ufffd\ufffd": "审批采购申请",
        "负责采购执\ufffd?": "负责采购执行",
        "\ufffd?看与导出": "查看与导出",
        "财务\ufffd?": "财务核算",
        "异常\ufffd?": "异常处理",
        "配\ufffd?中": "配送中",
        "已\ufffd?达": "已送达",
        "在\ufffd?": "在飞",
        "\ufffd?": "启用",
        "默\ufffd?": "默认",
        "\ufffd?量": "销量",
        "待\ufffd?理": "待处理",
        "已确\ufffd?": "已确认",
        "待\ufffd?核": "待审核",
        "已\ufffd?过": "已通过",
        "待\ufffd?批": "待审批",
        "已\ufffd?批": "已审批",
        "已到\ufffd?": "已到货",
        "草\ufffd?": "草稿",
        "进\ufffd?中": "进行中",
        "甜度超\ufffd?": "甜度超高",
        "\ufffd?甜\ufffd?": "酸甜适中",
        "浓郁果\ufffd?": "浓郁果香",
        "冰糖口\ufffd?": "冰糖口味",
        "冷链直\ufffd?": "冷链直达",
        "冷链锁\ufffd?": "冷链锁鲜",
        "虾肉Q\ufffd?": "虾肉Q弹",
        "即\ufffd?刺身级": "即食刺身级",
        "巴氏\ufffd?菌": "巴氏杀菌",
        "当日\ufffd?": "当日达",
        "浓\ufffd?丝滑\ufffd?添加": "浓郁丝滑无添加",
        "肉质细\ufffd?": "肉质细腻",
        "\ufffd?合煎炒": "适合煎炒",
        "健身必\ufffd?": "健身必备",
        "酸甜\ufffd?": "酸甜爽口",
        "即食零食蔬": "即食零食蔬菜",
        "焯水即\ufffd?": "焯水即食",
        "手工制\ufffd?": "手工制作",
        "早餐\ufffd?": "早餐首选",
        "鲜有机\ufffd?": "新鲜有机蔬果",
        "山东\ufffd?": "山东省",
        "济南\ufffd?": "济南市",
        "历城\ufffd?": "历城区",
        "历下\ufffd?": "历下区",
    }

    for k, v in mapping.items():
        content = content.replace(k, v)

    # 额外的基于 ? 的替换
    extra = {
        "配?中": "配送中",
        "已?达": "已送达",
        "默?": "默认",
        "?量": "销量",
        "待?理": "待处理",
        "已确?": "已确认",
        "待?核": "待审核",
        "已?过": "已通过",
        "待?批": "待审批",
        "已?批": "已审批",
        "已到?": "已到货",
        "草?": "草稿",
        "进?中": "进行中",
    }
    for k, v in extra.items():
        content = content.replace(k, v)

    # 清理所有剩余的 FFFD
    content = content.replace('\ufffd', '')

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Fixed.")

if __name__ == "__main__":
    comprehensive_fix('db/init.sql')
