#!/usr/bin/env python3
"""
Kind Cluster Initialization Script

This script creates a Kubernetes cluster using Kind with support for:
- Parameterized Kubernetes version
- Network-restricted environments with proxy registry
- Configuration file support
- Automatic prerequisite checking
"""

import os
import sys
import subprocess
import argparse
import tempfile
import time
import yaml
import logging
from pathlib import Path
from datetime import datetime


class KindClusterManager:
    def __init__(self, cluster_name="higress-cluster", kubernetes_version="v1.33.1", config_file=None, log_level="INFO"):
        self.cluster_name = cluster_name
        self.kubernetes_version = kubernetes_version
        self.config_file = config_file
        self.config = {}
        self.proxy_registries = {}
        self.image_repository = ""
        self.pause_image = ""
        
        # 设置日志
        self.setup_logging(log_level)
        
        if config_file:
            self.load_config()
    
    def setup_logging(self, log_level):
        """设置日志格式和级别"""
        class CustomFormatter(logging.Formatter):
            def format(self, record):
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                return f"[{timestamp} {record.levelname}] {record.getMessage()}"
        
        # 清除现有的handlers
        for handler in logging.root.handlers[:]:
            logging.root.removeHandler(handler)
        
        # 创建新的handler
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(CustomFormatter())
        
        # 配置logger
        logging.basicConfig(
            level=getattr(logging, log_level.upper()),
            handlers=[handler]
        )
        
        self.logger = logging.getLogger(__name__)
        
    def load_config(self):
        """加载配置文件"""
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                self.config = yaml.safe_load(f) or {}
            
            # 从配置文件中获取参数
            if 'cluster_name' in self.config:
                self.cluster_name = self.config['cluster_name']
            if 'kubernetes_version' in self.config:
                self.kubernetes_version = self.config['kubernetes_version']
            if 'proxy_registries' in self.config:
                self.proxy_registries = self.config['proxy_registries']
            if 'image_repository' in self.config:
                self.image_repository = self.config['image_repository']
            if 'pause_image' in self.config:
                self.pause_image = self.config['pause_image']
                
            self.logger.info(f"Loaded configuration from: {self.config_file}")
            if self.proxy_registries:
                self.logger.info(f"Found {len(self.proxy_registries)} proxy registry configurations")
            if self.image_repository:
                self.logger.info(f"Image repository: {self.image_repository}")
            if self.pause_image:
                self.logger.info(f"Pause image: {self.pause_image}")
                
        except FileNotFoundError:
            self.logger.error(f"Configuration file not found: {self.config_file}")
            sys.exit(1)
        except yaml.YAMLError as e:
            self.logger.error(f"Error parsing configuration file: {e}")
            sys.exit(1)
            
    def create_sample_config(self, output_file="kind-config-sample.yaml"):
        """创建示例配置文件"""
        sample_config = {
            "cluster_name": "higress-cluster",
            "kubernetes_version": "v1.33.1",
            "image_repository": "myproxy.example.com/k8s",
            "pause_image": "myproxy.example.com/pause:3.9",
            "log_level": "INFO",
            "proxy_registries": {
                "docker.io": "https://myproxy.example.com/v2/docker.io",
                "k8s.gcr.io": "https://myproxy.example.com/v2/k8s.gcr.io",
                "registry.k8s.io": "https://myproxy.example.com/v2/registry.k8s.io",
                "gcr.io": "https://myproxy.example.com/v2/gcr.io",
                "quay.io": "https://myproxy.example.com/v2/quay.io",
                "ghcr.io": "https://myproxy.example.com/v2/ghcr.io"
            }
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            yaml.dump(sample_config, f, default_flow_style=False, allow_unicode=True)
        
        self.logger.info(f"Sample configuration file created: {output_file}")
        return output_file
    def show_help(self):
        """显示帮助信息"""
        help_text = f"""
Kind Cluster Initialization Script

Usage: {sys.argv[0]} [CLUSTER_NAME] [KUBERNETES_VERSION] --config CONFIG_FILE

Arguments:
  CLUSTER_NAME        Kind集群名称 (默认: higress-cluster)
  KUBERNETES_VERSION  Kubernetes版本 (默认: v1.33.1)
  --config            配置文件路径 (YAML格式，用于设置代理registry)

Configuration File Format (YAML):
  cluster_name: higress-cluster
  kubernetes_version: v1.33.1
  image_repository: myproxy.example.com/k8s
  pause_image: myproxy.example.com/pause:3.9
  log_level: INFO
  proxy_registries:
    docker.io: https://myproxy.example.com/v2/docker.io
    k8s.gcr.io: https://myproxy.example.com/v2/k8s.gcr.io
    registry.k8s.io: https://myproxy.example.com/v2/registry.k8s.io

Examples:
  # 创建默认集群
  python3 {sys.argv[0]}

  # 创建指定名称和版本的集群
  python3 {sys.argv[0]} my-cluster v1.28.0

  # 使用配置文件创建集群（支持代理registry）
  python3 {sys.argv[0]} --config kind-config.yaml

  # 生成示例配置文件
  python3 {sys.argv[0]} --sample-config

  # 显示帮助
  python3 {sys.argv[0]} -h
        """
        print(help_text)

    def run_command(self, command, check=True, capture_output=False):
        """运行命令"""
        try:
            if capture_output:
                result = subprocess.run(command, shell=True, capture_output=True, text=True, check=check)
                return result.stdout.strip()
            else:
                subprocess.run(command, shell=True, check=check)
                return True
        except subprocess.CalledProcessError as e:
            if capture_output:
                return ""
            return False

    def check_prerequisites(self):
        """验证必要工具"""
        self.logger.info("Checking prerequisites...")
        
        tools = {
            "kind": "https://kind.sigs.k8s.io/docs/user/quick-start/#installation",
            "kubectl": "https://kubernetes.io/docs/tasks/tools/",
            "docker": "https://docs.docker.com/get-docker/"
        }
        
        for tool, install_url in tools.items():
            if not self.run_command(f"command -v {tool}", capture_output=True):
                self.logger.error(f"{tool} is not installed or not in PATH")
                self.logger.error(f"Please install {tool}: {install_url}")
                sys.exit(1)
        
        # 检查Docker是否运行
        if not self.run_command("docker info", check=False):
            self.logger.error("Docker is not running")
            self.logger.error("Please start Docker daemon")
            sys.exit(1)
        
        self.logger.info("All prerequisites satisfied")

    def check_cluster_exists(self):
        """检查集群是否已存在"""
        existing_clusters = self.run_command("kind get clusters", capture_output=True)
        if self.cluster_name in existing_clusters.split('\n'):
            self.logger.error(f"Kind cluster '{self.cluster_name}' already exists!")
            self.logger.error(f"Please delete it first: kind delete cluster --name {self.cluster_name}")
            sys.exit(1)

    def create_kind_config(self):
        """创建kind配置文件"""
        config_content = self._generate_config_content()
        
        # 创建临时配置文件
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write(config_content)
            return f.name

    def _generate_config_content(self):
        """生成配置文件内容"""
        if self.proxy_registries or self.image_repository or self.pause_image:
            # 生成镜像仓库镜像配置
            registry_mirrors = []
            for source, proxy in self.proxy_registries.items():
                registry_mirrors.append(f"""        [plugins."io.containerd.grpc.v1.cri".registry.mirrors."{source}"]
          endpoint = ["{proxy}"]""")
            
            registry_config = '\n'.join(registry_mirrors)
            
            # 构建kubeadm配置
            control_plane_patches = []
            worker_patches = []
            
            # pause镜像配置
            if self.pause_image:
                control_plane_patches.append(f"""  - |
    kind: InitConfiguration
    nodeRegistration:
      kubeletExtraArgs:
        pod-infra-container-image: {self.pause_image}""")
        
                worker_patches.append(f"""  - |
    kind: JoinConfiguration
    nodeRegistration:
      kubeletExtraArgs:
        pod-infra-container-image: {self.pause_image}""")
            
            # 集群配置
            cluster_config_parts = [f"kubernetesVersion: {self.kubernetes_version}"]
            if self.image_repository:
                cluster_config_parts.append(f"imageRepository: {self.image_repository}")
            
            control_plane_patches.append(f"""  - |
    kind: ClusterConfiguration
    {chr(10).join('    ' + part for part in cluster_config_parts)}""")
            
            # containerd配置
            containerd_config = ""
            if self.pause_image or self.proxy_registries:
                containerd_parts = []
                if self.pause_image:
                    containerd_parts.append(f'  sandbox_image = "{self.pause_image}"')
                if self.proxy_registries:
                    containerd_parts.append(f"""  [plugins."io.containerd.grpc.v1.cri".registry]
    [plugins."io.containerd.grpc.v1.cri".registry.mirrors]
{registry_config}""")
                
                containerd_config = f"""containerdConfigPatches:
- |-
  [plugins."io.containerd.grpc.v1.cri"]
{chr(10).join('    ' + part for part in containerd_parts)}
"""
            
            # 网络受限环境配置
            config = f"""kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
- role: control-plane
  kubeadmConfigPatches:
{chr(10).join(control_plane_patches)}
- role: worker
  kubeadmConfigPatches:
{chr(10).join(worker_patches)}
{containerd_config}"""
        else:
            # 标准配置
            config = f"""kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
- role: control-plane
  kubeadmConfigPatches:
  - |
    kind: ClusterConfiguration
    kubernetesVersion: {self.kubernetes_version}
- role: worker
"""
        return config

    def create_cluster(self):
        """创建集群"""
        config_file = None
        try:
            config_file = self.create_kind_config()
            self.logger.info(f"Creating Kind cluster with configuration file: {config_file}")
            
            # 创建集群
            cmd = f"kind create cluster --config {config_file} --name {self.cluster_name}"
            self.logger.info(f"Running: {cmd}")
            
            if self.run_command(cmd, check=False):
                self.logger.info(f"Kind cluster '{self.cluster_name}' created successfully!")
                
                # 设置kubectl上下文
                self.logger.info("Setting up kubectl context...")
                self.run_command(f"kubectl cluster-info --context kind-{self.cluster_name}")
                
                # 等待节点就绪
                self.logger.info("Waiting for nodes to be ready...")
                if self.run_command("kubectl wait --for=condition=Ready nodes --all --timeout=300s", check=False):
                    self.logger.info("All nodes are ready!")
                else:
                    self.logger.warning("Timeout waiting for nodes, but cluster may still be starting...")
                
                # 显示集群信息
                self.logger.info("Cluster Information:")
                self.logger.info(f"  Cluster Name: {self.cluster_name}")
                self.logger.info(f"  Context: kind-{self.cluster_name}")
                self.logger.info(f"  Kubernetes Version: {self.kubernetes_version}")
                if self.image_repository:
                    self.logger.info(f"  Image Repository: {self.image_repository}")
                if self.pause_image:
                    self.logger.info(f"  Pause Image: {self.pause_image}")
                if self.proxy_registries:
                    self.logger.info(f"  Proxy Registries: {len(self.proxy_registries)} configured")
                    for source, proxy in self.proxy_registries.items():
                        self.logger.info(f"    {source} -> {proxy}")
                
                self.logger.info("Next Steps:")
                self.logger.info(f"  kubectl cluster-info --context kind-{self.cluster_name}")
                self.logger.info("  kubectl get nodes")
                self.logger.info("To delete the cluster later:")
                self.logger.info(f"  kind delete cluster --name {self.cluster_name}")
                
                return True
            else:
                self.logger.error("Failed to create Kind cluster")
                return False
                
        finally:
            # 清理配置文件
            if config_file and os.path.exists(config_file):
                os.unlink(config_file)

    def run(self):
        """主运行函数"""
        self.logger.info("Kind Cluster Initialization Script")
        self.logger.info("=" * 40)
        self.logger.info(f"Cluster Name: {self.cluster_name}")
        self.logger.info(f"Kubernetes Version: {self.kubernetes_version}")
        if self.config_file:
            self.logger.info(f"Config File: {self.config_file}")
        if self.image_repository:
            self.logger.info(f"Image Repository: {self.image_repository}")
        if self.pause_image:
            self.logger.info(f"Pause Image: {self.pause_image}")
        if self.proxy_registries:
            self.logger.info(f"Proxy Registries: {len(self.proxy_registries)} configured")
        
        self.check_prerequisites()
        self.check_cluster_exists()
        
        if self.create_cluster():
            self.logger.info("Setup completed successfully!")
            return 0
        else:
            return 1


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="Create a Kind Kubernetes cluster with optional proxy registry support",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Create default cluster
  python3 kind-init.py

  # Create cluster with custom name and version
  python3 kind-init.py my-cluster v1.28.0

  # Create cluster with configuration file
  python3 kind-init.py --config kind-config.yaml

  # Generate sample configuration file
  python3 kind-init.py --sample-config

  # Set log level
  python3 kind-init.py --log-level DEBUG
        """
    )
    
    parser.add_argument(
        'cluster_name',
        nargs='?',
        default='higress-cluster',
        help='Kind cluster name (default: higress-cluster)'
    )
    
    parser.add_argument(
        'kubernetes_version',
        nargs='?',
        default='v1.33.1',
        help='Kubernetes version (default: v1.33.1)'
    )
    
    parser.add_argument(
        '--config',
        type=str,
        help='Configuration file path (YAML format)'
    )
    
    parser.add_argument(
        '--sample-config',
        action='store_true',
        help='Generate sample configuration file and exit'
    )
    
    parser.add_argument(
        '--log-level',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default='INFO',
        help='Log level (default: INFO)'
    )
    
    args = parser.parse_args()
    
    # 如果只是生成示例配置文件
    if args.sample_config:
        manager = KindClusterManager(log_level=args.log_level)
        manager.create_sample_config()
        sys.exit(0)
    
    # 创建集群管理器
    manager = KindClusterManager(
        cluster_name=args.cluster_name,
        kubernetes_version=args.kubernetes_version,
        config_file=args.config,
        log_level=args.log_level
    )
    
    sys.exit(manager.run())


if __name__ == "__main__":
    main()
