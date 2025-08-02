# 构建环境镜像制作指南

本文档介绍如何构建 Higress 项目所需的构建环境镜像（build-tools）。

---

## 概述

使用容器编译时，需要升级原始 build-tools 镜像中的 go 版本，升级到 go1.22.2。

<!-- TODO: 该编译镜像是如何构建的？来自envoy吗？higress-registry.cn-hangzhou.cr.aliyuncs.com/higress/build-tools:34b06c08ee613a15e08c5888ac269ad22f23d23e -->

构建环境镜像（build-tools）作为容器编译基础，执行以下命令构建：

```bash
make build-buildtools-image
```

## 自定义配置

如果想调整镜像名称，可在 `Makefile.overrides.mk` 中设置 `IMG` 变量，例如：

```makefile
IMG:=docker.io/higress/build-tools:latest
```

## 镜像说明

该镜像包含以下组件：

- Go 1.22.2 编译环境
- Docker CLI 支持
- 其他构建工具和依赖

构建完成后，该镜像将用于 Higress 各组件的容器化编译过程。
