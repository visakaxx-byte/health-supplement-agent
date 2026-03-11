#!/usr/bin/env python3
"""
Qdrant Health Check Script
检查 Qdrant 服务是否正常运行
"""
import sys
import requests
from qdrant_client import QdrantClient
from qdrant_client.http.exceptions import UnexpectedResponse


def check_qdrant_http(url: str = "http://localhost:6333") -> bool:
    """通过 HTTP 检查 Qdrant 健康状态"""
    try:
        # Qdrant 没有 /health 端点，使用 /collections 代替
        response = requests.get(f"{url}/collections", timeout=5)
        if response.status_code == 200:
            print(f"✓ Qdrant HTTP 连接正常: {url}")
            return True
        else:
            print(f"✗ Qdrant HTTP 返回异常状态码: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"✗ 无法连接到 Qdrant: {url}")
        return False
    except Exception as e:
        print(f"✗ Qdrant 健康检查失败: {e}")
        return False


def check_qdrant_client(url: str = "http://localhost:6333") -> bool:
    """通过 QdrantClient 检查连接"""
    try:
        # 禁用版本检查避免警告
        client = QdrantClient(
            url=url,
            timeout=5,
            prefer_grpc=False,
            api_key=None,
            https=False
        )
        collections = client.get_collections()
        print(f"✓ Qdrant 客户端连接成功")
        print(f"  当前集合数量: {len(collections.collections)}")
        for col in collections.collections:
            print(f"  - {col.name}")
        return True
    except UnexpectedResponse as e:
        print(f"✗ Qdrant 客户端连接失败: {e}")
        return False
    except Exception as e:
        print(f"✗ Qdrant 客户端异常: {e}")
        return False


def main():
    print("=" * 60)
    print("Qdrant 服务健康检查")
    print("=" * 60)

    http_ok = check_qdrant_http()
    print()
    client_ok = check_qdrant_client()

    print()
    print("=" * 60)
    if http_ok and client_ok:
        print("✓ Qdrant 服务运行正常")
        print("=" * 60)
        sys.exit(0)
    else:
        print("✗ Qdrant 服务异常")
        print()
        print("启动 Qdrant 服务:")
        print("  docker-compose up -d qdrant")
        print()
        print("查看 Qdrant 日志:")
        print("  docker-compose logs qdrant")
        print("=" * 60)
        sys.exit(1)


if __name__ == "__main__":
    main()
