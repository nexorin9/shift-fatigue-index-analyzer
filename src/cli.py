#!/usr/bin/env python3
"""主程序入口"""
import argparse
import sys
from pathlib import Path
from datetime import date
from rich.console import Console

from .models import Doctor
from .workload_reader import WorkloadReader, MockDataGenerator
from .shift_reader import ShiftReader
from .feature_extractor import FatigueFeatureExtractor
from .fatigue_engine import FatigueIndexEngine
from .schedule_optimizer import ScheduleOptimizer
from .cli_reporter import CLIReporter

def parse_args():
    parser = argparse.ArgumentParser(description="科室疲劳感知智能排班辅助系统")
    parser.add_argument("--data-dir", default="data", help="数据目录")
    parser.add_argument("--workload", default="", help="工作量数据文件路径")
    parser.add_argument("--shifts", default="", help="排班数据文件路径")
    parser.add_argument("--doctors", default="", help="医生数据文件路径")
    parser.add_argument("--mock", action="store_true", help="使用模拟数据")
    parser.add_argument("--output", default="", help="输出JSON结果到文件")
    parser.add_argument("--format", choices=["table", "json"], default="table", help="输出格式")
    return parser.parse_args()

def main():
    args = parse_args()
    console = Console()

    # 初始化组件
    workload_reader = WorkloadReader(args.data_dir)
    shift_reader = ShiftReader(args.data_dir)
    feature_extractor = FatigueFeatureExtractor()
    fatigue_engine = FatigueIndexEngine()
    optimizer = ScheduleOptimizer()
    reporter = CLIReporter(console)

    # 生成/加载数据
    if args.mock:
        console.print("[dim]使用模拟数据...[/dim]")
        mock_gen = MockDataGenerator()
        doctors = {d.id: d for d in mock_gen.generate_doctors(12)}

        # 生成模拟工作量
        all_workload = []
        for doc in doctors.values():
            all_workload.extend(mock_gen.generate_workload(doc.id, 14))

        # 生成模拟排班（部分医生有连续值班）
        from datetime import timedelta
        from .models import ShiftRecord, ShiftType
        import random

        all_shifts = []
        today = date.today()
        for doc in doctors.values():
            # 随机生成排班
            for d in range(14):
                current = today - timedelta(days=d)
                # 某些医生有连续夜班
                if doc.id in ["D001", "D002", "D005"] and d < 3:
                    shift_type = ShiftType.ON_CALL
                elif random.random() > 0.3:
                    shift_type = ShiftType.DAY
                else:
                    shift_type = ShiftType.REST

                all_shifts.append(ShiftRecord(
                    doctor_id=doc.id,
                    date=current,
                    shift_type=shift_type
                ))
    else:
        # 从文件加载
        if args.workload:
            workload_records = workload_reader.load_from_csv(args.workload)
        else:
            console.print("[red]错误: 未指定工作量数据文件，请使用 --mock 或 --workload[/red]")
            sys.exit(1)

        if args.shifts:
            shift_records = shift_reader.load_from_csv(args.shifts)
            shift_records = shift_reader.detect_continuous_shifts(shift_records)
        else:
            shift_records = []

        doctors = {}
        if args.doctors:
            import json
            with open(args.doctors, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for d in data:
                    doctors[d['id']] = Doctor(**d)

    # 提取疲劳特征并计算指数
    console.print("[dim]正在分析医生疲劳指数...[/dim]")

    fatigue_indices = []
    for doctor_id in doctors.keys():
        features = feature_extractor.extract(doctor_id, all_workload, all_shifts)
        index = fatigue_engine.calculate(features)
        fatigue_indices.append(index)

    # 生成报告
    reporter.print_banner()
    reporter.print_fatigue_ranking(fatigue_indices, doctors)
    reporter.print_risk_alert(fatigue_indices)

    # 生成优化建议
    recommendations = optimizer.generate_recommendations(fatigue_indices)
    reporter.print_recommendations(recommendations)

    # 公平性得分
    fairness = optimizer.calculate_fairness_score(fatigue_indices)
    reporter.print_fairness_score(fairness)
    # 输出到文件
    if args.output:
        import json
        output_data = {
            "date": date.today().isoformat(),
            "fairness_score": fairness,
            "fatigue_indices": [
                {
                    "doctor_id": fi.doctor_id,
                    "index_value": fi.index_value,
                    "risk_level": fi.risk_level.value,
                    "features": {
                        "weighted_workload_7d": fi.features.weighted_workload_7d,
                        "continuous_shift_days": fi.features.continuous_shift_days,
                        "special_case_count": fi.features.special_case_count,
                        "night_shift_count_7d": fi.features.night_shift_count_7d,
                        "overtime_hours_7d": fi.features.overtime_hours_7d
                    },
                    "suggestions": fi.suggestions
                }
                for fi in fatigue_indices
            ],
            "recommendations": [
                {
                    "doctor_id": r.doctor_id,
                    "current_index": r.current_index,
                    "recommended_shifts": [s.value for s in r.recommended_shifts],
                    "reason": r.reason
                }
                for r in recommendations
            ]
        }
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)
        console.print(f"\n[green]结果已保存到 {args.output}[/green]")

if __name__ == "__main__":
    main()