FROM ubuntu:22.04
ARG KUBE_VER=v1.33.1
ARG GOARCH=amd64
ARG GOVER=1.22.2

# Install basic dependencies
RUN apt-get update && \
    apt-get install -y \
        wget \
        git \
        curl \
        bash \
        sudo \
        build-essential \
        locales \
        vim \
        bash-completion \
        lsb-release \
        gnupg \
        ca-certificates \
        python3 \
        python3-pip

# Install Python dependencies for kind-init.py
RUN pip3 install PyYAML

#
# Install manually go instead of features, please uncomment if needed:
#
RUN wget https://go.dev/dl/go${GOVER}.linux-{GOARCH}.tar.gz && \
    rm -rf /usr/local/go && \
    tar -C /usr/local -xzf go${GOVER}.linux-${GOARCH}.tar.gz && \
    rm go${GOVER}.linux-${GOARCH}.tar.gz
ENV GOPATH="/go"
ENV PATH="${PATH}:/usr/local/go/bin:${GOPATH}/bin"

#
# Install kind
#
RUN go install sigs.k8s.io/kind@v0.29.0
RUN go install sigs.k8s.io/cloud-provider-kind@v0.4.0
RUN kind completion bash > /etc/bash_completion.d/kind-prompt

#
# install kubectl
#
RUN curl -sLO "https://dl.k8s.io/release/${KUBE_VER}/bin/linux/amd64/kubectl" \
    && curl -sLO "https://dl.k8s.io/release/${KUBE_VER}/bin/linux/amd64/kubectl.sha256" \
    && echo "$(cat kubectl.sha256)  kubectl" | sha256sum --check \
    && chmod +x kubectl \
    && mv kubectl /usr/local/bin/ \
    && rm kubectl.sha256
RUN kubectl completion bash > /etc/bash_completion.d/kubectl-prompt

#
# Install Rust (rustup, cargo) for wasm plugin build support
#
RUN curl https://sh.rustup.rs -sSf | sh -s -- -y
RUN cat <<EOF >> /etc/.bashrc
. $HOME/.cargo/env
EOF

#
# enable bash completion
#
RUN cat <<EOF >>/etc/bash.bashrc
# enable bash completion in interactive shells
if ! shopt -oq posix; then
  if [ -f /usr/share/bash-completion/bash_completion ]; then
    . /usr/share/bash-completion/bash_completion
  elif [ -f /etc/bash_completion ]; then
    . /etc/bash_completion
  fi
fi
EOF

# Clean up apt cache
RUN apt-get clean && rm -rf /var/lib/apt/lists/*