#!/bin/bash
# Stage 06d — Lesson 06 §6.5: Kubernetes CA, apiserver cert, admin cert, unit file v3, client-cert kubeconfig
source ~/workspace/kubernetes-teaching/hyperframes-ch3/capture-lib.sh

run 55 k8s-ca-create 'sudo mkdir -p /etc/kubernetes/pki
cd /etc/kubernetes/pki
sudo openssl genrsa -out ca.key 2048
sudo openssl req -x509 -new -nodes -key ca.key -out ca.crt -subj "/CN=kubernetes" -sha256 -days 3650
ls -l ca.crt ca.key'

run 56 apiserver-cnf-write 'cd /etc/kubernetes/pki
cat <<EOF | sudo tee apiserver.cnf
[ req ]
default_bits       = 2048
distinguished_name = req_distinguished_name
req_extensions     = req_ext
prompt             = no

[ req_distinguished_name ]
CN = kube-apiserver

[ req_ext ]
subjectAltName = @alt_names

[ alt_names ]
DNS.1 = localhost
DNS.2 = kubernetes
DNS.3 = kubernetes.default
DNS.4 = kubernetes.default.svc
DNS.5 = kubernetes.default.svc.cluster.local
DNS.6 = control-plane
IP.1  = 127.0.0.1
IP.2  = ::1
IP.3  = 10.96.0.1
IP.4  = $(hostname -I | awk '"'"'{print $1}'"'"')
EOF'

run 57 apiserver-cnf-cat 'cat /etc/kubernetes/pki/apiserver.cnf'
getfile /etc/kubernetes/pki/apiserver.cnf apiserver.cnf

run 58 apiserver-cert 'cd /etc/kubernetes/pki
sudo openssl genrsa -out apiserver.key 2048
sudo openssl req -new -key apiserver.key -out apiserver.csr -config apiserver.cnf
sudo openssl x509 -req -in apiserver.csr -out apiserver.crt \
  -CA ca.crt -CAkey ca.key \
  -days 365 -extfile apiserver.cnf -extensions req_ext'

run 59 apiserver-ls-crt 'cd /etc/kubernetes/pki
ls -l apiserver.crt'

run 60 admin-cert 'cd /etc/kubernetes/pki
sudo openssl genrsa -out admin.key 2048
sudo openssl req -new -key admin.key -out admin.csr -subj "/CN=admin/O=system:masters"
sudo openssl x509 -req -in admin.csr -out admin.crt \
  -CA ca.crt -CAkey ca.key \
  -days 365
sudo chmod 644 admin.key
ls -l admin.crt admin.key'

run 61 apiserver-service-write-v3 'sudo tee /etc/systemd/system/kube-apiserver.service > /dev/null <<'"'"'EOF'"'"'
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
    --etcd-servers=https://127.0.0.1:2379 \
    --anonymous-auth=false \
    --token-auth-file=/etc/kubernetes/tokens.csv \
    --authorization-mode=Node,RBAC \
    --tls-cert-file=/etc/kubernetes/pki/apiserver.crt \
    --tls-private-key-file=/etc/kubernetes/pki/apiserver.key \
    --client-ca-file=/etc/kubernetes/pki/ca.crt

EnvironmentFile=-/etc/default/%p

Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF'

run 62 apiserver-service-cat-v3 'cat /etc/systemd/system/kube-apiserver.service'
getfile /etc/systemd/system/kube-apiserver.service kube-apiserver.service.v3

run 63 apiserver-restart-tls 'sudo systemctl daemon-reload
sudo systemctl restart kube-apiserver
sleep 3
sudo systemctl is-active kube-apiserver'

run 64 kubeconfig-client-cert 'kubectl config set-cluster default \
    --certificate-authority=/etc/kubernetes/pki/ca.crt \
    --embed-certs=true \
    --server=https://127.0.0.1:6443
kubectl config set-credentials default \
    --client-certificate=/etc/kubernetes/pki/admin.crt \
    --client-key=/etc/kubernetes/pki/admin.key \
    --embed-certs=true
kubectl config set-context default --cluster=default --user=default
kubectl config use-context default'

run 65 kubectl-cluster-info-tls 'kubectl cluster-info'

run 66 kubeconfig-unset-token 'kubectl config unset users.default.token
kubectl config view --minify | sed -E '"'"'s/^([[:space:]]*(certificate-authority-data|client-certificate-data|client-key-data|token):).*/\1 <REDACTED>/'"'"''

run 67 kubectl-cluster-info-after-unset 'kubectl cluster-info'

run 68 kubectl-get-namespaces-after-tls 'kubectl get namespaces'

echo "STAGE 06d DONE"
