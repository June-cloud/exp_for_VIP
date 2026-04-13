## 爬取实验平台【首页档期流IPV指标】数据

import requests
import time
import os
from datetime import datetime

# ==========================================
# 1. 基础配置信息
# ==========================================
BASE_URL = "https://light.vip.vip.com/light/sugar"

# 设置 Cookie 
HEADERS = {
    "Cookie": "oaUserInfo=D8CA09D0DC6638021FE5CED85B8B0AAC",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

# 固定不变的公共参数
COMMON_PARAMS = {
    "code": "expReport",
    "ctype": "exp_report_busi_index_public",
    "data_type": "分组",
    "user_type": "总体",
    "busi_type": "业务指标",
    "team_id": "6",
    "prod_flag": "1"
}

# ==========================================
# 2. 辅助函数：解析 Markdown 提取任务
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
    tasks = []
    if not os.path.exists(filepath):
        print(f"错误: 找不到文件 {filepath}")
        return tasks

    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            # 过滤掉空行、非表格行、表头和分隔线
            if not line.startswith("|") or "exp_id" in line or "---" in line:
                continue
            
            # 以 '|' 分割字符串
            parts = [p.strip() for p in line.split("|")]
            
            # 确保列数足够
            if len(parts) >= 7:
                exp_id = parts[2]
                exp_group_id = parts[3]  # 【优化点1】精准提取 md 文档中的 exp_group_id
                run_sdt = format_date(parts[4])
                run_edt = format_date(parts[5])
                max_dt = format_date(parts[6])

                if exp_id.isdigit():
                    tasks.append({
                        "exp_id": exp_id,
                        "exp_group_id": exp_group_id,
                        "run_sdt": run_sdt,
                        "run_edt": run_edt,
                        "max_dt": max_dt
                    })
    return tasks

# ==========================================
# 3. 核心请求函数
# ==========================================
def fetch_and_parse(tasks):
    if not tasks:
        print("任务列表为空，请检查 md 文件内容。")
        return

    print(f"共解析到 {len(tasks)} 个实验任务，开始执行查询...\n")
    print(f"{'ExpID':<10} | {'组名称':<25} | {'组ID':<12} | {'mix_1_p_value':<18} | {'mix_1_提升率'}")
    print("-" * 90)

    for i, task in enumerate(tasks, 1):
        # 合并请求参数
        params = {**COMMON_PARAMS, **task}
        
        try:
            response = requests.get(BASE_URL, params=params, headers=HEADERS, timeout=15)
            
            if response.status_code != 200:
                print(f"[{task['exp_id']}] 请求失败，状态码: {response.status_code}")
                continue
                
            result_json = response.json()
            report_list = result_json.get("data", {}).get("report_busi_index", [])
            
            if not report_list:
                print(f"[{task['exp_id']}] 未获取到报表数据 (可能无数据或权限不足)")
                continue

            for item in report_list:
                group_id = str(item.get("exp_group_id", "")).strip()
                
                # 【优化点2】过滤逻辑：只有当返回的组ID与 md 文件中的组ID完全一致时才输出
                if group_id != task["exp_group_id"]:
                    continue
                
                group_name = item.get("exp_group_name", "N/A")
                p_value = item.get("mix_1_p_value", "--")
                cut_rate = item.get("mix_1_index_value_cut_rate", "--")
                
                print(f"{task['exp_id']:<10} | {str(group_name):<25} | {str(group_id):<12} | {str(p_value):<18} | {str(cut_rate)}")

        except Exception as e:
            print(f"请求/解析 {task['exp_id']} 时发生错误: {e}")

        # 频率控制：每组请求间隔 0.5 秒防封
        time.sleep(0.5)

if __name__ == "__main__":
    md_file_path = "exp.md"
    
    # 1. 从 MD 解析出任务参数
    dynamic_tasks = parse_md_to_tasks(md_file_path)
    
    # 2. 执行批量请求并输出指定组的数据
    fetch_and_parse(dynamic_tasks)








## 计算首页混合流转化率指标

import requests
import time
import re
import urllib3
import datetime

# 1. 禁用 SSL 警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 2. 基础配置 (URL 保持原样)
BASE_URL = "http://exp-admin.vip.vip.com/common/ajaxdata"

# 3. 解析 Markdown 文件生成任务数据
tasks =[]
try:
    with open('exp.md', 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            # 过滤非表格数据行、表头(包含exp_id)和分割线(包含---)
            if not line.startswith('|') or 'exp_id' in line or '---' in line:
                continue
            
            # 按 '|' 分割并去除空格
            parts = [p.strip() for p in line.split('|')]
            
            if len(parts) > 5:
                # 提取所需字段，Markdown 表格第一个 '|' 分割后 parts[0] 为空，索引依次向后推1位
                exp_id = parts[2]
                exp_group_id = parts[3]
                raw_start_date = parts[4]
                raw_end_date = parts[5]
                
                # 转换日期格式：2026/3/17 -> 20260317
                start_date = datetime.datetime.strptime(raw_start_date, '%Y/%m/%d').strftime('%Y%m%d')
                end_date = datetime.datetime.strptime(raw_end_date, '%Y/%m/%d').strftime('%Y%m%d')
                
                # 组装请求 Payload
                tasks.append({
                    "code": "sugar",
                    "ctype": "biz_reco_rand_core_metric",
                    "exp_id": exp_id,
                    "exp_group_id": exp_group_id,
                    "start_date": start_date,
                    "end_date": end_date,
                    "calcu_type": "求平均",
                    "brand_type_code": "整体首页混合流",
                    "metric_type_code": "首页混合流效率指标"
                })
except Exception as e:
    print(f"读取 exp.md 失败: {e}")

# 4. 完整的 Headers (严格遵循抓包信息)
HEADERS = {
    "Cookie": "oaUserInfo=D8CA09D0DC6638021FE5CED85B8B0AAC",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def run_batch_queries():
    print(f"{'ExpID':<10} | {'组ID':<12} | {'P 值':<10} | {'转化率提升'}")
    print("-" * 65)

    for task in tasks:
        try:
            # 【重要】直接使用 data=task 发起请求
            # 不要手动在 HEADERS 里加 Content-Type，requests 会根据 data 的类型自动处理
            response = requests.post(
                BASE_URL, 
                data=task, 
                headers=HEADERS, 
                timeout=15, 
                verify=False
            )
            
            result = response.json()
            #print(result)
            
            # 5. 动态解析逻辑
            # Sugar BI 返回的数据通常在 data 下的一个以 comp_code 命名的 key 里
            #data_dict = result.get("data", {})
            # 找到第一个 list 类型的 value
            report_list = next((v for v in result.values() if isinstance(v, list)),[])
            
            if not report_list:
                # 如果还是返回空，打印出来分析 SQL 是否有报错
                print(f"[{task['exp_id']}] 列表为空。Server Message: {result.get('message')}")
                continue

            for item in report_list:
                # 过滤组 ID
                if str(item.get("exp_group_id")) != str(task["exp_group_id"]):
                    continue
                
                # 提取目标字段：unit5_sale_uv_brand_click_uv_rate
                raw_val = item.get("unit5_sale_uv_brand_click_uv_rate", "")
                
                lift, p_val = "--", "--"
                if raw_val:
                    # 正则提取提升率 (+1.23%) 和 P值 (p=0.05)
                    l_match = re.search(r'>([^<]+)<', raw_val)
                    lift = l_match.group(1) if l_match else raw_val.split("<br>")[0]
                    p_match = re.search(r'p=([0-9.]+)', raw_val)
                    p_val = p_match.group(1) if p_match else "--"
                
                
                print(f"{task['exp_id']:<10} | {task['exp_group_id']:<12} | {p_val:<10} | {lift}")

        except Exception as e:
            print(f"任务 {task['exp_id']} 异常: {e}")

        time.sleep(0.5)

if __name__ == "__main__":
    if not tasks:
        print("未获取到任何实验任务，请检查 exp.md 数据内容与格式。")
    else:
        run_batch_queries()