# 云服务器配置完整教程

## 服务器信息
- **公网IP**: 175.178.203.220
- **内网IP**: 10.1.0.17
- **系统**: Ubuntu Server 24.04 LTS 64bit
- **用户**: ubuntu
- **已安装**: Docker CE

---

## 第一部分：SSH 密钥配置

### 步骤1: 检查本地是否有SSH密钥

```bash
# 检查是否已有SSH密钥
ls -la ~/.ssh/id_rsa*
```

**如果没有密钥**，创建新密钥：

```bash
# 生成SSH密钥对
ssh-keygen -t rsa -b 4096 -C "your_email@example.com"

# 按提示操作：
# - 直接回车使用默认路径
# - 设置密码（可选，建议设置）
```

### 步骤2: 获取公钥内容

```bash
# 显示公钥内容
cat ~/.ssh/id_rsa.pub
```

**复制输出的内容**，类似这样：
```
ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAACAQC... your_email@example.com
```

### 步骤3: 在腾讯云控制台配置密钥

1. 登录 [腾讯云控制台](https://console.cloud.tencent.com/)
2. 进入 **轻量应用服务器** → **SSH密钥**
3. 点击 **创建密钥**
4. 选择 **使用已有公钥**
5. 粘贴刚才复制的公钥内容
6. 点击 **确定**
7. 在实例列表中，找到你的实例
8. 点击 **绑定/解绑密钥**
9. 选择刚创建的密钥并绑定

### 步骤4: 测试SSH连接

```bash
# 测试连接
ssh ubuntu@175.178.203.220

# 首次连接会提示：
# Are you sure you want to continue connecting (yes/no)?
# 输入 yes 并回车

# 成功连接后会看到：
# Welcome to Ubuntu 24.04 LTS...
```

**如果连接失败**，使用密码登录（需要在控制台重置密码）：

```bash
ssh ubuntu@175.178.203.220
# 输入密码
```

---

## 第二部分：服务器初始配置

### 步骤1: 更新系统

```bash
# 连接到服务器
ssh ubuntu@175.178.203.220

# 更新软件包列表
sudo apt-get update

# 升级已安装的软件包
sudo apt-get upgrade -y
```

### 步骤2: 验证Docker安装

```bash
# 检查Docker版本
docker --version

# 检查Docker服务状态
sudo systemctl status docker

# 如果Docker未运行，启动它
sudo systemctl start docker
sudo systemctl enable docker
```

### 步骤3: 安装 docker-compose

```bash
# 下载最新版本的 docker-compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose

# 添加执行权限
sudo chmod +x /usr/local/bin/docker-compose

# 验证安装
docker-compose --version
```

### 步骤4: 配置用户权限（可选，避免每次使用sudo）

```bash
# 将当前用户加入docker组
sudo usermod -aG docker $USER

# 重新登录以使权限生效
exit
ssh ubuntu@175.178.203.220

# 测试不用sudo运行docker
docker ps
```

### 步骤5: 创建应用目录

```bash
# 创建部署目录
mkdir -p ~/video-dedup-app
cd ~/video-dedup-app

# 创建子目录
mkdir -p temp_uploads logs

# 验证目录结构
ls -la
```

---

## 第三部分：部署应用

### 方式A: 使用本地自动部署脚本（推荐）

**在你的本地Mac上执行**：

```bash
# 进入项目目录
cd "/Users/qq/Documents/视频搬运app"

# 执行一键部署脚本
./deploy_cloud.sh
```

脚本会自动完成：
1. 创建部署包
2. 上传到服务器
3. 构建Docker镜像
4. 启动服务
5. 配置防火墙
6. 验证部署

**跳过后续手动步骤，直接查看"第四部分：防火墙配置"**

---

### 方式B: 手动部署

#### B1. 上传文件到服务器

**在本地Mac上执行**：

```bash
# 进入项目目录
cd "/Users/qq/Documents/视频搬运app"

# 创建部署包（仅包含必要文件）
./deploy_cloud.sh --package-only

# 上传到服务器
rsync -avz --progress deploy_package/ ubuntu@175.178.203.220:~/video-dedup-app/

# 或使用 scp（较慢）
# scp -r deploy_package/* ubuntu@175.178.203.220:~/video-dedup-app/
```

#### B2. 在服务器上构建和启动

**SSH到服务器**：

```bash
ssh ubuntu@175.178.203.220
cd ~/video-dedup-app
```

**构建Docker镜像**：

```bash
# 构建镜像（首次较慢，约5-10分钟）
sudo docker-compose build --no-cache

# 查看构建的镜像
sudo docker images | grep video-dedup
```

**启动服务**：

```bash
# 启动容器（后台运行）
sudo docker-compose up -d

# 查看容器状态
sudo docker-compose ps

# 应该看到类似：
# NAME                IMAGE               STATUS
# video-dedup-api     video-dedup-api     Up X minutes (healthy)
```

**查看日志**：

```bash
# 实时查看日志
sudo docker-compose logs -f

# 按 Ctrl+C 退出日志查看

# 查看最后100行日志
sudo docker-compose logs --tail=100
```

#### B3. 验证服务运行

**在服务器上测试**：

```bash
# 等待10-15秒让服务完全启动

# 测试健康检查端点
curl http://localhost:8000/health

# 预期返回：
# {"status":"ok","mode":"sync"}
```

如果返回正常，说明服务已成功启动！

---

## 第四部分：防火墙配置

### 步骤1: 配置服务器防火墙（UFW）

**在服务器上执行**：

```bash
# 检查UFW状态
sudo ufw status

# 如果UFW未启用，先启用（注意：先允许SSH，避免锁定）
sudo ufw allow 22/tcp
sudo ufw enable

# 允许端口8000
sudo ufw allow 8000/tcp

# 查看规则
sudo ufw status numbered

# 应该看到：
# Status: active
#
# To                         Action      From
# --                         ------      ----
# 22/tcp                     ALLOW       Anywhere
# 8000/tcp                   ALLOW       Anywhere
```

### 步骤2: 配置腾讯云防火墙（重要！）

**在腾讯云控制台操作**：

1. 登录 [腾讯云控制台](https://console.cloud.tencent.com/)
2. 进入 **轻量应用服务器** → **实例列表**
3. 找到实例 ID: `lhins-1jpu0a75` (IP: 175.178.203.220)
4. 点击实例名称进入详情页
5. 点击 **防火墙** 标签
6. 点击 **添加规则**
7. 配置规则：
   - **应用类型**: 自定义
   - **协议**: TCP
   - **端口**: 8000
   - **策略**: 允许
   - **来源**: 0.0.0.0/0 (允许所有IP)
   - **备注**: 视频处理API
8. 点击 **确定**

**验证防火墙规则**：

规则列表应包含：
```
协议    端口        策略    来源            备注
TCP     22          允许    0.0.0.0/0       SSH
TCP     8000        允许    0.0.0.0/0       视频处理API
```

---

## 第五部分：验证部署

### 步骤1: 从服务器内部测试

```bash
# SSH到服务器
ssh ubuntu@175.178.203.220

# 测试健康检查
curl http://localhost:8000/health

# 测试获取策略列表
curl http://localhost:8000/strategies
```

预期返回：
```json
{"status":"ok","mode":"sync"}
```

### 步骤2: 从本地Mac测试

**在本地终端执行**：

```bash
# 测试健康检查
curl http://175.178.203.220:8000/health

# 测试策略列表
curl http://175.178.203.220:8000/strategies
```

**如果返回正常数据**，说明部署成功！

**如果连接超时或拒绝连接**：
1. 检查腾讯云防火墙是否已开放端口8000
2. 等待1-2分钟（防火墙规则生效需要时间）
3. 检查Docker容器是否正常运行：`ssh ubuntu@175.178.203.220 "sudo docker-compose ps"`

### 步骤3: 使用浏览器测试

打开浏览器访问：
```
http://175.178.203.220:8000/health
```

应该看到JSON响应。

---

## 第六部分：常用管理命令

### 查看服务状态

```bash
# SSH到服务器
ssh ubuntu@175.178.203.220
cd ~/video-dedup-app

# 查看容器状态
sudo docker-compose ps

# 查看容器日志
sudo docker-compose logs -f

# 查看资源使用
sudo docker stats
```

### 重启服务

```bash
# 重启所有服务
sudo docker-compose restart

# 仅重启API服务
sudo docker-compose restart api
```

### 停止服务

```bash
# 停止服务但保留容器
sudo docker-compose stop

# 停止并删除容器
sudo docker-compose down
```

### 更新代码并重新部署

**在本地Mac上执行**：

```bash
cd "/Users/qq/Documents/视频搬运app"

# 修改代码后，重新部署
./deploy_cloud.sh

# 脚本会自动：
# 1. 创建新的部署包
# 2. 上传到服务器
# 3. 重新构建镜像
# 4. 重启服务
```

或者**手动更新**：

```bash
# 上传新代码
rsync -avz --progress deploy_package/ ubuntu@175.178.203.220:~/video-dedup-app/

# SSH到服务器
ssh ubuntu@175.178.203.220
cd ~/video-dedup-app

# 重新构建并启动
sudo docker-compose down
sudo docker-compose build --no-cache
sudo docker-compose up -d
```

### 清理旧文件

```bash
# SSH到服务器
ssh ubuntu@175.178.203.220

# 清理7天前的上传文件
find ~/video-dedup-app/temp_uploads -type f -mtime +7 -delete

# 清理Docker缓存（释放磁盘空间）
sudo docker system prune -a -f
```

---

## 第七部分：监控和日志

### 实时监控日志

```bash
# 实时查看所有日志
sudo docker-compose logs -f

# 仅查看最近的日志
sudo docker-compose logs --tail=100 -f

# 仅查看API服务日志
sudo docker-compose logs -f api
```

### 检查磁盘空间

```bash
# 查看磁盘使用情况
df -h

# 查看 temp_uploads 目录大小
du -sh ~/video-dedup-app/temp_uploads

# 查看Docker占用空间
sudo docker system df
```

### 设置自动清理（可选）

```bash
# 创建清理脚本
cat > ~/cleanup.sh << 'EOF'
#!/bin/bash
# 删除7天前的上传文件
find ~/video-dedup-app/temp_uploads -type f -mtime +7 -delete
# 清理Docker缓存
docker system prune -f
EOF

chmod +x ~/cleanup.sh

# 添加到crontab（每天凌晨3点执行）
(crontab -l 2>/dev/null; echo "0 3 * * * ~/cleanup.sh >> ~/cleanup.log 2>&1") | crontab -

# 验证crontab
crontab -l
```

---

## 第八部分：故障排除

### 问题1: 无法SSH连接

**症状**: `ssh: connect to host 175.178.203.220 port 22: Connection refused`

**解决**:
1. 检查服务器是否在运行（腾讯云控制台）
2. 检查SSH密钥是否正确配置
3. 尝试使用密码登录（需在控制台重置密码）
4. 检查本地防火墙设置

### 问题2: Docker命令需要sudo

**症状**: `permission denied while trying to connect to the Docker daemon socket`

**解决**:
```bash
# 将用户加入docker组
sudo usermod -aG docker $USER

# 重新登录
exit
ssh ubuntu@175.178.203.220

# 现在可以不用sudo
docker ps
```

### 问题3: 容器启动失败

**症状**: `docker-compose ps` 显示容器状态为 `Exited`

**解决**:
```bash
# 查看详细日志
sudo docker-compose logs api

# 常见原因：
# 1. 端口被占用
sudo lsof -i :8000
sudo kill -9 <PID>

# 2. 代码错误
# 检查日志中的Python错误信息

# 3. 内存不足
free -h
# 如果内存不足，创建swap文件（参考下方）
```

### 问题4: 内存不足

**症状**: 容器频繁重启或处理视频失败

**解决 - 创建Swap文件**:
```bash
# 创建2GB swap文件
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile

# 永久启用
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab

# 验证
free -h
```

### 问题5: 从外网无法访问

**症状**: `curl http://175.178.203.220:8000/health` 超时

**排查步骤**:
```bash
# 1. 在服务器上测试
ssh ubuntu@175.178.203.220
curl http://localhost:8000/health
# 如果这个成功，说明服务正常，是防火墙问题

# 2. 检查容器状态
sudo docker-compose ps
# 应该显示 "Up" 和 "healthy"

# 3. 检查服务器防火墙
sudo ufw status
# 应该允许 8000/tcp

# 4. 检查腾讯云防火墙
# 在控制台确认端口8000已开放

# 5. 检查Docker端口映射
sudo docker-compose ps
# 应该显示 "0.0.0.0:8000->8000/tcp"
```

### 问题6: 视频处理失败

**症状**: 上传成功但处理失败

**解决**:
```bash
# 查看详细错误日志
sudo docker-compose logs api | grep -i error

# 常见原因：
# 1. FFmpeg错误 - 已在最新代码中修复
# 2. 内存不足 - 添加swap或限制并发
# 3. 磁盘空间不足 - 清理旧文件

# 进入容器调试
sudo docker-compose exec api bash
# 在容器内测试FFmpeg
ffmpeg -version
```

---

## 第九部分：安全加固（可选）

### 1. 修改SSH端口（提高安全性）

```bash
# 编辑SSH配置
sudo nano /etc/ssh/sshd_config

# 找到 #Port 22，改为：
Port 2222

# 重启SSH服务
sudo systemctl restart sshd

# 在腾讯云控制台防火墙中：
# - 添加规则：允许 TCP:2222
# - 暂时保留 TCP:22（测试成功后再删除）

# 使用新端口连接
ssh -p 2222 ubuntu@175.178.203.220
```

### 2. 配置fail2ban（防暴力破解）

```bash
# 安装fail2ban
sudo apt-get install fail2ban -y

# 启动服务
sudo systemctl start fail2ban
sudo systemctl enable fail2ban

# 查看状态
sudo fail2ban-client status
```

### 3. 限制API访问（添加认证）

在未来版本中可以添加API Key认证或JWT认证。

---

## 第十部分：完整部署检查清单

部署完成后，检查以下项目：

- [ ] SSH可以正常连接
- [ ] Docker和docker-compose已安装
- [ ] 应用代码已上传到 `~/video-dedup-app`
- [ ] Docker容器正在运行（`sudo docker-compose ps`显示healthy）
- [ ] 服务器UFW防火墙已开放端口8000
- [ ] 腾讯云防火墙已开放端口8000
- [ ] 在服务器上 `curl localhost:8000/health` 返回正常
- [ ] 从本地 `curl 175.178.203.220:8000/health` 返回正常
- [ ] 浏览器访问 `http://175.178.203.220:8000/health` 成功
- [ ] Flutter应用已更新服务器地址为 `http://175.178.203.220:8000`
- [ ] 重新编译的APK可以连接到云服务器

---

## 快速命令参考

### 连接服务器
```bash
ssh ubuntu@175.178.203.220
```

### 查看服务状态
```bash
cd ~/video-dedup-app
sudo docker-compose ps
sudo docker-compose logs -f
```

### 重启服务
```bash
cd ~/video-dedup-app
sudo docker-compose restart
```

### 更新代码
```bash
# 在本地Mac上
cd "/Users/qq/Documents/视频搬运app"
./deploy_cloud.sh
```

### 测试服务
```bash
# 从任何地方
curl http://175.178.203.220:8000/health
```

---

**创建时间**: 2024-11-30
**服务器**: 175.178.203.220
**状态**: 待部署
**下一步**: 执行部署脚本或按步骤手动部署
