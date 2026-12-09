#!/bin/bash
# PHASE D — Lesson 11 kube-proxy + Lesson 12 CoreDNS + final state (131-179).
# Source: chapters/chapter-04-module-4.md §11.1-12.8.
# Notes:
# - §12.1/12.5/12.6 use `kubectl exec client` in the chapter; the real shell pod is
#   client-worker-1 (§10.1), so that name is used.
# - After kubelet restart with 99-dns.conf, OLD pods keep their old resolv.conf
#   (chapter §12.5 note), so client-worker-1 and the Deployment pods are deleted
#   and recreated before the DNS checks (captures 169-170).
set +e
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck disable=SC1091
source "$HERE/capture.sh"

W1_NODE=ip-172-31-39-226
W2_NODE=ip-172-31-34-27
CP_PRIV=172.31.39.12

cap CP 131 delete-replicaset-podinfo <<'STEP'
kubectl delete replicaset podinfo
STEP

cap CP 132 deployment-service-podinfo <<'STEP'
kubectl apply -f - <<EOF
apiVersion: apps/v1
kind: Deployment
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
      containers:
        - name: podinfo
          image: ghcr.io/stefanprodan/podinfo:latest
          ports:
            - containerPort: 9898
---
apiVersion: v1
kind: Service
metadata:
  name: podinfo
spec:
  selector:
    app: podinfo
  ports:
    - port: 80
      targetPort: 9898
EOF
STEP

cap CP 133 svc-endpointslices-pods <<'STEP'
kubectl get svc podinfo
kubectl get endpointslices -l kubernetes.io/service-name=podinfo
kubectl get pods -l app=podinfo -o wide
STEP

cap CP 134 clusterip-curl-fail <<'STEP'
kubectl wait --for=condition=Ready pod -l app=podinfo --timeout=300s
CLUSTER_IP=$(kubectl get svc podinfo -o jsonpath='{.spec.clusterIP}')
echo "CLUSTER_IP=$CLUSTER_IP"
kubectl exec deploy/podinfo -- curl -fsS --max-time 5 "http://${CLUSTER_IP}:80"
STEP

cap W1 135 kube-proxy-install-w1 <<'STEP'
KUBE_VERSION=v1.34.0
cd ~
curl -fsSLO https://dl.k8s.io/${KUBE_VERSION?}/bin/linux/amd64/kube-proxy
sudo install -m 755 kube-proxy /usr/local/bin
STEP

cap W2 136 kube-proxy-install-w2 <<'STEP'
KUBE_VERSION=v1.34.0
cd ~
curl -fsSLO https://dl.k8s.io/${KUBE_VERSION?}/bin/linux/amd64/kube-proxy
sudo install -m 755 kube-proxy /usr/local/bin
STEP

cap W1 137 kube-proxy-service-w1 <<'STEP'
sudo tee /etc/systemd/system/kube-proxy.service > /dev/null <<'EOF'
[Unit]
Description=Kubernetes service proxy
Documentation=https://github.com/kubernetes/kubernetes

[Service]
ExecStart=/usr/local/bin/kube-proxy --config=/etc/kubernetes/kube-proxy/config.yaml

Restart=on-failure
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF
STEP
grab W1 /etc/systemd/system/kube-proxy.service w1-kube-proxy.service sudo

cap W2 138 kube-proxy-service-w2 <<'STEP'
sudo tee /etc/systemd/system/kube-proxy.service > /dev/null <<'EOF'
[Unit]
Description=Kubernetes service proxy
Documentation=https://github.com/kubernetes/kubernetes

[Service]
ExecStart=/usr/local/bin/kube-proxy --config=/etc/kubernetes/kube-proxy/config.yaml

Restart=on-failure
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF
STEP
grab W2 /etc/systemd/system/kube-proxy.service w2-kube-proxy.service sudo

cap CP 139 kube-proxy-cert-kubeconfig <<'STEP'
(
cd /etc/kubernetes/pki
sudo openssl genrsa -out kube-proxy.key 2048
sudo openssl req -new -key kube-proxy.key -out kube-proxy.csr -subj "/CN=system:kube-proxy"
sudo openssl x509 -req -in kube-proxy.csr -out kube-proxy.crt \
  -CA ca.crt -CAkey ca.key \
  -days 365
)
sudo kubectl config set-cluster default \
    --kubeconfig=/etc/kubernetes/kube-proxy.conf \
    --certificate-authority=/etc/kubernetes/pki/ca.crt \
    --embed-certs=true \
    --server=https://control-plane:6443
sudo kubectl config set-credentials default \
    --kubeconfig=/etc/kubernetes/kube-proxy.conf \
    --client-certificate=/etc/kubernetes/pki/kube-proxy.crt \
    --client-key=/etc/kubernetes/pki/kube-proxy.key \
    --embed-certs=true
