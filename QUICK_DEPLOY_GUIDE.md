# 快速部署指南

## 云服务器信息
- **公网IP**: 175.178.203.220
- **系统**: Ubuntu Server 24.04 LTS 64bit
- **用户**: ubuntu
- **已安装**: Docker CE

---

## 一键部署（推荐）

### 第一步：执行部署脚本

```bash
cd "/Users/qq/Documents/视频搬运app"
./deploy_cloud.sh
```

这个脚本会自动完成：
1. ✅ 创建部署包
2. ✅ 上传到云服务器
3. ✅ 在服务器上构建 Docker 镜像
4. ✅ 启动服务容器
5. ✅ 配置防火墙
6. ✅ 验证部署成功

**前提条件**:
- 已配置 SSH 密钥到云服务器
- 本地已安装 `rsync` 和 `ssh`

---

## 手动部署（分步骤）

### 步骤1: 仅创建部署包

```bash
./deploy_cloud.sh --package-only
```

生成的部署包在 `deploy_package/` 目录。

### 步骤2: 上传到服务器

```bash
# 方式1: 使用脚本
./deploy_cloud.sh --upload-only

# 方式2: 手动上传
scp -r deploy_package/* ubuntu@175.178.203.220:~/video-dedup-app/
```

### 步骤3: 在服务器上部署

```bash
# SSH 连接到服务器
ssh ubuntu@175.178.203.220

# 进入部署目录
cd ~/video-dedup-app

# 执行部署脚本
bash setup_server.sh
```

---

## 腾讯云防火墙配置

**重要**: 必须在腾讯云控制台开放端口

1. 登录腾讯云控制台
2. 进入 **轻量应用服务器** → **实例**
3. 选择你的实例
4. 点击 **防火墙**
5. 添加规则:
   - **应用类型**: 自定义
   - **协议**: TCP
   - **端口**: 8000
   - **策略**: 允许
   - **备注**: 视频处理API

---

## 验证部署

### 在服务器上测试

```bash
ssh ubuntu@175.178.203.220
curl http://localhost:8000/health
```

预期返回:
```json
{"status":"ok","mode":"sync"}
```

### 从本地测试

```bash
curl http://175.178.203.220:8000/health
```

如果能访问，说明部署成功！

---

## 部署后的文件结构

服务器上的目录结构：
```
~/video-dedup-app/
├── app/                      # 应用代码
├── temp_uploads/             # 视频上传目录
├── logs/                     # 日志目录
├── Dockerfile                # Docker镜像定义
├── docker-compose.yml        # Docker Compose配置
├── requirements.txt          # Python依赖
└── setup_server.sh          # 服务器部署脚本
```

---

## 常用管理命令

### 查看服务状态

```bash
ssh ubuntu@175.178.203.220
cd ~/video-dedup-app
sudo docker-compose ps
```

### 查看日志

```bash
# 实时查看日志
sudo docker-compose logs -f

# 查看最后100行
sudo docker-compose logs --tail=100
```

### 重启服务

```bash
sudo docker-compose restart
```

### 停止服务

```bash
sudo docker-compose down
```

### 重新部署（更新代码后）

```bash
# 本地执行
cd "/Users/qq/Documents/视频搬运app"
./deploy_cloud.sh

# 会自动：上传新代码 → 重新构建 → 重启服务
```

---

## 更新 Flutter 应用

部署成功后，需要修改 Flutter 应用的服务器地址：

### 修改配置

编辑 `flutter_app/lib/main.dart`:

```dart
return ChangeNotifierProvider(
  create: (_) => VideoProvider(
    // 原来: baseUrl: 'http://10.0.2.2:8000'
    baseUrl: 'http://175.178.203.220:8000'  // 改为云服务器IP
  ),
  child: MaterialApp(
    // ...
  ),
)
```

### 重新编译 APK

```bash
cd flutter_app
flutter build apk
```

