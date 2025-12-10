# 视频反查重系统 - 云服务器部署镜像（同步版本）
FROM python:3.11-slim

LABEL maintainer="video-dedup-system"
LABEL description="视频反查重处理系统 - 云服务器同步版本"

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY app/ ./app/

# 创建必要的目录
RUN mkdir -p /app/temp_uploads /app/logs

# 设置环境变量
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV BASE_DIR=/app
ENV UPLOAD_DIR=/app/temp_uploads
ENV LOG_DIR=/app/logs

# 暴露端口
EXPOSE 8000

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# 启动命令（同步版本API）
CMD ["uvicorn", "app.api_sync:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
