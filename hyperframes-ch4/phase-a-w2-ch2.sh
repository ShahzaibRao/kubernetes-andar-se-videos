#!/bin/bash
# PHASE A — Worker-2 Chapter 2 setup (captures 01-54, mirroring remotion-ch2 numbering).
# Source: chapters/chapter-02-module-2.md. VM: W2 = 13.60.74.243 (fresh).
# Deviations from chapter (recorded): sudoedit replaced by `sudo tee` heredoc
# (sudoedit fails on Ubuntu 22.04 — known bug, Ch3 precedent); journalctl bounded
# with -n 50 --no-pager.
set +e
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck disable=SC1091
source "$HERE/capture.sh"

cap W2 01 apt-install-before-update <<'STEP'
sudo apt install -y iptables jq
STEP

cap W2 02 apt-update <<'STEP'
sudo apt update
STEP

cap W2 03 apt-install <<'STEP'
sudo apt install -y iptables jq
STEP

cap W2 04 containerd-download <<'STEP'
CONTAINERD_VERSION=2.2.1
cd ~
curl -fsSLO "https://github.com/containerd/containerd/releases/download/v${CONTAINERD_VERSION}/containerd-${CONTAINERD_VERSION}-linux-amd64.tar.gz"
STEP

cap W2 05 containerd-extract <<'STEP'
CONTAINERD_VERSION=2.2.1
cd ~
sudo tar xzvfC "containerd-${CONTAINERD_VERSION}-linux-amd64.tar.gz" /usr/local
STEP

cap W2 06 containerd-service <<'STEP'
CONTAINERD_VERSION=2.2.1
sudo wget -P /etc/systemd/system "https://raw.githubusercontent.com/containerd/containerd/v${CONTAINERD_VERSION}/containerd.service"
STEP

cap W2 07 containerd-config <<'STEP'
sudo mkdir -p /etc/containerd
containerd config default | sudo tee /etc/containerd/config.toml > /dev/null
wc -l /etc/containerd/config.toml
STEP

cap W2 08 containerd-start <<'STEP'
sudo systemctl daemon-reload
sudo systemctl enable --now containerd
STEP

cap W2 09 status-containerd <<'STEP'
sudo systemctl status containerd --no-pager
STEP

cap W2 10 journalctl-containerd <<'STEP'
sudo journalctl -u containerd.service -n 50 --no-pager
STEP

cap W2 11 ctr-pull <<'STEP'
sudo ctr images pull ghcr.io/sagikazarmark/docker-hello-world:latest
STEP

cap W2 12 ctr-run-fail <<'STEP'
sudo ctr run --rm ghcr.io/sagikazarmark/docker-hello-world:latest hello
STEP

cap W2 13 runc-install <<'STEP'
RUNC_VERSION=v1.4.0
cd ~
curl -fsSLO "https://github.com/opencontainers/runc/releases/download/${RUNC_VERSION}/runc.amd64"
sudo install -m 755 runc.amd64 /usr/local/bin/runc
STEP

cap W2 14 systemd-cgroup <<'STEP'
sudo sed -i 's/SystemdCgroup = false/SystemdCgroup = true/' /etc/containerd/config.toml
grep 'SystemdCgroup' /etc/containerd/config.toml
STEP

cap W2 15 containerd-restart <<'STEP'
sudo systemctl restart containerd
STEP

cap W2 16 ctr-run-success <<'STEP'
sudo ctr run --rm ghcr.io/sagikazarmark/docker-hello-world:latest hello
STEP

cap W2 17 nerdctl-install <<'STEP'
NERDCTL_VERSION=2.2.1
cd ~
curl -fsSLO "https://github.com/containerd/nerdctl/releases/download/v${NERDCTL_VERSION}/nerdctl-${NERDCTL_VERSION}-linux-amd64.tar.gz"
tar xzvof "nerdctl-${NERDCTL_VERSION}-linux-amd64.tar.gz"
sudo install -m 755 nerdctl /usr/local/bin
STEP

