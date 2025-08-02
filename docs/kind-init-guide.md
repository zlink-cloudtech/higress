# Kind 集群初始化指南

Higress 项目提供了用于快速创建开发测试环境的 Kind 集群初始化工具，支持标准环境和网络受限环境。

---

## 1. 工具介绍

Kind集群初始化脚本位于 `tools/hack/kind-init.py`，支持以下功能：

- 参数化配置 Kubernetes 版本
- 网络受限环境的镜像代理配置
- 灵活的日志级别控制
- YAML 配置文件支持

## 2. 基本使用

### 2.1. 快速开始

```bash
# 创建默认集群（集群名：higress-cluster，K8s版本：v1.33.1）
python3 tools/hack/kind-init.py

# 创建指定名称和版本的集群
python3 tools/hack/kind-init.py my-cluster v1.28.0

# 设置日志级别
python3 tools/hack/kind-init.py --log-level DEBUG
```

### 2.2. 查看帮助

```bash
python3 tools/hack/kind-init.py --help
```

## 3. 网络受限环境配置

对于网络受限环境，需要使用配置文件方式来设置镜像代理。

### 3.1. 生成示例配置文件

```bash
python3 tools/hack/kind-init.py --sample-config
```

这将创建 `kind-config-sample.yaml` 文件，包含所有配置项的示例。

### 3.2. 配置文件格式

```yaml
cluster_name: higress-cluster
kubernetes_version: v1.33.1
image_repository: myproxy.example.com/k8s
pause_image: myproxy.example.com/pause:3.9
log_level: INFO
proxy_registries:
  docker.io: https://myproxy.example.com/v2/docker.io
  k8s.gcr.io: https://myproxy.example.com/v2/k8s.gcr.io
  registry.k8s.io: https://myproxy.example.com/v2/registry.k8s.io
  gcr.io: https://myproxy.example.com/v2/gcr.io
  quay.io: https://myproxy.example.com/v2/quay.io
  ghcr.io: https://myproxy.example.com/v2/ghcr.io
```

### 3.3. 配置项说明

| 配置项 | 说明 | 示例值 |
|--------|------|--------|
| `cluster_name` | Kind集群名称 | `higress-cluster` |
| `kubernetes_version` | Kubernetes版本 | `v1.33.1` |
| `image_repository` | Kubernetes组件镜像仓库 | `myproxy.example.com/k8s` |
| `pause_image` | Sandbox容器镜像 | `myproxy.example.com/pause:3.9` |
| `log_level` | 日志级别 | `INFO`, `DEBUG`, `WARNING`, `ERROR` |
| `proxy_registries` | 镜像仓库代理映射 | 键值对，键为原仓库，值为代理地址 |

### 3.4. 使用配置文件

```bash
# 使用自定义配置文件创建集群
python3 tools/hack/kind-init.py --config my-kind-config.yaml
```

## 4. 日志说明

脚本使用 Python logging 模块输出日志，格式为：`[时间 日志级别] 消息`

- **INFO**: 常规操作信息
- **DEBUG**: 详细的调试信息
- **WARNING**: 警告信息  
- **ERROR**: 错误信息

## 5. 清理资源

```bash
# 删除Kind集群
kind delete cluster --name <cluster-name>

# 查看所有集群
kind get clusters
```
