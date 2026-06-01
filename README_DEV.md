# 开发指南

## 项目结构

```
shift-fatigue-index-analyzer/
├── src/                    # Python 核心代码
│   ├── models.py           # 数据模型定义
│   ├── config.py           # 配置和权重
│   ├── workload_reader.py  # 工作量数据读取
│   ├── shift_reader.py     # 排班数据读取
│   ├── feature_extractor.py # 疲劳特征提取
│   ├── fatigue_engine.py   # 疲劳指数计算
│   ├── schedule_optimizer.py # 排班优化
│   ├── cli_reporter.py     # CLI 彩色输出
│   ├── cli.py              # 主入口
│   └── config_loader.py    # 配置加载
├── web/                    # Web 可视化
│   ├── src/
│   │   ├── server.ts       # Express API 服务
│   │   ├── main.ts         # 前端入口
│   │   ├── api.ts          # API 客户端
│   │   └── components/     # UI 组件
│   └── index.html
├── tests/                  # 测试文件
├── data/                   # 示例数据
├── scripts/                # 辅助脚本
├── config.yaml             # 配置文件
└── requirements.txt       # Python 依赖
```

## 开发环境

1. 创建虚拟环境：
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate   # Windows
```

2. 安装依赖：
```bash
pip install -r requirements.txt
```

3. 运行测试：
```bash
pytest tests/ -v
```

## Web 前端开发

```bash
cd web
npm install
npm run dev
```

## 数据流程

1. **数据加载**：从 CSV/JSON 文件加载医生工作量、排班数据
2. **特征提取**：计算7天加权工作量、连续值班天数等
3. **指数计算**：基于规则引擎计算疲劳指数
4. **建议生成**：基于指数生成排班优化建议
5. **可视化输出**：CLI 彩色报表 + Web 看板

## 疲劳指数算法

基础分（0-60分）= (7天加权工作量 / 100) × 60

惩罚项：
- 连续值班：每连续1天 +15分（封顶30分）
- 夜班：每次 +10分（封顶20分）
- 特殊病例：每个 +5分（封顶15分）
- 加班：每小时 +2分（封顶15分）

风险等级：
- 低：< 30
- 中：30-50
- 高：50-70
- 极高：>= 70

## 命令行用法

```bash
# 使用模拟数据运行
python src/cli.py --mock

# 使用真实数据运行
python src/cli.py --workload data/workload_sample.csv --shifts data/shifts_sample.csv

# 输出到文件
python src/cli.py --mock --output result.json
```