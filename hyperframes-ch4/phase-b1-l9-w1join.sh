#!/bin/bash
# PHASE B1 — Lesson 9 part 1: control-plane prep + worker-1 join (captures 55-72).
# Source: chapters/chapter-04-module-4.md §9.2-9.6.
# NOTE on scp: workers have NO private key (~/.ssh holds authorized_keys only),
# so worker->control-plane scp from the chapter cannot run as written. CA copy
# is relayed through this capture machine (CP -> local -> worker -> sudo install).
# Relay commands are captured verbatim in the relay capture files.
set +e
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck disable=SC1091
source "$HERE/capture.sh"

CP_PRIV=172.31.39.12   # VERIFY-1 resolved: hostname -I on 13.51.207.252
W1_NODE=ip-172-31-39-226
W2_NODE=ip-172-31-34-27

cap CP 55 hostname-I <<'STEP'
hostname -I
ip -brief addr
STEP

cap CP 56 apiserver-kubelet-client-cert <<'STEP'
(
cd /etc/kubernetes/pki
sudo openssl genrsa -out apiserver-kubelet-client.key 2048
sudo openssl req -new -key apiserver-kubelet-client.key -out apiserver-kubelet-client.csr -subj "/CN=kube-apiserver-kubelet-client/O=system:masters"
sudo openssl x509 -req -in apiserver-kubelet-client.csr -out apiserver-kubelet-client.crt \
  -CA ca.crt -CAkey ca.key \
  -days 365
)
STEP

cap CP 57 apiserver-service-rewrite <<'STEP'
sudo tee /etc/systemd/system/kube-apiserver.service > /dev/null <<'EOF'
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
    --client-ca-file=/etc/kubernetes/pki/ca.crt \
    --kubelet-client-certificate=/etc/kubernetes/pki/apiserver-kubelet-client.crt \
    --kubelet-client-key=/etc/kubernetes/pki/apiserver-kubelet-client.key \
    --enable-bootstrap-token-auth=true

EnvironmentFile=-/etc/default/%p

Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF
STEP
grab CP /etc/systemd/system/kube-apiserver.service cp-kube-apiserver.service sudo

cap CP 58 apiserver-restart-cluster-info <<'STEP'
sudo systemctl daemon-reload
sudo systemctl restart kube-apiserver
sleep 10
kubectl cluster-info
STEP

cap CP 59 bootstrap-token-secret <<'STEP'
kubectl apply -f - <<EOF
apiVersion: v1
kind: Secret
metadata:
  name: bootstrap-token-abcdef
  namespace: kube-system
type: bootstrap.kubernetes.io/token
stringData:
  token-id: abcdef
  token-secret: 0123456789abcdef
  usage-bootstrap-authentication: "true"
  description: "Bootstrap token for kubelets to authenticate to the API server"
EOF
STEP

cap CP 60 rbac-kubelet-bootstrap <<'STEP'
kubectl apply -f - <<EOF
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: kubelet-bootstrap
subjects:
  - kind: Group
    name: system:bootstrappers
    apiGroup: rbac.authorization.k8s.io
roleRef:
  kind: ClusterRole
  name: system:node-bootstrapper
  apiGroup: rbac.authorization.k8s.io
EOF
STEP

cap CP 61 rbac-node-autoapprove-bootstrap <<'STEP'
kubectl apply -f - <<EOF
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: node-autoapprove-bootstrap
subjects:
  - kind: Group
    name: system:bootstrappers
    apiGroup: rbac.authorization.k8s.io
roleRef:
  kind: ClusterRole
  name: system:certificates.k8s.io:certificatesigningrequests:nodeclient
  apiGroup: rbac.authorization.k8s.io
EOF
STEP

cap CP 62 rbac-node-autoapprove-rotation <<'STEP'
kubectl apply -f - <<EOF
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: node-autoapprove-certificate-rotation
subjects:
  - kind: Group
    name: system:nodes
    apiGroup: rbac.authorization.k8s.io
roleRef:
  kind: ClusterRole
  name: system:certificates.k8s.io:certificatesigningrequests:selfnodeclient
  apiGroup: rbac.authorization.k8s.io
