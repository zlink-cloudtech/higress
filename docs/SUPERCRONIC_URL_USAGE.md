# SUPERCRONIC_URL Configuration for Network Restricted Environments

## Problem
When building in network restricted environments, the build process fails when trying to download supercronic from `https://higress.io/release-binary/supercronic-linux-${TARGETARCH}` due to network connectivity issues.

## Solution
This enhancement allows you to configure a custom SUPERCRONIC_URL to point to a local mirror or accessible URL.

## Usage

### Method 1: Set in Makefile.overrides.mk
Add or modify the SUPERCRONIC_URL variable in `Makefile.overrides.mk`:

```makefile
# Custom SUPERCRONIC_URL for network restricted environments
SUPERCRONIC_URL := https://your-internal-mirror.com/supercronic/supercronic-linux-amd64
```

### Method 2: Set as environment variable
Export the variable before running make:

```bash
export SUPERCRONIC_URL="https://your-internal-mirror.com/supercronic/supercronic-linux-amd64"
make build-gateway-local
```

### Method 3: Inline with make command
```bash
SUPERCRONIC_URL="https://your-internal-mirror.com/supercronic/supercronic-linux-amd64" make build-gateway-local
```

## Default Behavior
If SUPERCRONIC_URL is not set, it will default to:
```
https://higress.io/release-binary/supercronic-linux-${TARGETARCH:-amd64}
```

## Implementation Details
The implementation adds:
1. `SUPERCRONIC_URL` variable in `Makefile.overrides.mk` with a default value
2. Environment variable passing through the build chain: `Makefile.overrides.mk` → `build-istio-image.sh` → `docker-builder` → `Dockerfile.proxyv2`
3. Build argument support in `Dockerfile.proxyv2` to accept custom SUPERCRONIC_URL

## Architecture Support
The URL template supports architecture templating with `${TARGETARCH}` variable, which will be replaced with the actual target architecture (amd64, arm64, etc.) during build.
