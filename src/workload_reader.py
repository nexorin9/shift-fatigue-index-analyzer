"""工作量数据读取器"""
import json
import csv
from pathlib import Path
from typing import List, Dict
from datetime import date, datetime, timedelta
from .models import WorkloadRecord, WorkloadType, Doctor
import random

class WorkloadReader:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)

    def load_from_csv(self, filepath: str) -> List[WorkloadRecord]:
        """从 CSV 读取工作量记录"""
        records = []
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                records.append(WorkloadRecord(
                    doctor_id=row['doctor_id'],
                    date=datetime.strptime(row['date'], '%Y-%m-%d').date(),
                    workload_type=WorkloadType(row['workload_type']),
                    value=float(row['value'])
                ))
        return records

    def load_from_json(self, filepath: str) -> List[WorkloadRecord]:
        """从 JSON 读取工作量记录"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        records = []
        for item in data:
            records.append(WorkloadRecord(
                doctor_id=item['doctor_id'],
                date=datetime.strptime(item['date'], '%Y-%m-%d').date(),
                workload_type=WorkloadType(item['workload_type']),
                value=float(item['value'])
            ))
        return records

    def save_to_csv(self, records: List[WorkloadRecord], filepath: str):
        """保存工作量记录到 CSV"""
        with open(filepath, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer()
            writer.writerow(['doctor_id', 'date', 'workload_type', 'value'])
            for r in records:
                writer.writerow([r.doctor_id, r.date.isoformat(), r.workload_type.value, r.value])

class MockDataGenerator:
    """生成模拟数据用于测试"""

    def __init__(self, seed: int = 42):
        random.seed(seed)
        self.depts = ["心内科", "呼吸科", "消化科", "神经内科", "骨科", "普外科"]
        self.titles = ["主任医师", "副主任医师", "主治医师", "住院医师"]
        self.doctor_names = ["张明", "李华", "王强", "赵丽", "刘伟", "陈静",
                            "杨帆", "周涛", "吴芳", "郑鹏", "孙颖", "林峰"]

    def generate_doctors(self, n: int = 12) -> List[Doctor]:
        """生成模拟医生列表"""
        doctors = []
        for i in range(n):
            doctors.append(Doctor(
                id=f"D{i+1:03d}",
                name=self.doctor_names[i % len(self.doctor_names)],
                dept=self.depts[i % len(self.depts)],
                title=self.titles[i % len(self.titles)]
            ))
        return doctors

    def generate_workload(self, doctor_id: str, days: int = 14) -> List[WorkloadRecord]:
        """生成模拟工作量数据（近N天）"""
        records = []
        today = date.today()

        for d in range(days):
            current_date = today - timedelta(days=d)
            weekday = current_date.weekday()

            # 周末门诊量减半
            base_outpatient = 40 if weekday < 5 else 20

            records.append(WorkloadRecord(
                doctor_id=doctor_id,
                date=current_date,
                workload_type=WorkloadType.OUTPATIENT,
                value=random.randint(base_outpatient - 10, base_outpatient + 15)
            ))

            # 随机手术（不是每天都有）
            if random.random() > 0.6:
                records.append(WorkloadRecord(
                    doctor_id=doctor_id,
                    date=current_date,
                    workload_type=WorkloadType.SURGERY,
                    value=random.randint(1, 4)
                ))

            # 随机住院患者
            records.append(WorkloadRecord(
                doctor_id=doctor_id,
                date=current_date,
                workload_type=WorkloadType.INPATIENT,
                value=random.randint(5, 20)
            ))

            # 偶尔急诊
            if random.random() > 0.8:
                records.append(WorkloadRecord(
                    doctor_id=doctor_id,
                    date=current_date,
                    workload_type=WorkloadType.EMERGENCY,
                    value=random.randint(1, 6)
                ))

        return records