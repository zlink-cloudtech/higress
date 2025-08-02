# 编译指南

[toc]

---

## 前置说明

在编译时，依赖的release包如下：

- envoy: <https://github.com/higress-group/proxy/releases/download/v2.1.7/envoy-symbol-amd64.tar.gz>
- ztunnel: <https://storage.googleapis.com/istio-build/ztunnel/ztunnel-ef6c5df6114de80ddfc6549e61d4e24af8fdf495-amd64>

由于 Higress 当前不支持嵌套的容器编译，即不支持用 container 编译 Higress，且 Higress 又用 container 编译 istio 等组件，因此：

- 编译方式1：具有 go 的本地环境编译，go 版本为 1.22.2
- 编译方式2：具有 go 的容器环境编译，go 版本为 1.22.2，且需要支持"docker-in-docker"

## 网络受限环境配置

对于网络受限或离线环境，请参考以下文档：

- [网络受限环境配置指南](network-restricted-guide.md) - 网络受限环境的完整配置方案
- [迁移缓存和镜像指南](migration-guide.md) - 缓存和镜像的迁移方法
- [构建环境镜像制作指南](build-tools-guide.md) - 自定义构建环境镜像
- [Kind 集群初始化指南](kind-init-guide.md) - 网络受限环境下的 Kind 集群配置

---

## 1. 开发环境

使用VSCode的devcontainer来运行该项目。

---

## 2. 自定义编译配置

### 2.1. 总体配置总结

| 变量 | 默认值 | 说明 |
| ---- | ---- | ---- |
| VERBOSE | 0 | 是否开启详细输出，可选值为`0`或`1` |
| GOPROXY | https://proxy.golang.org,direct | 对于有代理需求的，一定要设置，否则涉及go的编译可能会过不了 |
| ISTIO_ZTUNNEL_BASE_URL | https://storage.googleapis.com/istio-build/ztunnel | ztunnel的下载地址。如果修改该头默认会适用 `gcloud`，因此建议是直接修改 `ISTIO_ZTUNNEL_RELEASE_URL` |
| ZTUNNEL_REPO_SHA | `istio.depsw`文件定义| ztunnel的commit sha值，由`istio.deps`文件定义，`name`为`ZTUNNEL_REPO_SHA`的`lastStableSHA`的值 |
| ISTIO_ZTUNNEL_VERSION | ${ZTUNNEL_REPO_SHA} | ztunnel的版本号 |
| ISTIO_ZTUNNEL_RELEASE_URL | `${ISTIO_ZTUNNEL_BASE_URL}/ztunnel-${ISTIO_ZTUNNEL_VERSION}-${TARGET_ARCH}` | ztunnel的下载地址 |

上述变量可在`Makefile.overrides.mk`中设置。

如果想用一些已经存在的变量，可以查看`setup_env.sh`文件。

### 2.2. 编译配置详解

higress打包后的envoy上传到了"[Github | higress-group/proxy](https://github.com/higress-group/proxy/releases)"，并且默认引用的是带有符号的包`envoy-symbol-$arch.tar.gz`，这可在文件`Makefile.core.mk`中的`ENVOY_PACKAGE_URL_PATTERN`变量看出：

```makefile
export ENVOY_PACKAGE_URL_PATTERN?=https://github.com/higress-group/proxy/releases/download/v2.1.7/envoy-symbol-ARCH.tar.gz
```

- 上面包名有个`ARCH`部分，会被替换成具体架构值。
- 生产环境引用无符号的包似乎更好？
    - TODO: 待验证

如果对envoy进行了二次开发，可以通过`ENVOY_PACKAGE_URL_PATTERN`的值来控制envoy来源。

使用Docker进行编译时，可利用`DOCKER_RUN_OPTIONS`来设置额外的docker运行参数。

### 2.3. 编译各个组件

#### 2.3.1. 编译 Higress Core

执行以下命令构建 higress 二进制文件：

```bash
make build
```

将产出`out/linux_$arch/higress`

#### 2.3.2. 编译 Envoy

执行以下命令构建 envoy：

```bash
make build-envoy
```

将有以下主要产出：

- TODO: envoy产出内容

#### 2.3.3. 编译 Istio

执行以下命令构建 pilot-discovery：

```bash
make build-istio-local
```

将有以下主要产出：

- `external/istio/out/linux_$arch/pilot-discovery`
- `higress-registry.cn-hangzhou.cr.aliyuncs.com/higress/pilot:$commit`

#### 2.3.4. 编译 pilot

执行以下命令构建 pilot：

```bash
make build-pilot-local
```

将有以下主要产出：

- `external/istio/out/linux_$arch/pilot-agent`
- `external/istio/out/linux_$arch/pilot-discovery`

#### 2.3.5. 编译 wasm 插件

执行以下命令构建 wasm 插件：

```bash
# PLUGIN_TYPE=GO|CPP|RUST
PLUGIN_TYPE=GO PLUGIN_NAME="" make build-wasmplugins
```

- PLUGIN_TYPE：指定插件类型，支持`GO`、`CPP`或`RUST`。如果不指定则默认为`GO`。
- PLUGIN_NAME：指定插件名称，默认为`""`，即编译所有插件。（CPP必须指定要编译的插件）

将有以下主要产出：

- `plugins/wasm-$type/extensions/*/plugin.wasm`

#### 2.3.6. 编译 Golang Filter

该组件会被 Gateway 依赖，它是 Envoy 扩展过滤器，Go Filter 允许开发者用 Go 语言编写自定义的网络流量处理逻辑，比如认证、鉴权、日志、流量控制等。

```bash
make build-golang-filter
```

将有以下主要产出：

- plugins/golang-filter/golang-filter_amd64.so
- plugins/golang-filter/golang-filter_arm64.so

#### 2.3.7. 编译 Gateway

执行以下命令构建 Gateway 镜像：

```bash
make build-gateway-local
```

- `VERBOSE=1`：使用该变量可以打开ISTIO的详细输出（通过设置`-x`选项）。

- 该命令不会重新编译envoy，而是直接使用`ENVOY_PACKAGE_URL_PATTERN`指定的包。

编译的时候发现 base 镜像在国外网络中没法下载，如果在国外可能需要手动导入，或者用自己的docker仓库去替换。

完整编译使用`make build-envoy`，编译完成后会放到`external/package`子目录内。

编译的内容：

- golang-filter: `plugins/golang-filter`
- pilot-agent: `external/istio/pilot/cmd/pilot-agent`

最终生成镜像：`higress-registry.cn-hangzhou.cr.aliyuncs.com/higress/proxyv2:$commit`

---

## 引用

- [组件编译说明](https://higress.cn/docs/latest/dev/architecture/?spm=36971b57.37829fe5.0.0.4c751052IqyqG9)
