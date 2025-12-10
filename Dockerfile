# 视频反查重系统 - Docker镜像
FROM python:3.9-slim

LABEL maintainer="video-dedup-system"
LABEL description="视频反查重处理系统 - 生产环境镜像"

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    ffmpeg-doc \
    libavcodec-extra \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY app/ ./app/
COPY process_video_production.py .

# 创建必要的目录
RUN mkdir -p temp_uploads logs

# 设置环境变量
ENV PYTHONUNBUFFERED=1
ENV BASE_DIR=/app
ENV UPLOAD_DIR=/app/temp_uploads
ENV LOG_DIR=/app/logs

# 暴露端口
EXPOSE 8000

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/strategies', timeout=5)"

# 默认启动命令（可被docker-compose覆盖）
CMD ["uvicorn", "app.api:app", "--host", "0.0.0.0", "--port", "8000"]
