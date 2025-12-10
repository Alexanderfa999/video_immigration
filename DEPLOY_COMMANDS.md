# 云服务器部署命令清单

快速复制粘贴的命令列表，按顺序执行即可完成部署。

---

## 一、SSH密钥配置（首次部署需要）

### 1. 生成SSH密钥（如果还没有）

```bash
# 检查是否已有密钥
ls -la ~/.ssh/id_rsa.pub

# 如果没有，生成新密钥
ssh-keygen -t rsa -b 4096 -C "your_email@example.com"
# 直接回车使用默认路径

# 查看公钥内容（复制这个内容到腾讯云控制台）
cat ~/.ssh/id_rsa.pub
```

### 2. 在腾讯云控制台配置密钥

访问：https://console.cloud.tencent.com/lighthouse/sshkey

- 创建密钥 → 使用已有公钥 → 粘贴公钥内容
- 绑定到实例 `lhins-1jpu0a75`

### 3. 测试SSH连接

```bash
ssh ubuntu@175.178.203.220
# 首次连接输入 yes
# 成功后输入 exit 退出
```

---

## 二、一键自动部署（推荐）

### 在本地Mac执行

```bash
# 进入项目目录
cd "/Users/qq/Documents/视频搬运app"

# 执行一键部署
./deploy_cloud.sh
```

**自动完成所有步骤，等待完成即可！**

部署成功后跳到"四、验证部署"。

---

## 三、手动部署（如果自动部署失败）

### 步骤1: 准备服务器

```bash
# SSH到服务器
ssh ubuntu@175.178.203.220

# 更新系统
sudo apt-get update
sudo apt-get upgrade -y

# 安装 docker-compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
docker-compose --version

# 配置Docker权限
sudo usermod -aG docker $USER

# 创建应用目录
mkdir -p ~/video-dedup-app/temp_uploads ~/video-dedup-app/logs
cd ~/video-dedup-app

# 退出并重新登录
exit
```

### 步骤2: 上传文件到服务器

**在本地Mac执行**：

```bash
# 进入项目目录
cd "/Users/qq/Documents/视频搬运app"

# 创建部署包
./deploy_cloud.sh --package-only

# 上传到服务器
rsync -avz --progress deploy_package/ ubuntu@175.178.203.220:~/video-dedup-app/
```

### 步骤3: 在服务器上部署

**SSH到服务器**：

```bash
ssh ubuntu@175.178.203.220
cd ~/video-dedup-app

# 构建Docker镜像
sudo docker-compose build --no-cache

# 启动服务
sudo docker-compose up -d

# 查看容器状态
sudo docker-compose ps

# 查看日志
sudo docker-compose logs -f
# 按 Ctrl+C 退出日志查看
```

### 步骤4: 配置防火墙

**在服务器上执行**：

```bash
# 配置UFW防火墙
sudo ufw allow 22/tcp
sudo ufw allow 8000/tcp
sudo ufw enable
sudo ufw status
```

**在腾讯云控制台**：

访问：https://console.cloud.tencent.com/lighthouse/instance/detail

- 点击实例 → 防火墙 → 添加规则
- 协议：TCP，端口：8000，策略：允许

---

## 四、验证部署

### 1. 在服务器上测试

```bash
# SSH到服务器
ssh ubuntu@175.178.203.220

# 测试API
curl http://localhost:8000/health

# 预期返回: {"status":"ok","mode":"sync"}
```

### 2. 从本地Mac测试

```bash
# 测试公网访问
curl http://175.178.203.220:8000/health

# 测试策略列表
curl http://175.178.203.220:8000/strategies
```

### 3. 浏览器测试

打开浏览器访问：
```
http://175.178.203.220:8000/health
```

应该看到JSON响应。

---

## 五、更新Flutter应用

### 1. 修改服务器地址

```bash
cd "/Users/qq/Documents/视频搬运app/flutter_app"

# 编辑 lib/main.dart
# 找到 baseUrl: 'http://10.0.2.2:8000'
# 改为 baseUrl: 'http://175.178.203.220:8000'
```

或者直接用sed命令替换：

```bash
cd "/Users/qq/Documents/视频搬运app/flutter_app"

sed -i '' 's/10\.0\.2\.2:8000/175.178.203.220:8000/g' lib/main.dart

# 验证修改
grep "baseUrl" lib/main.dart
```

### 2. 重新编译APK

```bash
cd "/Users/qq/Documents/视频搬运app/flutter_app"

# 清理旧构建
flutter clean

# 获取依赖
flutter pub get

# 构建APK
flutter build apk --release

# 查看生成的APK
ls -lh build/app/outputs/flutter-apk/app-release.apk
```

### 3. 安装到设备

```bash
# 通过USB安装（需连接Android设备）
adb install build/app/outputs/flutter-apk/app-release.apk

# 或者复制APK到本地
cp build/app/outputs/flutter-apk/app-release.apk ~/Desktop/video-app-cloud.apk
# 然后用微信/QQ发送到手机安装
```