sudo kubectl config set-context default \
    --kubeconfig=/etc/kubernetes/kube-proxy.conf \
    --cluster=default \
    --user=default
sudo kubectl config use-context default \
    --kubeconfig=/etc/kubernetes/kube-proxy.conf
STEP

caplocal 140 relay-kube-proxy-conf-to-w1 <<'STEP'
set -e
ssh -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i ~/.ssh/id_ed25519 ubuntu@13.51.207.252 'sudo cat /etc/kubernetes/kube-proxy.conf' > /tmp/ch4-kube-proxy.conf
scp -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i ~/.ssh/id_ed25519 /tmp/ch4-kube-proxy.conf ubuntu@16.171.144.30:/tmp/kube-proxy.conf
ssh -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i ~/.ssh/id_ed25519 ubuntu@16.171.144.30 'sudo install -m 644 /tmp/kube-proxy.conf /etc/kubernetes/kube-proxy.conf && sudo chmod 644 /etc/kubernetes/kube-proxy.conf && rm -f /tmp/kube-proxy.conf && ls -l /etc/kubernetes/kube-proxy.conf'
rm -f /tmp/ch4-kube-proxy.conf
STEP

caplocal 141 relay-kube-proxy-conf-to-w2 <<'STEP'
set -e
ssh -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i ~/.ssh/id_ed25519 ubuntu@13.51.207.252 'sudo cat /etc/kubernetes/kube-proxy.conf' > /tmp/ch4-kube-proxy.conf
scp -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i ~/.ssh/id_ed25519 /tmp/ch4-kube-proxy.conf ubuntu@13.60.74.243:/tmp/kube-proxy.conf
ssh -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i ~/.ssh/id_ed25519 ubuntu@13.60.74.243 'sudo install -m 644 /tmp/kube-proxy.conf /etc/kubernetes/kube-proxy.conf && sudo chmod 644 /etc/kubernetes/kube-proxy.conf && rm -f /tmp/kube-proxy.conf && ls -l /etc/kubernetes/kube-proxy.conf'
rm -f /tmp/ch4-kube-proxy.conf
STEP

cap W1 142 kube-proxy-config-w1 <<'STEP'
sudo mkdir -p /etc/kubernetes/kube-proxy
sudo tee /etc/kubernetes/kube-proxy/config.yaml > /dev/null <<'EOF'
apiVersion: kubeproxy.config.k8s.io/v1alpha1
kind: KubeProxyConfiguration
mode: iptables
clusterCIDR: 10.244.0.0/16
clientConnection:
  kubeconfig: /etc/kubernetes/kube-proxy.conf
EOF
STEP
grab W1 /etc/kubernetes/kube-proxy/config.yaml w1-kube-proxy-config.yaml sudo

cap W2 143 kube-proxy-config-w2 <<'STEP'
sudo mkdir -p /etc/kubernetes/kube-proxy
sudo tee /etc/kubernetes/kube-proxy/config.yaml > /dev/null <<'EOF'
apiVersion: kubeproxy.config.k8s.io/v1alpha1
kind: KubeProxyConfiguration
mode: iptables
clusterCIDR: 10.244.0.0/16
clientConnection:
  kubeconfig: /etc/kubernetes/kube-proxy.conf
EOF
STEP
grab W2 /etc/kubernetes/kube-proxy/config.yaml w2-kube-proxy-config.yaml sudo

cap W1 144 kube-proxy-start-w1 <<'STEP'
sudo systemctl daemon-reload
sudo systemctl enable --now kube-proxy
STEP

cap W2 145 kube-proxy-start-w2 <<'STEP'
sudo systemctl daemon-reload
sudo systemctl enable --now kube-proxy
STEP

cap W1 146 kube-proxy-status-w1 <<'STEP'
sudo systemctl status kube-proxy --no-pager
STEP

cap W2 147 kube-proxy-status-w2 <<'STEP'
sudo systemctl status kube-proxy --no-pager
STEP

cap W1 148 kube-services-w1 <<'STEP'
sudo iptables -t nat -L KUBE-SERVICES -n | grep podinfo
STEP

cap W2 149 kube-services-w2 <<'STEP'
sudo iptables -t nat -L KUBE-SERVICES -n | grep podinfo
STEP

cap CP 150 clusterip-curl-success <<'STEP'
CLUSTER_IP=$(kubectl get svc podinfo -o jsonpath='{.spec.clusterIP}')
echo "CLUSTER_IP=$CLUSTER_IP"
kubectl exec deploy/podinfo -- curl -fsS "http://${CLUSTER_IP}:80"
STEP

