"""pytest 配置文件"""
import sys
import os
from pathlib import Path

# 添加项目子目录到 Python 路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "src"))
