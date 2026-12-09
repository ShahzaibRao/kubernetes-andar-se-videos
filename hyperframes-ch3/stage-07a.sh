#!/bin/bash
# Stage 07a — Lesson 07 §7.1: default SA, unscheduled Pod, fake Node worker-01
source ~/workspace/kubernetes-teaching/hyperframes-ch3/capture-lib.sh

run 77 kubectl-create-sa-default 'kubectl create serviceaccount default
kubectl get serviceaccount'

run 78 podinfo-unscheduled-apply 'kubectl apply -f - <<EOF
apiVersion: v1
kind: Pod
metadata:
  name: podinfo-unscheduled
spec:
  automountServiceAccountToken: false
  containers:
    - name: podinfo
      image: ghcr.io/stefanprodan/podinfo:latest
EOF'

run 79 podinfo-unscheduled-nodename 'kubectl get pod podinfo-unscheduled -o jsonpath='"'"'{.spec.nodeName}'"'"'
echo "(empty above = unscheduled)"'

run 80 node-worker01-apply 'kubectl apply -f - <<EOF
apiVersion: v1
kind: Node
metadata:
  name: worker-01
status:
  capacity:
    cpu: "4"
    memory: 8Gi
    pods: "110"
  allocatable:
    cpu: "4"
    memory: 8Gi
    pods: "110"
  conditions:
    - type: Ready
      status: "True"
EOF'

run 81 node-worker01-get-yaml 'kubectl get node worker-01 -o yaml'

run 82 node-worker01-taints 'kubectl get node worker-01 -o jsonpath='"'"'{.spec.taints}'"'"'
echo "(taints above, empty = none)"'

echo "STAGE 07a DONE"
