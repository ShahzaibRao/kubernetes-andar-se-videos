#!/bin/bash
# Stage 07b — Lesson 07 §7.1 continued: remove not-ready taint, nodeName Pod, manual Binding
source ~/workspace/kubernetes-teaching/hyperframes-ch3/capture-lib.sh

run 83 node-worker01-untaint 'kubectl taint nodes worker-01 node.kubernetes.io/not-ready-
kubectl get node worker-01 -o jsonpath='"'"'{.spec.taints}'"'"'
echo "(taints above, empty = removed)"'

run 84 podinfo-nodename-apply 'kubectl apply -f - <<EOF
apiVersion: v1
kind: Pod
metadata:
  name: podinfo-node-name
spec:
  nodeName: worker-01
  automountServiceAccountToken: false
  containers:
    - name: podinfo
      image: ghcr.io/stefanprodan/podinfo:latest
EOF'

run 85 podinfo-nodename-get 'kubectl get pod podinfo-node-name -o jsonpath='"'"'{.spec.nodeName}'"'"'
echo'

run 86 binding-curl 'curl -f -k https://127.0.0.1:6443/api/v1/namespaces/default/pods/podinfo-unscheduled/binding \
    --cacert /etc/kubernetes/pki/ca.crt \
    --cert /etc/kubernetes/pki/admin.crt \
    --key /etc/kubernetes/pki/admin.key \
    -X POST \
    -H "Content-Type: application/json" \
    -d '"'"'{
      "apiVersion": "v1",
      "kind": "Binding",
      "metadata": {
        "name": "podinfo-unscheduled"
      },
      "target": {
        "apiVersion": "v1",
        "kind": "Node",
        "name": "worker-01"
      }
    }'"'"''

run 87 podinfo-unscheduled-nodename-after-binding 'kubectl get pod podinfo-unscheduled -o jsonpath='"'"'{.spec.nodeName}'"'"'
echo'

run 88 kubectl-get-pods-wide 'kubectl get pods -o wide'

echo "STAGE 07b DONE"
