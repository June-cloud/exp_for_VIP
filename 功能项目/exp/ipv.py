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