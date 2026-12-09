#!/bin/bash
# Stage 08b — Lesson 08 §8.4: controllers in action — self-healing + Deployment cascading
source ~/workspace/kubernetes-teaching/hyperframes-ch3/capture-lib.sh

run 111 pods-app-podinfo-after-cm 'sleep 15
kubectl get pods -l app=podinfo
kubectl get replicaset podinfo'

run 112 pod-delete-self-healing 'POD_NAME=$(kubectl get pods -l app=podinfo -o jsonpath='"'"'{.items[0].metadata.name}'"'"')
echo "deleting: $POD_NAME"
kubectl delete pod $POD_NAME
sleep 10
kubectl get pods -l app=podinfo
kubectl get replicaset podinfo'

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
kubectl get pods -l app=nginx -o wide'

run 117 node-worker01-describe 'kubectl get node worker-01
kubectl describe node worker-01 | head -60'

echo "STAGE 08b DONE"
