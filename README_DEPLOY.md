# 一键部署指南

## 🚀 三步完成部署

### 步骤1：准备服务器

确保你有一台Linux服务器（Ubuntu/CentOS/Debian）并可以SSH访问。

### 步骤2：配置部署信息

```bash
cp server_config.example server_config
vim server_config
```

填写服务器信息：

```bash
SERVER_HOST=192.168.1.100  # 你的服务器IP
SERVER_USER=root            # SSH用户名
SERVER_KEY=~/.ssh/id_rsa    # SSH密钥路径（可选）
```

### 步骤3：执行部署

```bash
./quick_deploy.sh
```

等待5-10分钟，部署完成！

---

## ✅ 验证部署

访问以下地址确认服务运行：

- **API服务**: http://你的服务器IP:8000
- **API文档**: http://你的服务器IP:8000/docs
- **监控面板**: http://你的服务器IP:5555

---

## 📝 其他部署方式

### 方式1：直接指定服务器

```bash
./deploy_remote.sh -h 192.168.1.100 -u root
```

### 方式2：本地Docker部署

```bash
./deploy.sh
```

---

## 🔧 管理命令

### 查看服务状态

```bash
ssh user@server "cd /opt/video-dedup && docker-compose ps"
```

### 查看日志

```bash
ssh user@server "cd /opt/video-dedup && docker-compose logs -f"
```

### 重启服务

```bash
ssh user@server "cd /opt/video-dedup && docker-compose restart"
```

### 更新代码

```bash
./quick_deploy.sh  # 重新部署即可
```

---

## 💡 使用示例

### 上传视频处理

```bash
curl -X POST "http://服务器IP:8000/upload" \
  -F "file=@video.mp4" \
  -F "strategy=douyin_standard"
```

返回：

```json
{
  "code": 200,
  "task_id": "abc123",
  "msg": "Task started"
}
```

### 查询处理结果

```bash
curl "http://服务器IP:8000/status/abc123"
```

返回：

```json
{
  "status": "done",
  "url": "/static/abc123_out.mp4"
}
```

---

## ❓ 常见问题

**Q: 部署失败怎么办？**

A: 查看日志定位问题：

```bash
./deploy_remote.sh -h 服务器IP 2>&1 | tee deploy.log
```

**Q: 如何修改端口？**

A: 编辑服务器上的 docker-compose.yml 文件

**Q: 如何卸载？**

A: 

```bash
ssh user@server "cd /opt/video-dedup && docker-compose down -v"
```

---

## 📚 详细文档

- 完整部署文档: [DEPLOYMENT.md](DEPLOYMENT.md)
- 系统使用指南: [ENHANCED_GUIDE.md](ENHANCED_GUIDE.md)
- API文档: http://服务器IP:8000/docs

---

**部署时间**: 5-10分钟  
**推荐配置**: 4核 + 8GB + 50GB  
**支持系统**: Ubuntu 18+, CentOS 7+, Debian 9+