EOF
STEP

cap CP 63 delete-fake-node <<'STEP'
kubectl delete node worker-01
STEP

cap W1 64 kubectl-install <<'STEP'
KUBE_VERSION=v1.34.0
cd ~
curl -fsSLO "https://dl.k8s.io/${KUBE_VERSION}/bin/linux/amd64/kubectl"
sudo install -m 755 kubectl /usr/local/bin
STEP

cap W1 65 hosts-and-pki-dir <<'STEP'
grep -q 'control-plane' /etc/hosts || echo "172.31.39.12 control-plane" | sudo tee -a /etc/hosts
sudo mkdir -p /etc/kubernetes/pki
cat /etc/hosts
STEP

caplocal 66 relay-ca-crt-to-w1 <<'STEP'
scp -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i ~/.ssh/id_ed25519 ubuntu@13.51.207.252:/etc/kubernetes/pki/ca.crt /tmp/ch4-ca.crt
scp -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i ~/.ssh/id_ed25519 /tmp/ch4-ca.crt ubuntu@16.171.144.30:/tmp/ca.crt
ssh -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i ~/.ssh/id_ed25519 ubuntu@16.171.144.30 'sudo install -m 644 /tmp/ca.crt /etc/kubernetes/pki/ca.crt && rm -f /tmp/ca.crt'
rm -f /tmp/ch4-ca.crt
STEP

cap W1 67 verify-ca-crt <<'STEP'
ls -l /etc/kubernetes/pki/ca.crt
sudo openssl x509 -in /etc/kubernetes/pki/ca.crt -noout -subject -dates
STEP

cap W1 68 authnz-conf-x509 <<'STEP'
sudo tee /var/lib/kubelet/config.d/70-authnz.conf > /dev/null <<'EOF'
apiVersion: kubelet.config.k8s.io/v1beta1
kind: KubeletConfiguration

authentication:
  anonymous:
    enabled: false
  webhook:
    enabled: false
  x509:
    clientCAFile: /etc/kubernetes/pki/ca.crt

authorization:
  mode: AlwaysAllow
EOF
STEP
grab W1 /var/lib/kubelet/config.d/70-authnz.conf w1-70-authnz.conf sudo

cap W1 69 bootstrap-kubeconfig <<'STEP'
sudo kubectl config set-cluster default \
    --kubeconfig=/etc/kubernetes/bootstrap-kubelet.conf \
    --certificate-authority=/etc/kubernetes/pki/ca.crt \
    --embed-certs=true \
    --server=https://control-plane:6443
sudo kubectl config set-credentials default \
    --kubeconfig=/etc/kubernetes/bootstrap-kubelet.conf \
    --token=abcdef.0123456789abcdef
sudo kubectl config set-context default \
    --kubeconfig=/etc/kubernetes/bootstrap-kubelet.conf \
    --cluster=default \
    --user=default
sudo kubectl config use-context default \
    --kubeconfig=/etc/kubernetes/bootstrap-kubelet.conf
sudo cat /etc/kubernetes/bootstrap-kubelet.conf
STEP

cap W1 70 kubelet-service-bootstrap-flags <<'STEP'
sudo sed -i 's|^ExecStart=/usr/local/bin/kubelet --config-dir=/var/lib/kubelet/config.d/|ExecStart=/usr/local/bin/kubelet --config-dir=/var/lib/kubelet/config.d/ --bootstrap-kubeconfig=/etc/kubernetes/bootstrap-kubelet.conf --kubeconfig=/etc/kubernetes/kubelet.conf|' /etc/systemd/system/kubelet.service
grep '^ExecStart' /etc/systemd/system/kubelet.service
sudo systemctl daemon-reload
sudo systemctl restart kubelet
STEP

cap CP 71 wait-node-csr <<'STEP'
kubectl wait --for=create node ip-172-31-39-226 --timeout=180s
kubectl get nodes
kubectl get csr
STEP

cap CP 72 describe-node-w1 <<'STEP'
kubectl describe node ip-172-31-39-226
STEP

echo "PHASE B1 DONE"
