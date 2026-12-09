#!/bin/bash
# PHASE C — Lesson 10: Flannel (captures 91-130).
# Source: chapters/chapter-04-module-4.md §10.1-10.9.
# PodCIDRs are read live from the API (not assumed) and substituted into the
# bridge configs and manual routes. Node names are the real hostnames.
set +e
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck disable=SC1091
source "$HERE/capture.sh"

W1_NODE=ip-172-31-39-226
W2_NODE=ip-172-31-34-27
W1_PRIV=172.31.39.226
W2_PRIV=172.31.34.27

sshvm() {
  local vm="$1"; shift
  local ip; ip="$(_vm_ip "$vm")"
  timeout 120 "${SSH_BASE[@]}" "ubuntu@$ip" "$@"
}

W1_CIDR="$(sshvm CP "kubectl get node $W1_NODE -o jsonpath='{.spec.podCIDR}'" 2>/dev/null)"
W2_CIDR="$(sshvm CP "kubectl get node $W2_NODE -o jsonpath='{.spec.podCIDR}'" 2>/dev/null)"
echo "W1_CIDR=$W1_CIDR W2_CIDR=$W2_CIDR"
if [ -z "$W1_CIDR" ] || [ -z "$W2_CIDR" ]; then echo "ERROR: could not read PodCIDRs, aborting phase C"; exit 1; fi

cap W1 91 bridge-conf-w1 <<STEP
sudo tee /etc/cni/net.d/10-bridge.conf > /dev/null <<'EOF'
{
  "cniVersion": "0.3.1",
  "name": "bridge",
  "type": "bridge",
  "bridge": "cni0",
  "isGateway": true,
  "ipMasq": true,
  "ipam": {
    "type": "host-local",
    "ranges": [[{"subnet": "$W1_CIDR"}]],
    "routes": [{"dst": "0.0.0.0/0"}]
  }
}
EOF
STEP
grab W1 /etc/cni/net.d/10-bridge.conf w1-10-bridge.conf sudo

cap W2 92 bridge-conf-w2 <<STEP
sudo tee /etc/cni/net.d/10-bridge.conf > /dev/null <<'EOF'
{
  "cniVersion": "0.3.1",
  "name": "bridge",
  "type": "bridge",
  "bridge": "cni0",
  "isGateway": true,
  "ipMasq": true,
  "ipam": {
    "type": "host-local",
    "ranges": [[{"subnet": "$W2_CIDR"}]],
    "routes": [{"dst": "0.0.0.0/0"}]
  }
}
EOF
STEP
grab W2 /etc/cni/net.d/10-bridge.conf w2-10-bridge.conf sudo

cap CP 93 test-pods-w1 <<STEP
kubectl apply -f - <<EOF
apiVersion: v1
kind: Pod
metadata:
  name: podinfo-worker-1
spec:
  nodeName: $W1_NODE
  containers:
    - name: podinfo
      image: ghcr.io/stefanprodan/podinfo:latest
      ports:
        - containerPort: 9898
---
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
STEP

cap CP 94 same-node-curl <<'STEP'
kubectl wait --for=condition=Ready pod podinfo-worker-1 client-worker-1 --timeout=300s
PODINFO_IP=$(kubectl get pod podinfo-worker-1 -o jsonpath='{.status.podIP}')
echo "PODINFO_IP=$PODINFO_IP"
kubectl exec client-worker-1 -- curl -fsS "http://${PODINFO_IP}:9898/version"
STEP

cap CP 95 test-pod-w2 <<STEP
kubectl apply -f - <<EOF
apiVersion: v1
kind: Pod
metadata:
  name: podinfo-worker-2
spec:
  nodeName: $W2_NODE
  containers:
    - name: podinfo
      image: ghcr.io/stefanprodan/podinfo:latest
      ports:
        - containerPort: 9898
EOF
STEP

cap CP 96 cross-node-curl-fail <<'STEP'
kubectl wait --for=condition=Ready pod podinfo-worker-2 --timeout=300s
PODINFO_IP=$(kubectl get pod podinfo-worker-2 -o jsonpath='{.status.podIP}')
echo "PODINFO_IP=$PODINFO_IP"
kubectl exec client-worker-1 -- curl -fsS --max-time 5 "http://${PODINFO_IP}:9898/version"
STEP

cap W1 97 route-add-w1 <<STEP
sudo ip route add $W2_CIDR via $W2_PRIV
ip route show
STEP

cap W2 98 route-add-w2 <<STEP
sudo ip route add $W1_CIDR via $W1_PRIV
ip route show
STEP

