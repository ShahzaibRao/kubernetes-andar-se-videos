#!/bin/bash
# Stage 07c — Lesson 07 §7.2-7.3: kube-scheduler install, kubeconfig, start, live test
source ~/workspace/kubernetes-teaching/hyperframes-ch3/capture-lib.sh

run 89 scheduler-download-install 'KUBE_VERSION=v1.34.0
cd ~
curl -fsSLO https://dl.k8s.io/${KUBE_VERSION?}/bin/linux/amd64/kube-scheduler
sudo install -m 755 kube-scheduler /usr/local/bin
ls -l /usr/local/bin/kube-scheduler'

run 90 scheduler-service-write 'sudo tee /etc/systemd/system/kube-scheduler.service > /dev/null <<'"'"'EOF'"'"'
[Unit]
Description=Kubernetes Scheduler
Documentation=https://kubernetes.io
After=kube-apiserver.service
Wants=kube-apiserver.service

[Service]
ExecStart=/usr/local/bin/kube-scheduler --kubeconfig=/etc/kubernetes/scheduler.conf

Restart=on-failure
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF'

run 91 scheduler-service-cat 'cat /etc/systemd/system/kube-scheduler.service'
getfile /etc/systemd/system/kube-scheduler.service kube-scheduler.service

run 92 scheduler-cert 'cd /etc/kubernetes/pki
sudo openssl genrsa -out scheduler.key 2048
sudo openssl req -new -key scheduler.key -out scheduler.csr -subj "/CN=system:kube-scheduler"
sudo openssl x509 -req -in scheduler.csr -out scheduler.crt \
  -CA ca.crt -CAkey ca.key \
  -days 365
cd
ls -l /etc/kubernetes/pki/scheduler.crt'

run 93 scheduler-kubeconfig 'sudo kubectl config set-cluster default \
    --kubeconfig=/etc/kubernetes/scheduler.conf \
    --certificate-authority=/etc/kubernetes/pki/ca.crt \
    --embed-certs=true \
    --server=https://127.0.0.1:6443
sudo kubectl config set-credentials default \
    --kubeconfig=/etc/kubernetes/scheduler.conf \
    --client-certificate=/etc/kubernetes/pki/scheduler.crt \
    --client-key=/etc/kubernetes/pki/scheduler.key \
    --embed-certs=true
sudo kubectl config set-context default \
    --kubeconfig=/etc/kubernetes/scheduler.conf \
    --cluster=default \
    --user=default
sudo kubectl config use-context default \
    --kubeconfig=/etc/kubernetes/scheduler.conf'

run 94 scheduler-kubeconfig-cat-redacted 'sudo cat /etc/kubernetes/scheduler.conf | sed -E '"'"'s/^([[:space:]]*(certificate-authority-data|client-certificate-data|client-key-data):).*/\1 <REDACTED>/'"'"''

run 95 scheduler-enable-now 'sudo systemctl daemon-reload
sudo systemctl enable --now kube-scheduler
sleep 3
sudo systemctl is-active kube-scheduler'

run 96 scheduler-status 'sudo systemctl status kube-scheduler --no-pager'

run 97 podinfo-scheduler-apply 'kubectl apply -f - <<EOF
apiVersion: v1
kind: Pod
metadata:
  name: podinfo-scheduler
spec:
  automountServiceAccountToken: false
  containers:
    - name: podinfo
      image: ghcr.io/stefanprodan/podinfo:latest
EOF'

run 98 podinfo-scheduler-nodename 'sleep 3
kubectl get pod podinfo-scheduler -o jsonpath='"'"'{.spec.nodeName}'"'"'
echo'

run 99 podinfo-scheduler-get-wide 'kubectl get pod podinfo-scheduler -o wide
kubectl get pods -o wide'

echo "STAGE 07c DONE"
