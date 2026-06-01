import express from 'express';
import cors from 'cors';

const app = express();
const PORT = process.env.PORT || 3001;

app.use(cors());
app.use(express.json());

// 内存存储（生产环境应连接数据库）
let fatigueData: any[] = [];
let recommendations: any[] = [];
let lastUpdate: string = '';

// API路由
app.get('/api/health', (req, res) => {
  res.json({ status: 'ok', timestamp: lastUpdate });
});

app.get('/api/fatigue', (req, res) => {
  res.json({
    data: fatigueData,
    lastUpdate
  });
});

app.get('/api/recommendations', (req, res) => {
  res.json({
    data: recommendations,
    lastUpdate
  });
});

app.post('/api/fatigue', (req, res) => {
  const { fatigueIndices, recs } = req.body;
  fatigueData = fatigueIndices || [];
  recommendations = recs || [];
  lastUpdate = new Date().toISOString();
  res.json({ success: true, timestamp: lastUpdate });
});

// 获取公平性得分
app.get('/api/fairness', (req, res) => {
  res.json({ fairness_score: 0 });
});

app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});