cap W2 18 nerdctl-run-fail <<'STEP'
sudo nerdctl run --rm ghcr.io/stefanprodan/podinfo:latest /home/app/podinfo --version
STEP

cap W2 19 nerdctl0-check <<'STEP'
ip -brief addr | grep nerdctl0
STEP

cap W2 20 nerdctl-host <<'STEP'
sudo nerdctl run --net host --rm ghcr.io/stefanprodan/podinfo:latest /home/app/podinfo --version
STEP

cap W2 21 nerdctl-ps <<'STEP'
sudo nerdctl ps
STEP

cap W2 22 ip-addr <<'STEP'
ip -brief addr
STEP

cap W2 23 cni-install <<'STEP'
CNI_PLUGINS_VERSION=v1.9.0
cd ~
curl -fsSLO "https://github.com/containernetworking/plugins/releases/download/${CNI_PLUGINS_VERSION}/cni-plugins-linux-amd64-${CNI_PLUGINS_VERSION}.tgz"
sudo mkdir -p /opt/cni/bin
sudo tar xzvofC "cni-plugins-linux-amd64-${CNI_PLUGINS_VERSION}.tgz" /opt/cni/bin
STEP

cap W2 24 nerdctl-run-podinfo <<'STEP'
sudo nerdctl run -d --name podinfo -p 9898:9898 ghcr.io/stefanprodan/podinfo:latest
STEP

cap W2 25 nerdctl-ps <<'STEP'
sudo nerdctl ps
STEP

cap W2 26 nerdctl-inspect <<'STEP'
PODINFO_IP=$(sudo nerdctl inspect --format '{{ .NetworkSettings.IPAddress }}' podinfo)
echo "PODINFO_IP=$PODINFO_IP"
STEP

cap W2 27 curl-podinfo <<'STEP'
PODINFO_IP=$(sudo nerdctl inspect --format '{{ .NetworkSettings.IPAddress }}' podinfo)
curl -f "http://${PODINFO_IP}:9898"
STEP

cap W2 28 kubelet-download <<'STEP'
KUBE_VERSION=v1.34.0
cd ~
curl -fsSLO "https://dl.k8s.io/${KUBE_VERSION}/bin/linux/amd64/kubelet"
sudo install -m 755 kubelet /usr/local/bin
STEP

cap W2 29 kubelet-service <<'STEP'
sudo tee /etc/systemd/system/kubelet.service > /dev/null <<'EOF'
[Unit]
Description=Kubernetes Kubelet
Documentation=https://kubernetes.io
After=containerd.service
Requires=containerd.service

[Service]
Type=notify

ExecStart=/usr/local/bin/kubelet --config-dir=/var/lib/kubelet/config.d/

ExecStartPre=-/bin/mkdir -p /var/lib/kubelet/config.d/

Restart=on-failure
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF
STEP
grab W2 /etc/systemd/system/kubelet.service w2-kubelet.service sudo

cap W2 30 cri-conf <<'STEP'
sudo mkdir -p /var/lib/kubelet/config.d
sudo tee /var/lib/kubelet/config.d/99-cri.conf > /dev/null <<'EOF'
apiVersion: kubelet.config.k8s.io/v1beta1
kind: KubeletConfiguration

containerRuntimeEndpoint: unix:///var/run/containerd/containerd.sock
cgroupDriver: systemd
EOF
STEP
grab W2 /var/lib/kubelet/config.d/99-cri.conf w2-99-cri.conf sudo

cap W2 31 kubelet-start <<'STEP'
sudo systemctl daemon-reload
sudo systemctl enable --now kubelet
STEP

cap W2 32 status-kubelet <<'STEP'
sudo systemctl status kubelet --no-pager
STEP

cap W2 33 journalctl-kubelet <<'STEP'
sudo journalctl -u kubelet.service -n 50 --no-pager
STEP

cap W2 34 authnz-conf <<'STEP'
sudo tee /var/lib/kubelet/config.d/70-authnz.conf > /dev/null <<'EOF'
apiVersion: kubelet.config.k8s.io/v1beta1
kind: KubeletConfiguration

