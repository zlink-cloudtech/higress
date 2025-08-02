# Copyright 2019 Istio Authors
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#    http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

.DEFAULT_GOAL := default

# This repository has been enabled for BUILD_WITH_CONTAINER=1. Some
# test cases fail within Docker, and Mac + Docker isn't quite perfect.
# For more information see: https://github.com/istio/istio/pull/19322/

# for compiling in container
BUILD_WITH_CONTAINER ?= 0
CONTAINER_OPTIONS = --mount type=bind,source=/tmp,destination=/tmp --net=host

GENERATE_API ?= 0

# release
# ENVOY_PACKAGE_URL_PATTERN ?= http|https|file://...
# ISTIO_ZTUNNEL_RELEASE_URL ?= http|https|file://...
# SUPERCRONIC_URL           ?= http|https|file://...

# debug
VERBOSE ?= 0


ifeq ($(GENERATE_API),1)
BUILD_WITH_CONTAINER = 1
IMAGE_VERSION=release-1.19-ef344298e65eeb2d9e2d07b87eb4e715c2def613
endif

ifeq ($(BUILD_WITH_CONTAINER),1)
# create phony targets for the top-level items in the repo
PHONYS := $(shell ls | grep -v Makefile)
.PHONY: $(PHONYS)
$(PHONYS):
	@echo "Running in container: $(MAKE_DOCKER) $@"
	@$(MAKE_DOCKER) $@
endif

# Build buildtools image - this is not part of containerized build process
# as it's building the base infrastructure image itself
build-buildtools-image:
	$(eval IMG := $(shell source tools/hack/setup_env.sh && echo $$IMG))
	$(eval TARGET_ARCH := $(shell source tools/hack/setup_env.sh && echo $$TARGET_ARCH))
	@echo "Building buildtools image with IMG: $(IMG) for architecture: $(TARGET_ARCH)"
	docker build \
		--build-arg GOARCH=$(TARGET_ARCH) \
		-t "$(IMG)" \
		-f docker/Dockerfile.buildtools \
		.
