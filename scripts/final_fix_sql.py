import re
import os

def final_fix(file_path):
    with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
        lines = f.readlines()

    fixed_lines = []
    for line in lines:
        # 1. 部门补全 (Line 120)
        # (1,'市场部',...), (2,'采购部',...), (3,'财务部',...), (4,'配送管理部',...), (5,'仓储部',...), (6,'研发部',...)
        if "INSERT INTO `departments`" in line:
            line = line.replace("'??'", "'研发部'")
            line = line.replace("'??'", "'研发部'")

        # 2. 角色修复 (Line 216)
        if "INSERT INTO `roles`" in line:
            line = line.replace("'超级管理'", "'超级管理员'")
            line = line.replace("'市场部经'", "'市场部经理'")
            line = line.replace("'市场部员'", "'市场部员工'")
            line = line.replace("'采购部经'", "'采购部经理'")
            line = line.replace("'采购部员'", "'采购部员工'")
            line = line.replace("'财务部经'", "'财务部经理'")
            line = line.replace("'财务部员'", "'财务部员工'")
            line = line.replace("'配??理部主?'", "'配送管理部主管'")
            line = line.replace("'配?负责人'", "'配送负责人'")
            line = line.replace("'配?进度'", "'配送进度'")
            line = line.replace("'配?调度员'", "'配送调度员'")
            line = line.replace("可管理?门", "可管理本部门")
            line = line.replace("执?、上新", "执行、上新")
            line = line.replace("??批采?", "审批采购请求")
            line = line.replace("审批采购?", "审批采购请求")
            line = line.replace("财务报表", "财务报表") # 校验不需要改
            line = line.replace("配?任", "配送任务")
            line = line.replace("异常?", "异常处理")
            line = line.replace("?看与导出", "可查看与导出")

        # 3. 字典修复 (Line 280)
        if "INSERT INTO `app_dicts`" in line:
            line = line.replace("配?中", "配送中")
            line = line.replace("已?达", "已送达")
            line = line.replace("在?", "在飞")
            line = line.replace("?", "启用")
            line = line.replace("默?", "默认")
            line = line.replace("?量", "销量")
            line = line.replace("?门", "本部门")
            line = line.replace("待?理", "待处理")
            line = line.replace("已确?", "已确认")
            line = line.replace("已解?", "已解决")
            line = line.replace("待?核", "待审核")
            line = line.replace("已?过", "已通过")
            line = line.replace("已?审批", "待审批") # 修正上一条可能存在的错误
            line = line.replace("待?批", "待审批")
            line = line.replace("已?批", "已审批")
            line = line.replace("已到?", "已到货")
            line = line.replace("草?", "草稿")
            line = line.replace("进?中", "进行中")
            line = line.replace("?用", "未使用")

        # 4. 商品修复 (Line 380)
        if "INSERT INTO `products`" in line:
            line = line.replace("甜度超", "甜度超高")
            line = line.replace("?甜?", "香甜可口")
            line = line.replace("浓郁果", "浓郁果香")
            line = line.replace("冰糖口", "冰糖口感")
            line = line.replace("冷链直", "冷链直达")
            line = line.replace("冷链锁", "冷链锁鲜")
            line = line.replace("虾肉Q", "虾肉Q弹")
            line = line.replace("即?刺身级", "即食刺身级")
            line = line.replace("巴氏?菌", "巴氏杀菌")
            line = line.replace("当日", "当日达")
            line = line.replace("浓?丝滑?添加", "浓郁丝滑无添加")
            line = line.replace("肉质细?", "肉质细腻")
            line = line.replace("?合煎炒", "适合煎炒")
            line = line.replace("健身必?", "健身必备")
            line = line.replace("酸甜?", "酸甜爽口")
            line = line.replace("手工制", "手工制作")
            line = line.replace("早餐?", "早餐首选")

        # 5. 通用权限/标签回复
        line = line.replace("?", "启用")
        line = line.replace("?用", "未使用")
        line = line.replace("山东?", "山东省")
        line = line.replace("济南?", "济南市")
        line = line.replace("历城?", "历城区")
        line = line.replace("历下?", "历下区")
        line = line.replace("御景台小?", "御景台小区")
        line = line.replace("泺源大?", "泺源大街")
        line = line.replace("山东大?", "山东大学")

        # 6. 最后的清理 - 替换残留的 \ufffd 为通用恢复符或空
        line = line.replace('\ufffd', '')
        
        fixed_lines.append(line)

    with open(file_path, 'w', encoding='utf-8') as f:
        f.writelines(fixed_lines)
    print("Final fix completed.")

if __name__ == "__main__":
    final_fix('db/init.sql')