cap CP 99 cross-node-curl-routes <<'STEP'
PODINFO_IP=$(kubectl get pod podinfo-worker-2 -o jsonpath='{.status.podIP}')
echo "PODINFO_IP=$PODINFO_IP"
kubectl exec client-worker-1 -- curl -fsS "http://${PODINFO_IP}:9898/version"
STEP

cap W1 100 route-del-w1 <<STEP
sudo ip route del $W2_CIDR via $W2_PRIV
ip route show
STEP

cap W2 101 route-del-w2 <<STEP
sudo ip route del $W1_CIDR via $W1_PRIV
ip route show
STEP

cap CP 102 flannel-cert <<'STEP'
(
cd /etc/kubernetes/pki
sudo openssl genrsa -out flannel.key 2048
sudo openssl req -new -key flannel.key -out flannel.csr -subj "/CN=system:flannel"
sudo openssl x509 -req -in flannel.csr -out flannel.crt \
  -CA ca.crt -CAkey ca.key \
  -days 365
)
STEP

cap CP 103 flannel-kubeconfig <<'STEP'
sudo kubectl config set-cluster default \
    --kubeconfig=/etc/kubernetes/flannel.conf \
    --certificate-authority=/etc/kubernetes/pki/ca.crt \
    --embed-certs=true \
    --server=https://control-plane:6443
sudo kubectl config set-credentials default \
    --kubeconfig=/etc/kubernetes/flannel.conf \
    --client-certificate=/etc/kubernetes/pki/flannel.crt \
    --client-key=/etc/kubernetes/pki/flannel.key \
    --embed-certs=true
sudo kubectl config set-context default \
    --kubeconfig=/etc/kubernetes/flannel.conf \
    --cluster=default \
    --user=default
sudo kubectl config use-context default \
    --kubeconfig=/etc/kubernetes/flannel.conf
STEP

cap CP 104 flannel-rbac <<'STEP'
kubectl apply -f - <<EOF
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: system:flannel
rules:
  - apiGroups:
      - ""
    resources:
      - pods
    verbs:
      - get
  - apiGroups:
      - ""
    resources:
      - nodes
    verbs:
      - get
      - list
      - watch
  - apiGroups:
      - ""
    resources:
      - nodes/status
    verbs:
      - patch
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: system:flannel
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: system:flannel
subjects:
  - apiGroup: rbac.authorization.k8s.io
    kind: User
    name: system:flannel
EOF
STEP

cap W1 105 flannel-download-install-w1 <<'STEP'
FLANNEL_VERSION=v0.27.2
FLANNEL_PLUGIN_VERSION=v1.7.1-flannel2
cd ~
curl -fsSLO "https://github.com/flannel-io/flannel/releases/download/${FLANNEL_VERSION?}/flannel-${FLANNEL_VERSION?}-linux-amd64.tar.gz"
curl -fsSLO "https://github.com/flannel-io/cni-plugin/releases/download/${FLANNEL_PLUGIN_VERSION?}/cni-plugin-flannel-linux-amd64-${FLANNEL_PLUGIN_VERSION?}.tgz"
tar xzvof "flannel-${FLANNEL_VERSION?}-linux-amd64.tar.gz"
tar xzvof "cni-plugin-flannel-linux-amd64-${FLANNEL_PLUGIN_VERSION?}.tgz"
sudo install -m 755 flanneld /usr/local/bin
sudo install -m 755 flannel-amd64 /opt/cni/bin/flannel
STEP

cap W1 106 flanneld-service-w1 <<'STEP'
sudo tee /etc/systemd/system/flanneld.service > /dev/null <<'EOF'
[Unit]
Description=Flannel Network Fabric
Documentation=https://github.com/flannel-io/flannel
After=network-online.target
Wants=network-online.target

[Service]
Type=notify

ExecStart=/usr/local/bin/flanneld \
  --ip-masq \
  --kube-subnet-mgr \
  --kube-api-url=https://control-plane:6443 \
  --kubeconfig-file=/etc/kubernetes/flannel.conf \
  --net-config-path=/etc/flannel/net-conf.json

# This is necessary for flannel to work correctly outside of the cluster
# Otherwise it complains about missing pod details
Environment="NODE_NAME=%H"

Restart=on-failure
RestartSec=3

NoNewPrivileges=true
CapabilityBoundingSet=CAP_NET_ADMIN CAP_NET_RAW
AmbientCapabilities=CAP_NET_ADMIN CAP_NET_RAW

[Install]
WantedBy=multi-user.target
EOF
STEP
grab W1 /etc/systemd/system/flanneld.service w1-flanneld.service sudo

