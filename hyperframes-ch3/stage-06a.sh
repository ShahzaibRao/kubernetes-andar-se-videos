#!/bin/bash
# Stage 06a — Lesson 06 §6.1: jq, kube-apiserver install, unit file v1, SA keys, start
source ~/workspace/kubernetes-teaching/hyperframes-ch3/capture-lib.sh

run 30 apt-jq-install 'sudo apt update && sudo apt install -y jq'

run 31 apiserver-download-install 'KUBE_VERSION=v1.34.0
cd ~
curl -fsSLO https://dl.k8s.io/${KUBE_VERSION}/bin/linux/amd64/kube-apiserver
sudo install -m 755 kube-apiserver /usr/local/bin
ls -l /usr/local/bin/kube-apiserver'

run 32 apiserver-service-write-v1 'sudo tee /etc/systemd/system/kube-apiserver.service > /dev/null <<'"'"'EOF'"'"'
[Unit]
Description=Kubernetes API Server
Documentation=https://kubernetes.io
After=etcd.service
Requires=etcd.service

[Service]
Type=notify

ExecStart=/usr/local/bin/kube-apiserver \
    --service-cluster-ip-range=10.96.0.0/12 \
    --service-account-issuer=https://kubernetes.default.svc.cluster.local \
    --service-account-key-file=/etc/kubernetes/pki/sa.pub \
    --service-account-signing-key-file=/etc/kubernetes/pki/sa.key \
    --etcd-cafile=/etc/etcd/pki/ca.crt \
    --etcd-certfile=/etc/etcd/pki/client.crt \
    --etcd-keyfile=/etc/etcd/pki/client.key \
    --etcd-servers=https://127.0.0.1:2379

EnvironmentFile=-/etc/default/%p

Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF'

run 33 apiserver-service-cat-v1 'cat /etc/systemd/system/kube-apiserver.service'
getfile /etc/systemd/system/kube-apiserver.service kube-apiserver.service.v1

run 34 apiserver-sa-keys 'sudo mkdir -p /etc/kubernetes/pki
cd /etc/kubernetes/pki
sudo openssl genrsa -out sa.key 2048
sudo openssl rsa -in sa.key -pubout -out sa.pub
cd
ls -l /etc/kubernetes/pki/'

run 35 apiserver-enable-now 'sudo systemctl daemon-reload
sudo systemctl enable --now kube-apiserver
sleep 3
sudo systemctl is-active kube-apiserver'

run 36 apiserver-status-v1 'sudo systemctl status kube-apiserver --no-pager'

echo "STAGE 06a DONE"
