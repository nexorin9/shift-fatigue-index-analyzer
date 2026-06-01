"""排班数据读取器"""
import json
import csv
from pathlib import Path
from typing import List, Dict
from datetime import date, datetime, timedelta
from .models import ShiftRecord, ShiftType

class ShiftReader:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)

    def load_from_csv(self, filepath: str) -> List[ShiftRecord]:
        """从 CSV 读取排班记录"""
        records = []
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                records.append(ShiftRecord(
                    doctor_id=row['doctor_id'],
                    date=datetime.strptime(row['date'], '%Y-%m-%d').date(),
                    shift_type=ShiftType(row['shift_type'])
                ))
        return records

    def load_from_json(self, filepath: str) -> List[ShiftRecord]:
        """从 JSON 读取排班记录"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        records = []
        for item in data:
            records.append(ShiftRecord(
                doctor_id=item['doctor_id'],
                date=datetime.strptime(item['date'], '%Y-%m-%d').date(),
                shift_type=ShiftType(item['shift_type'])
            ))
        return records

    def detect_continuous_shifts(self, records: List[ShiftRecord]) -> List[ShiftRecord]:
        """检测连续值班标记"""
        # 按医生分组，按日期排序
        from collections import defaultdict
        by_doctor = defaultdict(list)
        for r in records:
            by_doctor[r.doctor_id].append(r)

        for doctor_id, doc_records in by_doctor.items():
            doc_records.sort(key=lambda x: x.date)

            # 标记连续值班
            for i in range(len(doc_records)):
                if doc_records[i].shift_type in (ShiftType.NIGHT, ShiftType.ON_CALL):
                    if i > 0 and doc_records[i-1].shift_type in (ShiftType.NIGHT, ShiftType.ON_CALL):
                        doc_records[i].is_continious = True

        return records

    def count_night_shifts_7d(self, doctor_id: str, records: List[ShiftRecord], from_date: date = None) -> int:
        """统计近7天夜班次数"""
        if from_date is None:
            from_date = date.today()

        end_date = from_date
        start_date = from_date - timedelta(days=7)

        count = 0
        for r in records:
            if r.doctor_id == doctor_id and start_date <= r.date < end_date:
                if r.shift_type in (ShiftType.NIGHT, ShiftType.ON_CALL):
                    count += 1

        return count