cap W1 107 flannel-net-conf-w1 <<'STEP'
sudo mkdir -p /etc/flannel
sudo tee /etc/flannel/net-conf.json > /dev/null <<'EOF'
{
    "Network": "10.244.0.0/16",
    "EnableNFTables": false,
    "Backend": {
        "Type": "vxlan"
    }
}
EOF
STEP
grab W1 /etc/flannel/net-conf.json w1-net-conf.json sudo

cap W1 108 flannel-conflist-w1 <<'STEP'
sudo tee /etc/cni/net.d/10-flannel.conflist > /dev/null <<'EOF'
{
  "name": "cbr0",
  "cniVersion": "1.0.0",
  "plugins": [
    {
      "type": "flannel",
      "delegate": {
        "hairpinMode": true,
        "isDefaultGateway": true
      }
    },
    {
      "type": "portmap",
      "capabilities": {
        "portMappings": true
      }
    }
  ]
}
EOF
STEP
grab W1 /etc/cni/net.d/10-flannel.conflist w1-10-flannel.conflist sudo

caplocal 109 relay-flannel-conf-to-w1 <<'STEP'
scp -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i ~/.ssh/id_ed25519 ubuntu@13.51.207.252:/etc/kubernetes/flannel.conf /tmp/ch4-flannel.conf
scp -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i ~/.ssh/id_ed25519 /tmp/ch4-flannel.conf ubuntu@16.171.144.30:/tmp/flannel.conf
ssh -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i ~/.ssh/id_ed25519 ubuntu@16.171.144.30 'sudo install -m 644 /tmp/flannel.conf /etc/kubernetes/flannel.conf && sudo chmod 644 /etc/kubernetes/flannel.conf && rm -f /tmp/flannel.conf && ls -l /etc/kubernetes/flannel.conf'
rm -f /tmp/ch4-flannel.conf
STEP

cap W1 110 kernel-modules-w1 <<'STEP'
sudo modprobe br_netfilter
sudo modprobe vxlan
echo br_netfilter | sudo tee /etc/modules-load.d/br_netfilter.conf
cat /etc/modules-load.d/br_netfilter.conf
lsmod | grep -E 'br_netfilter|vxlan'
STEP

cap W1 111 flanneld-start-w1 <<'STEP'
sudo systemctl daemon-reload
sudo systemctl enable --now flanneld
STEP

cap W1 112 flanneld-status-w1 <<'STEP'
sudo systemctl status flanneld --no-pager
cat /run/flannel/subnet.env
STEP

cap W1 113 rm-bridge-conf-w1 <<'STEP'
sudo rm /etc/cni/net.d/10-bridge.conf
sudo ls -la /etc/cni/net.d/
STEP

cap CP 114 test-pods-reapply <<STEP
kubectl apply -f - <<EOF
apiVersion: v1
kind: Pod
metadata:
  name: podinfo-worker-1
spec:
  nodeName: $W1_NODE
  containers:
    - name: podinfo
      image: ghcr.io/stefanprodan/podinfo:latest
      ports:
        - containerPort: 9898
---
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
STEP

cap CP 115 wait-pods-wide-flannel <<'STEP'
kubectl wait --for=condition=Ready pod podinfo-worker-1 client-worker-1 --timeout=300s
kubectl get pods -o wide
STEP

cap CP 116 same-node-curl-flannel <<'STEP'
PODINFO_IP=$(kubectl get pod podinfo-worker-1 -o jsonpath='{.status.podIP}')
echo "PODINFO_IP=$PODINFO_IP"
kubectl exec client-worker-1 -- curl -fsS "http://${PODINFO_IP}:9898/version"
STEP

cap W1 117 route-show-w1-flannel <<'STEP'
ip route show
STEP

cap W2 118 flannel-download-install-w2 <<'STEP'
FLANNEL_VERSION=v0.27.2
FLANNEL_PLUGIN_VERSION=v1.7.1-flannel2
cd ~
curl -fsSLO "https://github.com/flannel-io/flannel/releases/download/${FLANNEL_VERSION?}/flannel-${FLANNEL_VERSION?}-linux-amd64.tar.gz"
curl -fsSLO "https://github.com/flannel-io/cni-plugin/releases/download/${FLANNEL_PLUGIN_VERSION?}/cni-plugin-flannel-linux-amd64-${FLANNEL_PLUGIN_VERSION?}.tgz"
tar xzvof "flannel-${FLANNEL_VERSION?}-linux-amd64.tar.gz"
tar xzvof "cni-plugin-flannel-linux-amd64-${FLANNEL_PLUGIN_VERSION?}.tgz"
sudo install -m 755 flanneld /usr/local/bin
sudo install -m 755 flannel-amd64 /opt/cni/bin/flannel
STEP