编译后的 APK 在:
```
flutter_app/build/app/outputs/flutter-apk/app-release.apk
```

### 安装到手机

```bash
# 通过USB安装
adb install flutter_app/build/app/outputs/flutter-apk/app-release.apk

# 或者直接复制APK到手机安装
```

---

## 故障排除

### 问题1: 无法连接到服务器

**错误**: `ssh: connect to host 175.178.203.220 port 22: Connection refused`

**解决**:
1. 检查SSH密钥是否已在腾讯云控制台配置
2. 确认本地 `~/.ssh/id_rsa` 密钥文件存在
3. 检查防火墙是否开放SSH端口(22)

### 问题2: Docker 构建失败

**错误**: `ERROR: Service 'api' failed to build`

**解决**:
```bash
# SSH到服务器
ssh ubuntu@175.178.203.220
cd ~/video-dedup-app

# 清理旧镜像
sudo docker system prune -a -f

# 重新构建
sudo docker-compose build --no-cache
sudo docker-compose up -d
```

### 问题3: 从公网无法访问服务

**可能原因**:
1. 腾讯云防火墙未开放端口 8000
2. 服务器 ufw 防火墙阻止
3. Docker 容器未正常启动

**检查步骤**:
```bash
# 1. 检查容器状态
sudo docker-compose ps

# 2. 在服务器上测试
curl http://localhost:8000/health

# 3. 检查防火墙
sudo ufw status

# 4. 查看容器日志
sudo docker-compose logs api
```

### 问题4: 视频处理失败

**错误**: FFmpeg filter errors

**解决**: 已在代码中修复了不兼容的滤镜。确保部署的是最新代码：
```bash
./deploy_cloud.sh  # 重新部署
```

---

## 服务监控

### 手动检查

```bash
# 检查API健康状态
curl http://175.178.203.220:8000/health

# 检查容器资源使用
ssh ubuntu@175.178.203.220
sudo docker stats
```

### 设置自动监控（可选）

在服务器上创建监控脚本：

```bash
# 创建 monitor.sh
cat > ~/monitor.sh << 'EOF'
#!/bin/bash
while true; do
  if ! curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "$(date): Service is down, restarting..."
    cd ~/video-dedup-app
    sudo docker-compose restart
  fi
  sleep 60
done
EOF

chmod +x ~/monitor.sh

# 在后台运行
nohup ~/monitor.sh >> ~/monitor.log 2>&1 &
```

---

## 性能优化建议

### 1. 增加内存（如果处理大视频）

修改 `docker-compose.yml`:
```yaml
services:
  api:
    deploy:
      resources:
        limits:
          memory: 2G
```

### 2. 定期清理上传文件

在服务器上设置定时任务：
```bash
# 编辑 crontab
crontab -e

# 添加：每天凌晨3点删除7天前的文件
0 3 * * * find ~/video-dedup-app/temp_uploads -type f -mtime +7 -delete
```

### 3. 启用 Nginx 反向代理（可选）

参考 `CLOUD_DEPLOYMENT_GUIDE.md` 中的 Nginx 配置。

---

## 安全建议

1. **配置HTTPS**: 如果有域名，使用 Let's Encrypt 申请免费证书
2. **限制上传大小**: 在 `api_sync.py` 中设置 `max_upload_size`
3. **添加API认证**: 实现 API Key 或 JWT 认证
4. **定期更新**: `sudo apt-get update && sudo apt-get upgrade`

---

## 下一步

1. ✅ 确认部署成功（访问 http://175.178.203.220:8000/health）
2. ✅ 修改 Flutter 应用服务器地址
3. ✅ 重新编译 APK
4. ✅ 在真机上测试完整流程
5. ✅ 设置监控和备份

---

**创建时间**: 2024-11-30
**服务器IP**: 175.178.203.220
**API端口**: 8000
**部署模式**: Docker (同步处理)
