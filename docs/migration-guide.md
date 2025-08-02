# 迁移缓存和镜像指南

本文档提供在网络受限环境或离线环境中迁移 Higress 构建所需的缓存和镜像的详细指南。

---

## 1. 迁移卷

待迁移列表：

- go
- gocache
- cache
- crates

执行以下命令保存镜像到本地tar.gz包：（保存到当前目录下的`caches`目录）

```bash
docker run --rm -it \
    -v go:/go \
    -v gocache:/gocache \
    -v cache:/cache \
    -v crates:/crates \
    -v `pwd`/caches:/backup \
    alpine \
    sh -c "tar czf /backup/higress-go.tar.gz -C /go . && \
           tar czf /backup/higress-gocache.tar.gz -C /gocache . && \
           tar czf /backup/higress-cache.tar.gz -C /cache . && \
           tar czf /backup/higress-crates.tar.gz -C /crates ."
```

在目标主机上执行以下命令导入卷：（从当前目录下的`caches`目录导入）

```bash
docker run --rm -it \
    -v go:/go \
    -v gocache:/gocache \
    -v cache:/cache \
    -v crates:/crates \
    -v `pwd`/caches:/backup \
    alpine \
    sh -c "tar xzf /backup/higress-go.tar.gz -C /go && \
           tar xzf /backup/higress-gocache.tar.gz -C /gocache && \
           tar xzf /backup/higress-cache.tar.gz -C /cache && \
           tar xzf /backup/higress-crates.tar.gz -C /crates"
```

## 2. 迁移本地Go缓存

待迁移列表：

- higress-mian-go:/go
- higress-main-gocache: /root/.cache/go-build
- higress-main-cargo: /root/.cargo
- higress-main-rustup: /root/.rustup

执行以下命令保存缓存卷到本地tar.gz包：（保存到当前目录下的`caches`目录）

```bash
docker run --rm -it \
    -v `pwd`/caches:/backup \
    -v higress-main-go:/go \
    -v higress-main-gocache:/gocache \
    -v higress-main-cargo:/cargo \
    -v higress-main-rustup:/rustup \
    alpine \
    tar czf higress-main-go.tar.gz -C /go . \
    && tar czf higress-main-gocache.tar.gz -C /gocache . \
    && tar czf higress-main-cargo.tar.gz -C /cargo . \
    && tar czf higress-main-rustup.tar.gz -C /rustup .
```

在目标主机上执行以下命令导入卷：（从当前目录下的`caches`目录导入）

```bash
docker run --rm -it \
    -v `pwd`/caches:/backup \
    -v higress-main-go:/go \
    -v higress-main-gocache:/gocache \
    -v higress-main-cargo:/cargo \
    -v higress-main-rustup:/rustup \
    alpine \
    sh -c "tar xzf /backup/higress-main-go.tar.gz -C /go && \
           tar xzf /backup/higress-main-gocache.tar.gz -C /gocache && \
           tar xzf /backup/higress-main-cargo.tar.gz -C /cargo && \
           tar xzf /backup/higress-main-rustup.tar.gz -C /rustup"
```

## 3. 迁移镜像

待迁移列表：

- higress-registry.cn-hangzhou.cr.aliyuncs.com/higress/build-tools:34b06c08ee613a15e08c5888ac269ad22f23d23e
    - `make build-buildtools-image`构建的镜像
- higress-registry.cn-hangzhou.cr.aliyuncs.com/higress/build-tools:release-1.19-ef344298e65eeb2d9e2d07b87eb4e715c2def613
- higress-registry.cn-hangzhou.cr.aliyuncs.com/higress/build-tools-proxy:release-1.19-ef344298e65eeb2d9e2d07b87eb4e715c2def613
- gcr.io/istio-testing/build-tools:release-1.19-ef344298e65eeb2d9e2d07b87eb4e715c2def613
- higress-registry.cn-hangzhou.cr.aliyuncs.com/higress/base:2023-07-20T20-50-43
- higress-registry.cn-hangzhou.cr.aliyuncs.com/plugins/wasm-go-builder:go1.20.14-tinygo0.29.0-oras1.0.0
    - wasm-go插件编译镜像

执行以下命令保存镜像到本地tar包：

```bash
docker image save \
    -o higress.build-tools.34b06c.tar \
    higress-registry.cn-hangzhou.cr.aliyuncs.com/higress/build-tools:34b06c08ee613a15e08c5888ac269ad22f23d23e

docker image save \
    -o higress.build-tools.release-1.19-ef3442.tar \
    higress-registry.cn-hangzhou.cr.aliyuncs.com/higress/build-tools:release-1.19-ef344298e65eeb2d9e2d07b87eb4e715c2def613

docker image save \
    -o higress.build-tools-proxy.release-1.19-ef3442.tar \
    higress-registry.cn-hangzhou.cr.aliyuncs.com/higress/build-tools-proxy:release-1.19-ef344298e65eeb2d9e2d07b87eb4e715c2def613

docker image save \
    -o gcr.io.istio-testing.build-tools.release-1.19-ef3442.tar \
    gcr.io/istio-testing/build-tools:release-1.19-ef344298e65eeb2d9e2d07b87eb4e715c2def613

docker image save \
    -o higress.base.2023-07-20T20-50-43.tar \
    higress-registry.cn-hangzhou.cr.aliyuncs.com/higress/base:2023-07-20T20-50-43

docker image save \
    -o higress.wasm-go-builder.go1.20.14-tinygo0.29.0-oras1.0.0.tar \
    higress-registry.cn-hangzhou.cr.aliyuncs.com/plugins/wasm-go-builder:go1.20.14-tinygo0.29.0-oras1.0.0
```

在目标主机上执行以下命令导入镜像：

```bash
docker image load -i higress.build-tools.34b06c.tar
docker image load -i higress.build-tools.release-1.19-ef3442.tar
docker image load -i higress.build-tools-proxy.release-1.19-ef3442.tar
docker image load -i gcr.io.istio-testing.build-tools.release-1.19-ef3442.tar
docker image load -i higress.base.2023-07-20T20-50-43.tar
docker image load -i higress.wasm-go-builder.go1.20.14-tinygo0.29.0-oras1.0.0.tar
```
