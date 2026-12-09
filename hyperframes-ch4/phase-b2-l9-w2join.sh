#!/bin/bash
# PHASE B2 — Lesson 9 part 2: worker-1 Ready check, first workload, worker-2 join (73-90).
# 73 loopback is CONDITIONAL: only if node is NotReady with NetworkPluginNotReady.
# If the node is already Ready (nerdctl-bridge.conflist present), a SKIPPED marker
# file is written instead — numbering stays stable either way.
set +e
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck disable=SC1091
source "$HERE/capture.sh"

W1_NODE=ip-172-31-39-226
W2_NODE=ip-172-31-34-27

sshvm() { # <VM> <remote command...>
  local vm="$1"; shift
  local ip; ip="$(_vm_ip "$vm")"
  timeout 120 "${SSH_BASE[@]}" "ubuntu@$ip" "$@"
}

# Preserve Phase A insecure 70-authnz copy before Phase B overwrites the live file.
mv "$OUTDIR/w2-70-authnz.conf" "$OUTDIR/w2-70-authnz-ch2-insecure.conf" 2>/dev/null

# --- 73: loopback decision, grounded in capture 72 (describe) + live Ready status ---
READY="$(sshvm CP "kubectl get node $W1_NODE -o jsonpath='{.status.conditions[?(@.type==\"Ready\")].status}'" 2>/dev/null)"
echo "W1 Ready status: $READY"
if [ "$READY" = "True" ]; then
  {
    echo "# SKIPPED — loopback step not performed"
    echo "# Reason: node $W1_NODE already Ready. kubectl describe node (capture 72) shows"
    echo "# NetworkReady=true via pre-existing /etc/cni/net.d/nerdctl-bridge.conflist"
    echo "# (Chapter 4 §9.6 note: skip loopback when the node comes up Ready directly.)"
    grep -E 'NetworkReady|Ready' "$OUTDIR/72-describe-node-w1.txt" | head -5
  } > "$OUTDIR/73-loopback-SKIPPED.txt"
  echo "CAP 73-loopback-SKIPPED (node already Ready)"
else
  cap W1 73 loopback-conf <<'STEP'
sudo tee /etc/cni/net.d/99-loopback.conf > /dev/null <<'EOF'
{
  "cniVersion": "0.3.1",
  "name": "lo",
  "type": "loopback"
}
EOF
STEP
  grab W1 /etc/cni/net.d/99-loopback.conf w1-99-loopback.conf sudo
fi

cap CP 74 wait-ready-w1 <<'STEP'
kubectl wait --for=condition=Ready node ip-172-31-39-226 --timeout=180s
kubectl get nodes
STEP

cap CP 75 delete-replicaset-podinfo <<'STEP'
kubectl delete replicaset podinfo
STEP

cap W1 76 rm-static-podinfo-w1 <<'STEP'
sudo rm /etc/kubernetes/manifests/podinfo.yaml
ls /etc/kubernetes/manifests/
STEP

cap W2 77 rm-static-podinfo-w2 <<'STEP'
sudo rm /etc/kubernetes/manifests/podinfo.yaml
ls /etc/kubernetes/manifests/
STEP

cap CP 78 replicaset-podinfo-hostnetwork <<'STEP'
kubectl apply -f - <<EOF
apiVersion: apps/v1
kind: ReplicaSet
metadata:
  name: podinfo
spec:
  replicas: 1
  selector:
    matchLabels:
      app: podinfo
  template:
    metadata:
      labels:
        app: podinfo
    spec:
      hostNetwork: true
      containers:
        - name: podinfo
          image: ghcr.io/stefanprodan/podinfo:latest
          ports:
            - containerPort: 9898
EOF
STEP

cap CP 79 get-replicaset <<'STEP'
kubectl get replicaset podinfo
STEP

cap CP 80 get-pods-watch <<'STEP'
timeout 20 kubectl get pods -l app=podinfo -w
STEP

cap CP 81 get-pods-wide <<'STEP'
kubectl get pods -l app=podinfo -o wide
STEP

cap W2 82 kubectl-install <<'STEP'
KUBE_VERSION=v1.34.0
cd ~
curl -fsSLO "https://dl.k8s.io/${KUBE_VERSION}/bin/linux/amd64/kubectl"
sudo install -m 755 kubectl /usr/local/bin
STEP

cap W2 83 hosts-and-pki-dir <<'STEP'
grep -q 'control-plane' /etc/hosts || echo "172.31.39.12 control-plane" | sudo tee -a /etc/hosts
sudo mkdir -p /etc/kubernetes/pki
cat /etc/hosts
STEP

caplocal 84 relay-ca-crt-to-w2 <<'STEP'
scp -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i ~/.ssh/id_ed25519 ubuntu@13.51.207.252:/etc/kubernetes/pki/ca.crt /tmp/ch4-ca.crt
scp -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i ~/.ssh/id_ed25519 /tmp/ch4-ca.crt ubuntu@13.60.74.243:/tmp/ca.crt
ssh -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i ~/.ssh/id_ed25519 ubuntu@13.60.74.243 'sudo install -m 644 /tmp/ca.crt /etc/kubernetes/pki/ca.crt && rm -f /tmp/ca.crt'
rm -f /tmp/ch4-ca.crt
STEP

cap W2 85 verify-ca-crt <<'STEP'
ls -l /etc/kubernetes/pki/ca.crt
sudo openssl x509 -in /etc/kubernetes/pki/ca.crt -noout -subject -dates
STEP

cap W2 86 authnz-conf-x509 <<'STEP'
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
grab W2 /var/lib/kubelet/config.d/70-authnz.conf w2-70-authnz.conf sudo

cap W2 87 bootstrap-kubeconfig <<'STEP'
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

cap W2 88 kubelet-service-bootstrap-flags <<'STEP'
sudo sed -i 's|^ExecStart=/usr/local/bin/kubelet --config-dir=/var/lib/kubelet/config.d/|ExecStart=/usr/local/bin/kubelet --config-dir=/var/lib/kubelet/config.d/ --bootstrap-kubeconfig=/etc/kubernetes/bootstrap-kubelet.conf --kubeconfig=/etc/kubernetes/kubelet.conf|' /etc/systemd/system/kubelet.service
grep '^ExecStart' /etc/systemd/system/kubelet.service
sudo systemctl daemon-reload
sudo systemctl restart kubelet
STEP

cap CP 89 wait-node-w2-csr <<'STEP'
kubectl wait --for=create node ip-172-31-34-27 --timeout=180s
kubectl get nodes
kubectl get csr
STEP

cap CP 90 get-nodes-podcidr <<'STEP'
kubectl get nodes
kubectl get nodes -o wide
kubectl get node ip-172-31-39-226 -o jsonpath='{.spec.podCIDR}{"\n"}'
kubectl get node ip-172-31-34-27 -o jsonpath='{.spec.podCIDR}{"\n"}'
STEP

echo "PHASE B2 DONE"