cap CP 151 clusterip-curl-3x <<'STEP'
CLUSTER_IP=$(kubectl get svc podinfo -o jsonpath='{.spec.clusterIP}')
echo "CLUSTER_IP=$CLUSTER_IP"
for i in 1 2 3; do echo "--- curl $i ---"; kubectl exec deploy/podinfo -- curl -fsS "http://${CLUSTER_IP}:80" | head -c 600; echo; done
STEP

cap CP 152 pod-delete-self-healing <<'STEP'
kubectl delete pod -l app=podinfo --field-selector=status.phase=Running --grace-period=0 --force 2>/dev/null || kubectl delete pod $(kubectl get pods -l app=podinfo -o jsonpath='{.items[0].metadata.name}')
kubectl wait --for=condition=Ready pod -l app=podinfo --timeout=300s
kubectl get endpointslices -l kubernetes.io/service-name=podinfo
CLUSTER_IP=$(kubectl get svc podinfo -o jsonpath='{.spec.clusterIP}')
kubectl exec deploy/podinfo -- curl -fsS "http://${CLUSTER_IP}:80" | head -c 600; echo
STEP

cap CP 153 name-curl-fail <<'STEP'
kubectl exec client-worker-1 -- curl -fsS --max-time 5 "http://podinfo:80"
STEP

cap CP 154 coredns-cert <<'STEP'
(
cd /etc/kubernetes/pki
sudo openssl genrsa -out coredns.key 2048
sudo openssl req -new -key coredns.key -out coredns.csr -subj "/CN=system:coredns"
sudo openssl x509 -req -in coredns.csr -out coredns.crt \
  -CA ca.crt -CAkey ca.key \
  -days 365
)
STEP

cap CP 155 coredns-kubeconfig <<'STEP'
sudo kubectl config set-cluster default \
    --kubeconfig=/etc/kubernetes/coredns.conf \
    --certificate-authority=/etc/kubernetes/pki/ca.crt \
    --embed-certs=true \
    --server=https://127.0.0.1:6443
sudo kubectl config set-credentials default \
    --kubeconfig=/etc/kubernetes/coredns.conf \
    --client-certificate=/etc/kubernetes/pki/coredns.crt \
    --client-key=/etc/kubernetes/pki/coredns.key \
    --embed-certs=true
sudo kubectl config set-context default \
    --kubeconfig=/etc/kubernetes/coredns.conf \
    --cluster=default \
    --user=default
sudo kubectl config use-context default \
    --kubeconfig=/etc/kubernetes/coredns.conf
STEP

