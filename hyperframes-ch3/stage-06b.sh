#!/bin/bash
# Stage 06b — Lesson 06 §6.2-6.3: token file, unit file v2, curl auth demo + namespace CRUD
source ~/workspace/kubernetes-teaching/hyperframes-ch3/capture-lib.sh

run 37 apiserver-token-file 'echo "iximiuz,admin,admin,system:masters" | sudo tee /etc/kubernetes/tokens.csv
cat /etc/kubernetes/tokens.csv'
getfile /etc/kubernetes/tokens.csv tokens.csv

run 38 apiserver-service-write-v2 'sudo tee /etc/systemd/system/kube-apiserver.service > /dev/null <<'"'"'EOF'"'"'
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
    --authorization-mode=Node,RBAC

EnvironmentFile=-/etc/default/%p

Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF'

run 39 apiserver-service-cat-v2 'cat /etc/systemd/system/kube-apiserver.service'
getfile /etc/systemd/system/kube-apiserver.service kube-apiserver.service.v2

run 40 apiserver-restart-auth 'sudo systemctl daemon-reload
sudo systemctl restart kube-apiserver
sleep 3
sudo systemctl is-active kube-apiserver'

run 41 apiserver-curl-no-token-fail 'curl -f -k https://localhost:6443/api/v1/namespaces; echo "curl exit: $?"'

run 42 apiserver-curl-with-token 'curl -f -k -H "Authorization: Bearer iximiuz" https://localhost:6443/api/v1/namespaces'

run 43 apiserver-curl-jq-names 'curl -f -k https://127.0.0.1:6443/api/v1/namespaces \
    -H "Authorization: Bearer iximiuz" \
    | jq -r '"'"'.items[].metadata.name'"'"''

run 44 apiserver-curl-create-ns 'curl -f -k https://127.0.0.1:6443/api/v1/namespaces \
    -H "Authorization: Bearer iximiuz" \
    -X POST \
    -H "Content-Type: application/json" \
    -d '"'"'{
      "apiVersion": "v1",
      "kind": "Namespace",
      "metadata": {
        "name": "test-curl"
      }
    }'"'"''

run 45 apiserver-curl-get-ns 'curl -f -k https://127.0.0.1:6443/api/v1/namespaces/test-curl \
    -H "Authorization: Bearer iximiuz" | jq'

run 46 apiserver-curl-patch-ns 'curl -f -k https://127.0.0.1:6443/api/v1/namespaces/test-curl \
    -H "Authorization: Bearer iximiuz" \
    -X PATCH \
    -H "Content-Type: application/merge-patch+json" \
    -d '"'"'{"metadata": {"labels": {"foo": "bar"}}}'"'"''

run 47 apiserver-curl-get-labels 'curl -f -k https://127.0.0.1:6443/api/v1/namespaces/test-curl \
    -H "Authorization: Bearer iximiuz" | jq '"'"'.metadata.labels'"'"''

echo "STAGE 06b DONE"
