#!/bin/bash
# Stage 08a — Lesson 08 §8.2-8.3: ReplicaSet demo (no controller yet), controller-manager install
source ~/workspace/kubernetes-teaching/hyperframes-ch3/capture-lib.sh

run 100 replicaset-apply 'kubectl apply -f - <<EOF
apiVersion: apps/v1
kind: ReplicaSet
metadata:
  name: podinfo
spec:
  replicas: 3
  selector:
    matchLabels:
      app: podinfo
  template:
    metadata:
      labels:
        app: podinfo
    spec:
      automountServiceAccountToken: false
      containers:
        - name: podinfo
          image: ghcr.io/stefanprodan/podinfo:latest
EOF'

run 101 replicaset-get 'kubectl get replicaset podinfo'

run 102 pods-app-podinfo-none 'kubectl get pods -l app=podinfo; echo "exit: $?"'

run 103 controller-manager-download-install 'KUBE_VERSION=v1.34.0
cd ~
curl -fsSLO https://dl.k8s.io/${KUBE_VERSION?}/bin/linux/amd64/kube-controller-manager
sudo install -m 755 kube-controller-manager /usr/local/bin
ls -l /usr/local/bin/kube-controller-manager'

run 104 controller-manager-service-write 'sudo tee /etc/systemd/system/kube-controller-manager.service > /dev/null <<'"'"'EOF'"'"'
[Unit]
Description=Kubernetes Controller Manager
Documentation=https://kubernetes.io
After=kube-apiserver.service
Wants=kube-apiserver.service

[Service]
ExecStart=/usr/local/bin/kube-controller-manager \
    --allocate-node-cidrs=true \
    --client-ca-file=/etc/kubernetes/pki/ca.crt \
    --cluster-cidr=10.244.0.0/16 \
    --cluster-name=kubernetes \
    --cluster-signing-cert-file=/etc/kubernetes/pki/ca.crt \
    --cluster-signing-key-file=/etc/kubernetes/pki/ca.key \
    --controllers=*,bootstrapsigner,tokencleaner \
    --kubeconfig=/etc/kubernetes/controller-manager.conf \
    --root-ca-file=/etc/kubernetes/pki/ca.crt \
    --service-account-private-key-file=/etc/kubernetes/pki/sa.key \
    --service-cluster-ip-range=10.96.0.0/12 \
    --use-service-account-credentials=true

Restart=on-failure
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF'

run 105 controller-manager-service-cat 'cat /etc/systemd/system/kube-controller-manager.service'
getfile /etc/systemd/system/kube-controller-manager.service kube-controller-manager.service

run 106 controller-manager-cert '(
cd /etc/kubernetes/pki
sudo openssl genrsa -out controller-manager.key 2048
sudo openssl req -new -key controller-manager.key -out controller-manager.csr -subj "/CN=system:kube-controller-manager"
sudo openssl x509 -req -in controller-manager.csr -out controller-manager.crt \
  -CA ca.crt -CAkey ca.key \
  -days 365
)
ls -l /etc/kubernetes/pki/controller-manager.crt'

run 107 controller-manager-kubeconfig 'sudo kubectl config set-cluster default \
    --kubeconfig=/etc/kubernetes/controller-manager.conf \
    --certificate-authority=/etc/kubernetes/pki/ca.crt \
    --embed-certs=true \
    --server=https://127.0.0.1:6443
sudo kubectl config set-credentials default \
    --kubeconfig=/etc/kubernetes/controller-manager.conf \
    --client-certificate=/etc/kubernetes/pki/controller-manager.crt \
    --client-key=/etc/kubernetes/pki/controller-manager.key \
    --embed-certs=true
sudo kubectl config set-context default \
    --kubeconfig=/etc/kubernetes/controller-manager.conf \
    --cluster=default \
    --user=default
sudo kubectl config use-context default \
    --kubeconfig=/etc/kubernetes/controller-manager.conf'

run 108 controller-manager-kubeconfig-cat-redacted 'sudo cat /etc/kubernetes/controller-manager.conf | sed -E '"'"'s/^([[:space:]]*(certificate-authority-data|client-certificate-data|client-key-data):).*/\1 <REDACTED>/'"'"''

run 109 controller-manager-enable-now 'sudo systemctl daemon-reload
sudo systemctl enable --now kube-controller-manager
sleep 3
sudo systemctl is-active kube-controller-manager'

run 110 controller-manager-status 'sudo systemctl status kube-controller-manager --no-pager'

echo "STAGE 08a DONE"