authentication:
  anonymous:
    enabled: true
  webhook:
    enabled: false

authorization:
  mode: AlwaysAllow
EOF
STEP
grab W2 /var/lib/kubelet/config.d/70-authnz.conf w2-70-authnz.conf sudo

cap W2 35 kubelet-restart <<'STEP'
sudo systemctl restart kubelet
STEP

cap W2 36 healthz <<'STEP'
curl -k https://localhost:10250/healthz
STEP

cap W2 37 nerdctl-rm-podinfo <<'STEP'
sudo nerdctl rm -f podinfo
STEP

cap W2 38 manifests-mkdir <<'STEP'
sudo mkdir -p /etc/kubernetes/manifests
STEP

cap W2 39 static-pods-conf <<'STEP'
sudo tee /var/lib/kubelet/config.d/50-static-pods.conf > /dev/null <<'EOF'
apiVersion: kubelet.config.k8s.io/v1beta1
kind: KubeletConfiguration

staticPodPath: /etc/kubernetes/manifests
EOF
STEP
grab W2 /var/lib/kubelet/config.d/50-static-pods.conf w2-50-static-pods.conf sudo

cap W2 40 podinfo-yaml <<'STEP'
sudo tee /etc/kubernetes/manifests/podinfo.yaml > /dev/null <<'EOF'
apiVersion: v1
kind: Pod
metadata:
  name: podinfo
spec:
  hostNetwork: true
  containers:
    - name: podinfo
      image: ghcr.io/stefanprodan/podinfo:latest
      ports:
        - containerPort: 9898
EOF
STEP
grab W2 /etc/kubernetes/manifests/podinfo.yaml w2-podinfo.yaml sudo

cap W2 41 kubelet-restart2 <<'STEP'
sudo systemctl restart kubelet
STEP

cap W2 42 pods-api <<'STEP'
curl -sfk https://localhost:10250/pods | jq '.items[0].metadata'
STEP

cap W2 43 curl-9898 <<'STEP'
curl http://localhost:9898 | jq
STEP

cap W2 44 ps-empty <<'STEP'
sudo nerdctl ps
STEP

cap W2 45 namespace-ls <<'STEP'
sudo ctr namespace ls
STEP

cap W2 46 nerdctl-ps-k8s <<'STEP'
sudo nerdctl ps --namespace k8s.io
STEP

cap W2 47 ctr-ls-k8s <<'STEP'
sudo ctr --namespace k8s.io container ls
STEP

cap W2 48 kubeletctl-install <<'STEP'
cd ~
curl -fsSLO https://github.com/cyberark/kubeletctl/releases/download/v1.13/kubeletctl_linux_amd64
sudo install -m 755 kubeletctl_linux_amd64 /usr/local/bin/kubeletctl
kubeletctl version
STEP

cap W2 49 kubeletctl-pods <<'STEP'
kubeletctl pods -s localhost -i
STEP

cap W2 50 crictl-install <<'STEP'
cd ~
curl -fsSLO https://github.com/kubernetes-sigs/cri-tools/releases/download/v1.34.0/crictl-v1.34.0-linux-amd64.tar.gz
sudo tar xzvof crictl-v1.34.0-linux-amd64.tar.gz -C /usr/local/bin
crictl --version
STEP

cap W2 51 crictl-yaml <<'STEP'
sudo tee /etc/crictl.yaml > /dev/null <<'EOF'
runtime-endpoint: unix:///var/run/containerd/containerd.sock
image-endpoint: unix:///var/run/containerd/containerd.sock
EOF
STEP
grab W2 /etc/crictl.yaml w2-crictl.yaml sudo

cap W2 52 crictl-pods <<'STEP'
sudo crictl pods
STEP

cap W2 53 crictl-ps <<'STEP'
sudo crictl ps
STEP

cap W2 54 crictl-no-sudo <<'STEP'
crictl pods
STEP

echo "PHASE A DONE"
ls "$OUTDIR" | wc -l
