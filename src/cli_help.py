"""CLI 帮助信息模块"""

CLI_HELP_TEXT = """
科室疲劳感知智能排班辅助系统

用法:
    python -m src.cli [选项]

选项:
    --mock                  使用模拟数据进行演示
    --data-dir DIR          数据目录路径 (默认: data)
    --workload FILE         工作量数据文件 (CSV/JSON)
    --shifts FILE           排班数据文件 (CSV/JSON)
    --doctors FILE          医生数据文件 (JSON)
    --output FILE           输出结果到文件 (JSON格式)
    --format FORMAT         输出格式: table (默认) 或 json

示例:
    # 使用模拟数据运行
    python src/cli.py --mock

    # 使用真实数据运行
    python src/cli.py --workload data/workload.csv --shifts data/shifts.csv

    # 输出到文件
    python src/cli.py --mock --output result.json

数据格式:
    工作量数据 (CSV): doctor_id,date,workload_type,value
    排班数据 (CSV): doctor_id,date,shift_type
    医生数据 (JSON): [{"id": "D001", "name": "张明", ...}]

    workload_type: surgery | outpatient | inpatient | emergency
    shift_type: day | night | rest | on_call
"""

def print_help():
    print(CLI_HELP_TEXT)