---

## 六、服务管理命令

### 查看状态

```bash
ssh ubuntu@175.178.203.220
cd ~/video-dedup-app

# 查看容器状态
sudo docker-compose ps

# 查看日志
sudo docker-compose logs -f

# 查看资源使用
sudo docker stats
```

### 重启服务

```bash
ssh ubuntu@175.178.203.220
cd ~/video-dedup-app

# 重启服务
sudo docker-compose restart

# 或停止后重新启动
sudo docker-compose down
sudo docker-compose up -d
```

### 更新代码

```bash
# 在本地Mac上
cd "/Users/qq/Documents/视频搬运app"
./deploy_cloud.sh

# 自动完成：上传 → 构建 → 重启
```

### 清理旧文件

```bash
ssh ubuntu@175.178.203.220

# 清理7天前的上传文件
find ~/video-dedup-app/temp_uploads -type f -mtime +7 -delete

# 清理Docker缓存
sudo docker system prune -f
```

---

## 七、常见问题快速修复

### 问题1: SSH连接失败

```bash
# 检查SSH密钥
ls -la ~/.ssh/id_rsa*

# 重新生成密钥
ssh-keygen -t rsa -b 4096

# 查看公钥并添加到腾讯云
cat ~/.ssh/id_rsa.pub
```

### 问题2: Docker权限问题

```bash
ssh ubuntu@175.178.203.220

# 添加用户到docker组
sudo usermod -aG docker $USER

# 重新登录
exit
ssh ubuntu@175.178.203.220

# 测试
docker ps
```

### 问题3: 容器启动失败

```bash
ssh ubuntu@175.178.203.220
cd ~/video-dedup-app

# 查看日志
sudo docker-compose logs api

# 重新构建
sudo docker-compose down
sudo docker-compose build --no-cache
sudo docker-compose up -d
```

### 问题4: 外网无法访问

```bash
# 检查容器状态
ssh ubuntu@175.178.203.220
sudo docker-compose ps

# 检查防火墙
sudo ufw status

# 在服务器上测试
curl http://localhost:8000/health

# 如果本地测试成功，说明是防火墙问题
# 检查腾讯云控制台防火墙设置
```

### 问题5: 内存不足

```bash
ssh ubuntu@175.178.203.220

# 创建2GB swap
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab

# 验证
free -h
```

---

## 八、完整部署流程（复制粘贴版）

如果你是第一次部署，按顺序复制粘贴执行：

```bash
# ========== 在本地Mac执行 ==========

# 1. 生成SSH密钥（如果没有）
ssh-keygen -t rsa -b 4096 -C "your_email@example.com"

# 2. 查看公钥（复制到腾讯云控制台）
cat ~/.ssh/id_rsa.pub

# 3. 测试SSH连接
ssh ubuntu@175.178.203.220
exit

# 4. 进入项目目录
cd "/Users/qq/Documents/视频搬运app"

# 5. 一键部署
./deploy_cloud.sh

# 6. 等待部署完成，测试服务
curl http://175.178.203.220:8000/health

# 7. 修改Flutter应用服务器地址
cd flutter_app
sed -i '' 's/10\.0\.2\.2:8000/175.178.203.220:8000/g' lib/main.dart

# 8. 重新编译APK
flutter clean
flutter pub get
flutter build apk --release

# 9. 安装到手机
adb install build/app/outputs/flutter-apk/app-release.apk
```

---

## 九、监控脚本（可选）

### 设置自动监控和重启

```bash
ssh ubuntu@175.178.203.220

# 创建监控脚本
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

# 在后台运行监控
nohup ~/monitor.sh >> ~/monitor.log 2>&1 &

# 查看监控日志
tail -f ~/monitor.log
```

### 设置定时清理

```bash
ssh ubuntu@175.178.203.220

# 添加定时任务
crontab -e

# 添加以下行（每天凌晨3点清理）
0 3 * * * find ~/video-dedup-app/temp_uploads -type f -mtime +7 -delete
0 3 * * * docker system prune -f >> ~/cleanup.log 2>&1

# 保存并退出（按 Esc，输入 :wq，回车）
```

---

## 十、快速测试上传

### 使用curl测试上传

```bash
# 上传测试视频
curl -X POST http://175.178.203.220:8000/upload \
  -F "file=@temp_uploads/test.mp4" \
  -F "strategy=douyin_standard"

# 记录返回的 task_id

# 查询处理状态
curl http://175.178.203.220:8000/status/{task_id}
```

---

**创建时间**: 2024-11-30
**服务器IP**: 175.178.203.220
**API端口**: 8000

**重要提醒**：
1. SSH密钥必须先配置到腾讯云控制台
2. 腾讯云防火墙必须开放端口8000
3. 部署后记得修改Flutter应用的服务器地址
