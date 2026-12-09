#!/bin/bash
# PHASE C-FIX — repair the flannel.conf relay failure and re-run the Flannel checks.
# Root cause: /etc/kubernetes/flannel.conf on the control plane is root-owned 600,
# so plain `scp ubuntu@CP:...` got "Permission denied". The first relay (109/122)
# failed silently because the trailing `rm -f` masked the error (rc=0).
# Fix: read the file on CP with `sudo cat`, then relay. All relay scripts now
# start with `set -e` so a failure aborts loudly.
# The failed/stale captures are renamed with -FAILED / -STALE suffixes (Ch3 precedent:
# 112-pod-delete-self-healing-HUNG-ATTEMPT.txt kept alongside the good one) and the
# step numbers are re-run clean. 113/118/119/120/121/123/126 were correct and are kept.
set +e
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck disable=SC1091
source "$HERE/capture.sh"

W1_NODE=ip-172-31-39-226
W2_NODE=ip-172-31-34-27

cd "$OUTDIR"
for f in 109-relay-flannel-conf-to-w1.txt 111-flanneld-start-w1.txt 112-flanneld-status-w1.txt 114-test-pods-reapply.txt 115-wait-pods-wide-flannel.txt 116-same-node-curl-flannel.txt 117-route-show-w1-flannel.txt; do
  [ -f "$f" ] && mv "$f" "${f%.txt}-FAILED-or-STALE.txt"
done
for f in 122-relay-flannel-conf-to-w2.txt 124-flanneld-start-w2.txt 125-flanneld-status-w2.txt 127-wait-pod-w2-wide.txt; do
  [ -f "$f" ] && mv "$f" "${f%.txt}-FAILED-or-STALE.txt"
done
cd "$HERE"
echo "renamed failed/stale captures"

caplocal 109 relay-flannel-conf-to-w1 <<'STEP'
set -e
ssh -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i ~/.ssh/id_ed25519 ubuntu@13.51.207.252 'sudo cat /etc/kubernetes/flannel.conf' > /tmp/ch4-flannel.conf
scp -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i ~/.ssh/id_ed25519 /tmp/ch4-flannel.conf ubuntu@16.171.144.30:/tmp/flannel.conf
ssh -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i ~/.ssh/id_ed25519 ubuntu@16.171.144.30 'sudo install -m 644 /tmp/flannel.conf /etc/kubernetes/flannel.conf && sudo chmod 644 /etc/kubernetes/flannel.conf && rm -f /tmp/flannel.conf && ls -l /etc/kubernetes/flannel.conf'
rm -f /tmp/ch4-flannel.conf
STEP

caplocal 122 relay-flannel-conf-to-w2 <<'STEP'
set -e
ssh -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i ~/.ssh/id_ed25519 ubuntu@13.51.207.252 'sudo cat /etc/kubernetes/flannel.conf' > /tmp/ch4-flannel.conf
scp -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i ~/.ssh/id_ed25519 /tmp/ch4-flannel.conf ubuntu@13.60.74.243:/tmp/flannel.conf
ssh -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i ~/.ssh/id_ed25519 ubuntu@13.60.74.243 'sudo install -m 644 /tmp/flannel.conf /etc/kubernetes/flannel.conf && sudo chmod 644 /etc/kubernetes/flannel.conf && rm -f /tmp/flannel.conf && ls -l /etc/kubernetes/flannel.conf'
rm -f /tmp/ch4-flannel.conf
STEP

cap W1 111 flanneld-start-w1 <<'STEP'
sudo systemctl daemon-reload
sudo systemctl restart flanneld
sleep 5
sudo systemctl status flanneld --no-pager
STEP

cap W2 124 flanneld-start-w2 <<'STEP'
sudo systemctl daemon-reload
sudo systemctl restart flanneld
sleep 5
sudo systemctl status flanneld --no-pager
STEP

cap W1 112 flanneld-status-w1 <<'STEP'
sudo systemctl status flanneld --no-pager
cat /run/flannel/subnet.env
STEP

cap W2 125 flanneld-status-w2 <<'STEP'
sudo systemctl status flanneld --no-pager
cat /run/flannel/subnet.env
STEP

cap CP 114 test-pods-reapply <<STEP
kubectl delete pod podinfo-worker-1 client-worker-1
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

cap CP 127 wait-pod-w2-wide <<STEP
kubectl delete pod podinfo-worker-2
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

echo "PHASE C-FIX DONE"
