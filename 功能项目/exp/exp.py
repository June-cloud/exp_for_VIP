

import requests
import time
import os
import re
from datetime import datetime

# ==========================================
# 1. 基础配置信息
# ==========================================
BASE_URL = "http://light.vip.vip.com/light/sugar"

# 设置 Cookie (请替换为最新的有效 Cookie)
HEADERS = {
    "Cookie": "USER_ID=8126b1dfc179906706a6c412c7a2ce72",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

# ==========================================
# 2. 公共参数配置
# ==========================================
COMMON_PARAMS = {
    
    # Sugar BI 接口公共参数
    "userId": "jessie.sun",
    "pcode": "sugar",
    "appli_code": "biz_reco_rand_core_metric",
    "id": "6272",
    "comp_code": "biz_reco_rand_core_metric_copy_20250711150007",
    "comp_name": "推荐档期流核心业务指标_vapi",
    "content_id": "",

    # 固定业务参数
    "calcu_type": "求平均",
    "brand_type_code": "整体首页混合流",
    "metric_type_code": "首页混合流效率指标"
}

# ==========================================
# 3. 辅助函数：解析 Markdown
# ==========================================
def format_date(date_str):
    """将 YYYY/M/D 转换为 YYYYMMDD 格式"""
    try:
        dt_obj = datetime.strptime(date_str.strip(), "%Y/%m/%d")
        return dt_obj.strftime("%Y%m%d")
    except ValueError:
        return ""

def parse_md_to_tasks(filepath):
    """读取 md 文件并生成 tasks 列表"""
    tasks =[]
    if not os.path.exists(filepath):
        print(f"错误: 找不到文件 {filepath}")
        return tasks

    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line.startswith("|") or "exp_id" in line or "---" in line:
                continue
            
            parts =[p.strip() for p in line.split("|")]
            
            if len(parts) >= 7:
                exp_id = parts[2]
                exp_group_id = parts[3] 
                start_date = format_date(parts[4])
                end_date = format_date(parts[5])

                if exp_id.isdigit():
                    tasks.append({
                        "exp_id": exp_id,
                        "exp_group_id": exp_group_id,
                        "start_date": start_date,
                        "end_date": end_date
                    })
    return tasks

# ==========================================
# 4. 核心请求与正则解析函数
# ==========================================
def fetch_and_parse(tasks):
    if not tasks:
        print("任务列表为空，请检查 md 文件内容。")
        return

    print(f"共解析到 {len(tasks)} 个实验任务，开始执行查询...\n")
    # 调整打印表头以适应新的输出要求
    print(f"{'ExpID':<10} | {'组ID':<12} | {'P 值':<10} | {'转化率相对提升'}")
    print("-" * 60)

    for i, task in enumerate(tasks, 1):
        params = {**COMMON_PARAMS, **task}
        
        try:
            response = requests.get(BASE_URL, params=params, headers=HEADERS, timeout=15)
            
            if response.status_code != 200:
                print(f"[{task['exp_id']}] 请求失败，状态码: {response.status_code}")
                continue
                
            result_json = response.json()
            print(result_json)
            
            # 【优化点1】动态获取 data 下的第一个列表，防止 "biz_reco_brand_core_metric" 键名变动报错
            data_dict = result_json.get("data", {})
            report_list =[]
            for value in data_dict.values():
                if isinstance(value, list):
                    report_list = value
                    break
            
            if not report_list:
                print(f"[{task['exp_id']}] 未获取到报表数据")
                continue

            for item in report_list:
                group_id = str(item.get("exp_group_id", "")).strip()
                exp_id = str(item.get("exp_id", task["exp_id"]))
                
                # 过滤逻辑：只输出 md 文档中指定的 exp_group_id
                if group_id != task["exp_group_id"]:
                    continue
                
                # 获取带有 HTML 标签的原始字符串
                raw_rate_str = item.get("unit5_sale_uv_brand_click_uv_rate", "")
                
                # 【优化点2】使用正则表达式精准提取提升率和 P 值
                lift = "--"
                p_value = "--"
                
                if raw_rate_str:
                    # 提取 <span> 标签内的提升率文本 (例如 +12.15%)
                    lift_match = re.search(r'>([^<]+)<', raw_rate_str)
                    lift = lift_match.group(1) if lift_match else raw_rate_str.split("<br>")[0]
                    
                    # 提取 p= 后面的数值 (例如 0.3103)
                    p_match = re.search(r'p=([0-9.]+)', raw_rate_str)
                    if p_match:
                        p_value = p_match.group(1)
                
                # 按格式输出
                print(f"{exp_id:<10} | {group_id:<12} | {p_value:<10} | {lift}")

        except Exception as e:
            print(f"请求/解析 {task['exp_id']} 时发生错误: {e}")

        # 频率控制：每组请求间隔 0.5 秒防封
        time.sleep(0.5)

if __name__ == "__main__":
    md_file_path = "exp.md"
    
    # 1. 从 MD 解析出任务参数
    dynamic_tasks = parse_md_to_tasks(md_file_path)
    
    # 2. 执行批量请求并输出结果
    fetch_and_parse(dynamic_tasks)