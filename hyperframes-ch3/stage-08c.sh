#!/bin/bash
# Stage 08c — Lesson 08 §8.4 continued: nginx Deployment cascading + node state
source ~/workspace/kubernetes-teaching/hyperframes-ch3/capture-lib.sh

run 113 deployment-nginx-apply 'kubectl apply -f - <<EOF
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx
spec:
  replicas: 2
  selector:
    matchLabels:
      app: nginx
  template:
    metadata:
      labels:
        app: nginx
    spec:
      automountServiceAccountToken: false
      containers:
        - name: nginx
          image: nginx:latest
EOF'

run 114 deployment-nginx-get 'sleep 10
kubectl get deployment nginx'

run 115 replicasets-nginx-get 'kubectl get replicasets -l app=nginx'

run 116 pods-nginx-get 'kubectl get pods -l app=nginx
kubectl get pods -l app=nginx -o wide
kubectl describe pod -l app=nginx 2>&1 | grep -A3 -i "events:" | head -20'

run 117 node-worker01-describe 'kubectl get node worker-01
kubectl describe node worker-01'

echo "STAGE 08c DONE"