cap CP 156 coredns-rbac <<'STEP'
kubectl apply -f - <<EOF
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: system:coredns
rules:
  - apiGroups: [""]
    resources: ["endpoints", "services", "pods", "namespaces"]
    verbs: ["list", "watch"]
  - apiGroups: ["discovery.k8s.io"]
    resources: ["endpointslices"]
    verbs: ["list", "watch"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: system:coredns
subjects:
  - apiGroup: rbac.authorization.k8s.io
    kind: User
    name: system:coredns
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: system:coredns
EOF
STEP

cap CP 157 coredns-download-install <<'STEP'
COREDNS_VERSION=1.12.2
cd ~
curl -fsSLO "https://github.com/coredns/coredns/releases/download/v${COREDNS_VERSION}/coredns_${COREDNS_VERSION}_linux_amd64.tgz"
tar xzf coredns_${COREDNS_VERSION}_linux_amd64.tgz
sudo install -m 755 coredns /usr/local/bin
STEP

cap CP 158 coredns-adduser <<'STEP'
sudo adduser \
    --system \
    --group \
    --disabled-login \
    --disabled-password \
    --home /var/lib/coredns \
    coredns
STEP

cap CP 159 coredns-chown-conf <<'STEP'
sudo chown coredns:coredns /etc/kubernetes/coredns.conf
ls -l /etc/kubernetes/coredns.conf
STEP

cap CP 160 ip-brief-addr <<'STEP'
ip -brief addr
STEP

cap CP 161 coredns-corefile <<'STEP'
sudo mkdir -p /etc/coredns
sudo tee /etc/coredns/Corefile > /dev/null <<'EOF'
.:53 {
    bind ens5
    errors
    health {
        lameduck 5s
    }
    ready
    kubernetes cluster.local in-addr.arpa ip6.arpa {
        kubeconfig /etc/kubernetes/coredns.conf
        pods insecure
        fallthrough in-addr.arpa ip6.arpa
        ttl 30
    }
    forward . /etc/resolv.conf {
        max_concurrent 1000
    }
    cache 30
    loop
    reload
    loadbalance
}
EOF
STEP
grab CP /etc/coredns/Corefile cp-Corefile sudo

cap CP 162 coredns-service <<'STEP'
sudo tee /etc/systemd/system/coredns.service > /dev/null <<'EOF'
[Unit]
Description=CoreDNS DNS server
Documentation=https://coredns.io
After=network.target
After=kube-apiserver.service
Wants=kube-apiserver.service

[Service]
CapabilityBoundingSet=CAP_NET_BIND_SERVICE
AmbientCapabilities=CAP_NET_BIND_SERVICE
NoNewPrivileges=true
User=coredns
WorkingDirectory=/var/lib/coredns
ExecStart=/usr/local/bin/coredns -conf=/etc/coredns/Corefile
ExecReload=/bin/kill -SIGUSR1 $MAINPID
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF
STEP
grab CP /etc/systemd/system/coredns.service cp-coredns.service sudo

cap CP 163 coredns-start <<'STEP'
sudo systemctl daemon-reload
sudo systemctl enable --now coredns
STEP

cap CP 164 coredns-status <<'STEP'
sudo systemctl status coredns --no-pager
curl -s http://127.0.0.1:8080/health; echo
STEP

cap W1 165 dns-conf-w1 <<'STEP'
sudo tee /var/lib/kubelet/config.d/99-dns.conf > /dev/null <<'EOF'
apiVersion: kubelet.config.k8s.io/v1beta1
kind: KubeletConfiguration

clusterDNS:
  - 172.31.39.12
clusterDomain: cluster.local
EOF
STEP
grab W1 /var/lib/kubelet/config.d/99-dns.conf w1-99-dns.conf sudo

cap W2 166 dns-conf-w2 <<'STEP'
sudo tee /var/lib/kubelet/config.d/99-dns.conf > /dev/null <<'EOF'
apiVersion: kubelet.config.k8s.io/v1beta1
kind: KubeletConfiguration

clusterDNS:
  - 172.31.39.12
clusterDomain: cluster.local
EOF
STEP
grab W2 /var/lib/kubelet/config.d/99-dns.conf w2-99-dns.conf sudo

cap W1 167 kubelet-restart-dns-w1 <<'STEP'
sudo systemctl daemon-reload
sudo systemctl restart kubelet
STEP

cap W2 168 kubelet-restart-dns-w2 <<'STEP'
sudo systemctl daemon-reload
sudo systemctl restart kubelet
STEP

cap CP 169 recreate-client-pod <<STEP
kubectl delete pod client-worker-1
kubectl apply -f - <<EOF
apiVersion: v1
kind: Pod
metadata:
  name: client-worker-1
spec:
  nodeName: $W1_NODE
  containers:
    - name: curl
      image: ghcr.io/stefanprodan/podinfo:latest
      command: ["sh", "-c", "sleep infinity"]
EOF
kubectl wait --for=condition=Ready pod client-worker-1 --timeout=300s
STEP

cap CP 170 recreate-deployment-pods <<'STEP'
kubectl delete pod -l app=podinfo
kubectl wait --for=condition=Ready pod -l app=podinfo --timeout=300s
kubectl get pods -l app=podinfo -o wide
STEP

cap CP 171 resolv-conf <<'STEP'
kubectl exec client-worker-1 -- cat /etc/resolv.conf
STEP

cap CP 172 name-curl-podinfo <<'STEP'
kubectl exec client-worker-1 -- curl -fsS --max-time 5 "http://podinfo:80" | head -c 600; echo
STEP

cap CP 173 name-curl-podinfo-default <<'STEP'
kubectl exec client-worker-1 -- curl -fsS --max-time 5 "http://podinfo.default:80" | head -c 600; echo
STEP

cap CP 174 name-curl-podinfo-svc <<'STEP'
kubectl exec client-worker-1 -- curl -fsS --max-time 5 "http://podinfo.default.svc:80" | head -c 600; echo
STEP

cap CP 175 name-curl-podinfo-fqdn <<'STEP'
kubectl exec client-worker-1 -- curl -fsS --max-time 5 "http://podinfo.default.svc.cluster.local:80" | head -c 600; echo
STEP

cap CP 176 final-cluster-state <<'STEP'
kubectl get nodes
kubectl get pods -o wide
kubectl get svc
kubectl get deployments
kubectl get csr
STEP

cap W1 177 final-services-w1 <<'STEP'
sudo systemctl is-active kubelet flanneld kube-proxy
ip route show
STEP

cap W2 178 final-services-w2 <<'STEP'
sudo systemctl is-active kubelet flanneld kube-proxy
ip route show
STEP

cap CP 179 final-services-cp <<'STEP'
sudo systemctl is-active etcd kube-apiserver kube-scheduler kube-controller-manager coredns
kubectl cluster-info
STEP

echo "PHASE D DONE"
