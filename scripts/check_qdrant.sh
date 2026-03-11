#!/bin/bash
# Qdrant 服务快速检查和启动脚本

set -e

echo "=========================================="
echo "Qdrant 服务检查"
echo "=========================================="

# 检查 Docker 是否运行
if ! docker info > /dev/null 2>&1; then
    echo "✗ Docker 未运行，请先启动 Docker"
    exit 1
fi

# 检查 Qdrant 容器状态
if docker ps | grep -q qdrant; then
    echo "✓ Qdrant 容器正在运行"

    # 测试连接
    if curl -s http://localhost:6333/collections > /dev/null 2>&1; then
        echo "✓ Qdrant 服务响应正常"
        echo ""
        echo "当前集合:"
        curl -s http://localhost:6333/collections | python3 -m json.tool | grep '"name"' || echo "  (无集合)"
        exit 0
    else
        echo "✗ Qdrant 服务未响应"
        echo ""
        echo "重启 Qdrant 服务..."
        docker-compose restart qdrant
        sleep 3
        exit 1
    fi
else
    echo "✗ Qdrant 容器未运行"
    echo ""
    echo "启动 Qdrant 服务..."
    docker-compose up -d qdrant

    echo "等待服务启动..."
    sleep 5

    if curl -s http://localhost:6333/collections > /dev/null 2>&1; then
        echo "✓ Qdrant 服务启动成功"
        exit 0
    else
        echo "✗ Qdrant 服务启动失败"
        echo ""
        echo "查看日志:"
        docker-compose logs qdrant --tail 20
        exit 1
    fi
fi
