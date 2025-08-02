# FAQs

## make时，是否有 local 后缀有什么区别？

local意味着只编译当前主机架构的镜像，而不带local则编译所有架构，此时需要docker buildx支持。

## docker buildx build时，本地镜像找不到

TODO: 要看怎么系统的解决buildx的本地镜像问题，以及如何将依赖的镜像加载到docker-in-docker中。