cap W2 119 flanneld-service-w2 <<'STEP'
sudo tee /etc/systemd/system/flanneld.service > /dev/null <<'EOF'
[Unit]
Description=Flannel Network Fabric
Documentation=https://github.com/flannel-io/flannel
After=network-online.target
Wants=network-online.target

[Service]
Type=notify

ExecStart=/usr/local/bin/flanneld \
  --ip-masq \
  --kube-subnet-mgr \
  --kube-api-url=https://control-plane:6443 \
  --kubeconfig-file=/etc/kubernetes/flannel.conf \
  --net-config-path=/etc/flannel/net-conf.json

# This is necessary for flannel to work correctly outside of the cluster
# Otherwise it complains about missing pod details
Environment="NODE_NAME=%H"

Restart=on-failure
RestartSec=3

NoNewPrivileges=true
CapabilityBoundingSet=CAP_NET_ADMIN CAP_NET_RAW
AmbientCapabilities=CAP_NET_ADMIN CAP_NET_RAW

[Install]
WantedBy=multi-user.target
EOF
STEP
grab W2 /etc/systemd/system/flanneld.service w2-flanneld.service sudo

cap W2 120 flannel-net-conf-w2 <<'STEP'
sudo mkdir -p /etc/flannel
sudo tee /etc/flannel/net-conf.json > /dev/null <<'EOF'
{
    "Network": "10.244.0.0/16",
    "EnableNFTables": false,
    "Backend": {
        "Type": "vxlan"
    }
}
EOF
STEP
grab W2 /etc/flannel/net-conf.json w2-net-conf.json sudo

cap W2 121 flannel-conflist-w2 <<'STEP'
sudo tee /etc/cni/net.d/10-flannel.conflist > /dev/null <<'EOF'
{
  "name": "cbr0",
  "cniVersion": "1.0.0",
  "plugins": [
    {
      "type": "flannel",
      "delegate": {
        "hairpinMode": true,
        "isDefaultGateway": true
      }
    },
    {
      "type": "portmap",
      "capabilities": {
        "portMappings": true
      }
    }
  ]
}
EOF
STEP
grab W2 /etc/cni/net.d/10-flannel.conflist w2-10-flannel.conflist sudo

caplocal 122 relay-flannel-conf-to-w2 <<'STEP'
scp -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i ~/.ssh/id_ed25519 ubuntu@13.51.207.252:/etc/kubernetes/flannel.conf /tmp/ch4-flannel.conf
scp -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i ~/.ssh/id_ed25519 /tmp/ch4-flannel.conf ubuntu@13.60.74.243:/tmp/flannel.conf
ssh -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i ~/.ssh/id_ed25519 ubuntu@13.60.74.243 'sudo install -m 644 /tmp/flannel.conf /etc/kubernetes/flannel.conf && sudo chmod 644 /etc/kubernetes/flannel.conf && rm -f /tmp/flannel.conf && ls -l /etc/kubernetes/flannel.conf'
rm -f /tmp/ch4-flannel.conf
STEP

cap W2 123 kernel-modules-w2 <<'STEP'
sudo modprobe br_netfilter
sudo modprobe vxlan
echo br_netfilter | sudo tee /etc/modules-load.d/br_netfilter.conf
cat /etc/modules-load.d/br_netfilter.conf
lsmod | grep -E 'br_netfilter|vxlan'
STEP

cap W2 124 flanneld-start-w2 <<'STEP'
sudo systemctl daemon-reload
sudo systemctl enable --now flanneld
STEP

cap W2 125 flanneld-status-w2 <<'STEP'
sudo systemctl status flanneld --no-pager
cat /run/flannel/subnet.env
STEP

cap W2 126 rm-bridge-conf-w2 <<'STEP'
sudo rm /etc/cni/net.d/10-bridge.conf
sudo ls -la /etc/cni/net.d/
STEP

cap CP 127 wait-pod-w2-wide <<'STEP'
kubectl wait --for=condition=Ready pod podinfo-worker-2 --timeout=300s
kubectl get pods -o wide
STEP

cap CP 128 cross-node-curl-flannel <<'STEP'
PODINFO_IP=$(kubectl get pod podinfo-worker-2 -o jsonpath='{.status.podIP}')
echo "PODINFO_IP=$PODINFO_IP"
kubectl exec client-worker-1 -- curl -fsS "http://${PODINFO_IP}:9898/version"
STEP

cap W1 129 route-show-w1-vxlan <<'STEP'
ip route show
STEP

cap W2 130 route-show-w2-vxlan <<'STEP'
ip route show
STEP

echo "PHASE C DONE"
