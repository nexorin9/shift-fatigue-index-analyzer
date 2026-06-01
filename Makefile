.PHONY: install test clean run mock help web-install web-dev web-build lint

help:
	@echo "可用命令:"
	@echo "  make install    - 安装 Python 依赖"
	@echo "  make test      - 运行测试"
	@echo "  make run       - 运行 CLI（使用模拟数据）"
	@echo "  make clean     - 清理缓存文件"
	@echo "  make lint      - 运行代码检查"
	@echo ""
	@echo "Web 前端命令:"
	@echo "  make web-install - 安装 Web 依赖"
	@echo "  make web-dev    - 启动开发服务器"
	@echo "  make web-build  - 构建生产版本"

install:
	pip install -r requirements.txt

test:
	cd shift-fatigue-index-analyzer && python -m pytest tests/ -v

run:
	cd shift-fatigue-index-analyzer && python src/cli.py --mock

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf htmlcov .coverage

lint:
	cd shift-fatigue-index-analyzer && python -m py_compile src/*.py

web-install:
	cd shift-fatigue-index-analyzer/web && npm install

web-dev:
	cd shift-fatigue-index-analyzer/web && npm run dev

web-build:
	cd shift-fatigue-index-analyzer/web && npm run build