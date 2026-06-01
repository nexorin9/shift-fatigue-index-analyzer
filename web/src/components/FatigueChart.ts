import { FatigueIndex } from '../types';

interface FatigueChartProps {
  data: FatigueIndex[];
}

export function FatigueChart({ data }: FatigueChartProps) {
  const canvasId = 'fatigue-chart';
  const width = 600;
  const height = 300;
  const padding = 40;

  const maxIndex = 100;
  const barWidth = (width - padding * 2) / Math.max(data.length, 1) - 4;

  const getColor = (index: number): string => {
    if (index < 30) return '#22c55e';
    if (index < 50) return '#eab308';
    if (index < 70) return '#ef4444';
    return '#dc2626';
  };

  return `
    <div class="chart-container">
      <h2>疲劳指数分布图</h2>
      <canvas id="${canvasId}" width="${width}" height="${height}"></canvas>
      <script>
        (function() {
          const canvas = document.getElementById('${canvasId}');
          if (!canvas) return;
          const ctx = canvas.getContext('2d');
          const data = ${JSON.stringify(data)};
          const maxIndex = 100;
          const barWidth = ${barWidth};
          const padding = ${padding};

          ctx.clearRect(0, 0, canvas.width, canvas.height);

          // 绘制坐标轴
          ctx.strokeStyle = '#666';
          ctx.lineWidth = 1;
          ctx.beginPath();
          ctx.moveTo(padding, padding);
          ctx.lineTo(padding, canvas.height - padding);
          ctx.lineTo(canvas.width - padding, canvas.height - padding);
          ctx.stroke();

          // 绘制Y轴刻度线和标签
          ctx.fillStyle = '#666';
          ctx.font = '10px Arial';
          ctx.textAlign = 'right';
          for (let i = 0; i <= 100; i += 25) {
            const y = canvas.height - padding - (i / maxIndex) * (canvas.height - padding * 2);
            ctx.fillText(i.toString(), padding - 5, y + 3);
            ctx.beginPath();
            ctx.moveTo(padding - 3, y);
            ctx.lineTo(padding, y);
            ctx.stroke();
          }

          // 绘制柱状图
          data.forEach((fi, i) => {
            const x = padding + i * (barWidth + 4);
            const barHeight = (fi.index_value / maxIndex) * (canvas.height - padding * 2);
            const y = canvas.height - padding - barHeight;

            ctx.fillStyle = fi.index_value < 30 ? '#22c55e' :
                           fi.index_value < 50 ? '#eab308' :
                           fi.index_value < 70 ? '#ef4444' : '#dc2626';
            ctx.fillRect(x, y, barWidth, barHeight);

            // 绘制数值
            ctx.fillStyle = '#333';
            ctx.font = '10px Arial';
            ctx.textAlign = 'center';
            ctx.fillText(fi.index_value.toFixed(0), x + barWidth / 2, y - 5);

            // 绘制X轴标签
            ctx.fillText(fi.doctor_id, x + barWidth / 2, canvas.height - padding + 15);
          });
        })();
      </script>
    </div>
  `;
}