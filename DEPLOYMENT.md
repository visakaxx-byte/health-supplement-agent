# 服务器部署指南

## 环境要求

- Python 3.9+
- Docker & Docker Compose
- 至少 2GB RAM
- 开放端口：6333 (Qdrant), 7860 (Gradio)

## 部署步骤

### 1. 克隆项目到服务器

```bash
git clone <your-repo-url>
cd health-supplement-agent
```

### 2. 配置环境变量

复制并编辑环境配置：

```bash
cp .dev.env .env
```

编辑 `.env` 文件，设置：

```bash
# DeepSeek API
DEEPSEEK_API_KEY=your_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com

# Qdrant
QDRANT_HOST=localhost
QDRANT_PORT=6333

# Gradio (可选)
GRADIO_SERVER_NAME=0.0.0.0
GRADIO_SERVER_PORT=7860
```

### 3. 启动 Qdrant 向量数据库

```bash
docker-compose up -d
```

验证 Qdrant 运行：

```bash
curl http://localhost:6333/collections
```

### 4. 初始化数据库

```bash
# 安装依赖
pip3 install -r requirements.txt  # 或使用 poetry install

# 初始化 SQLite 数据库
python3 scripts/init_db.py

# 向量化数据并导入 Qdrant
cd vectorizer
python3 -m app.main
```

### 5. 启动 Gradio UI

```bash
python3 app.py
```

UI 将在 `http://<your-server-ip>:7860` 可访问。

## 使用 systemd 持久化运行

创建服务文件 `/etc/systemd/system/nutriwell-ui.service`：

```ini
[Unit]
Description=NutriWell Customer Support UI
After=network.target docker.service

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/health-supplement-agent
Environment="PATH=/usr/local/bin:/usr/bin:/bin"
ExecStart=/usr/bin/python3 app.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

启用并启动服务：

```bash
sudo systemctl daemon-reload
sudo systemctl enable nutriwell-ui
sudo systemctl start nutriwell-ui
sudo systemctl status nutriwell-ui
```

## 使用 Nginx 反向代理（推荐）

配置 Nginx：

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:7860;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## 故障排查

### Qdrant 连接失败

```bash
# 检查容器状态
docker ps | grep qdrant

# 查看日志
docker logs health-supplement-agent-qdrant-1

# 重启容器
docker-compose restart
```

### Gradio localhost 不可访问错误

确保 `app.py` 中使用 `server_name="0.0.0.0"`，或设置环境变量：

```bash
export GRADIO_SERVER_NAME=0.0.0.0
python3 app.py
```

### 依赖冲突

```bash
# 使用虚拟环境
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 安全建议

1. 使用防火墙限制端口访问
2. 配置 HTTPS（使用 Let's Encrypt）
3. 不要在 `.env` 文件中硬编码敏感信息
4. 定期更新依赖包
5. 使用环境变量管理 API 密钥

## 监控

查看实时日志：

```bash
# Gradio UI
journalctl -u nutriwell-ui -f

# Qdrant
docker logs -f health-supplement-agent-qdrant-1
```
