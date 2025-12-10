# 云服务器快速参考指南

## 服务器信息

- **IP地址**: 175.178.203.220
- **用户名**: ubuntu
- **服务名称**: video-api.service

## 常用命令

### 服务管理

```bash
# 查看服务状态
sudo systemctl status video-api

# 启动服务
sudo systemctl start video-api

# 停止服务
sudo systemctl stop video-api

# 重启服务
sudo systemctl restart video-api

# 查看服务日志
sudo journalctl -u video-api -f

# 查看最近100行日志
sudo journalctl -u video-api -n 100
```

### 进程管理

```bash
# 查看进程
ps aux | grep uvicorn

# 查看端口占用
sudo netstat -tlnp | grep 80

# 查看系统资源
top
htop
```

### 文件管理

```bash
# 查看临时文件
ls -lh /home/ubuntu/video-app/temp_uploads/

# 清理临时文件（谨慎使用）
rm /home/ubuntu/video-app/temp_uploads/*.mp4

# 查看磁盘空间
df -h

# 查看目录大小
du -sh /home/ubuntu/video-app/temp_uploads/
```

## API 端点

### 健康检查
```bash
curl http://175.178.203.220/health
```

**响应示例**:
```json
{"status": "ok", "mode": "sync"}
```

### 上传视频
```bash
curl -X POST http://175.178.203.220/upload \
  -F "file=@video.mp4" \
  -F "strategy=douyin_standard"
```

**响应示例**:
```json
{
  "code": 200,
  "task_id": "uuid-here",
  "msg": "Task started"
}
```

### 查询任务状态
```bash
curl http://175.178.203.220/status/{task_id}
```

**成功响应示例**:
```json
{
  "code": 200,
  "state": "SUCCESS",
  "progress": 100,
  "result": {
    "output_path": "/path/to/output.mp4",
    "download_url": "/static/filename.mp4",
    "processing_time": 30.5,
    "strategy_used": "douyin_standard"
  },
  "msg": "处理完成"
}
```

### 下载处理后的视频
```bash
curl -O http://175.178.203.220/static/{filename}.mp4
```

## 可用策略

| 策略名称 | 描述 | 处理时间 | 适用场景 |
|---------|------|----------|----------|
| `douyin_standard` | 标准模式 | ~35秒 | 平衡效果和质量 |
| `douyin_stealth` | 隐蔽模式 | ~40秒 | 最小化可察觉变化 |
| `douyin_aggressive` | 激进模式 | ~20秒 | 最大化对抗效果 |

## 故障排查

### 服务无法启动

```bash
# 查看详细错误
sudo journalctl -u video-api -n 50

# 检查Python环境
/home/ubuntu/video-app/venv/bin/python3 --version

# 测试手动启动
cd /home/ubuntu/video-app
/home/ubuntu/video-app/venv/bin/uvicorn app.api_sync:app --host 0.0.0.0 --port 80
```

### 处理失败

```bash
# 查看最近的错误日志
sudo journalctl -u video-api | grep ERROR | tail -20

# 检查FFmpeg
ffmpeg -version

# 手动测试处理
cd /home/ubuntu/video-app
/home/ubuntu/video-app/venv/bin/python3 -c "
from app.anti_detection_pipeline import create_anti_detection_pipeline
pipeline = create_anti_detection_pipeline()
result = pipeline.process_with_profile('input.mp4', 'output.mp4', 'douyin_standard')
print(result)
"
```

### 磁盘空间不足

```bash
# 清理旧的临时文件（保留最近的50个）
cd /home/ubuntu/video-app/temp_uploads
ls -t *.mp4 | tail -n +51 | xargs rm -f

# 清理系统日志
sudo journalctl --vacuum-time=7d
```

## 监控指标

### 服务健康检查脚本

创建文件 `/home/ubuntu/check_service.sh`:

```bash
#!/bin/bash

echo "=== 服务状态 ==="
sudo systemctl is-active video-api

echo -e "\n=== API健康检查 ==="
curl -s http://localhost/health

echo -e "\n=== 进程信息 ==="
ps aux | grep uvicorn | grep -v grep | awk '{print "CPU: "$3"% MEM: "$4"%"}'

echo -e "\n=== 磁盘使用 ==="
df -h /home/ubuntu/video-app | tail -1 | awk '{print "使用: "$5" ("$3"/"$2")"}'

echo -e "\n=== 临时文件数 ==="
ls -1 /home/ubuntu/video-app/temp_uploads/*.mp4 2>/dev/null | wc -l
```

使用方法:
```bash
chmod +x /home/ubuntu/check_service.sh
/home/ubuntu/check_service.sh
```

### 添加定时任务清理临时文件

```bash
# 编辑 crontab
crontab -e

# 添加以下行（每天凌晨3点清理7天前的文件）
0 3 * * * find /home/ubuntu/video-app/temp_uploads -name "*.mp4" -mtime +7 -delete
```

## Python 依赖

关键依赖包:
- fastapi
- uvicorn
- numpy
- opencv-python-headless
- Pillow
- scikit-learn
- paramiko

安装命令:
```bash
cd /home/ubuntu/video-app
source venv/bin/activate
pip install -r requirements.txt
```

## 防火墙设置

```bash
# 查看当前规则
sudo ufw status

# 允许HTTP (端口80)
sudo ufw allow 80/tcp

# 允许SSH (端口22)
sudo ufw allow 22/tcp

# 启用防火墙
sudo ufw enable
```

## 系统信息

```bash
# 操作系统版本
lsb_release -a

# 内核版本
uname -r

# Python版本
python3 --version

# FFmpeg版本
ffmpeg -version

# 可用内存
free -h

# CPU信息
lscpu | grep "Model name"
```

## 紧急联系

如遇严重问题：

1. 重启服务: `sudo systemctl restart video-api`
2. 检查日志: `sudo journalctl -u video-api -n 100`
3. 查看系统资源: `top` 或 `htop`
4. 重启服务器: `sudo reboot` (最后手段)

## 备份重要文件

```bash
# 备份配置和代码
tar -czf video-app-backup-$(date +%Y%m%d).tar.gz \
  /home/ubuntu/video-app/app/*.py \
  /home/ubuntu/video-app/requirements.txt \
  /etc/systemd/system/video-api.service

# 查看备份
ls -lh video-app-backup-*.tar.gz
```
