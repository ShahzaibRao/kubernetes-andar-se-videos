#!/bin/bash
# Stage 06c — Lesson 06 §6.4: kubectl install, first kubeconfig (token), cluster-info
source ~/workspace/kubernetes-teaching/hyperframes-ch3/capture-lib.sh

run 48 kubectl-download-install 'KUBE_VERSION=v1.34.0
cd ~
curl -fsSLO https://dl.k8s.io/${KUBE_VERSION}/bin/linux/amd64/kubectl
sudo install -m 755 kubectl /usr/local/bin
kubectl completion bash | sudo tee /etc/bash_completion.d/kubectl
ls -l /usr/local/bin/kubectl'

run 49 kubectl-version 'kubectl version --client
kubectl version --client -o yaml'

run 50 kubeconfig-token 'kubectl config set-cluster default \
    --insecure-skip-tls-verify \
    --server=https://localhost:6443
kubectl config set-credentials default --token=iximiuz
kubectl config set-context default --cluster=default --user=default
kubectl config use-context default
kubectl config view'

run 51 kubectl-cluster-info-insecure 'kubectl cluster-info'

run 52 kubectl-get-namespaces 'kubectl get namespaces'

run 53 kubectl-create-ns-test-kubectl 'kubectl create namespace test-kubectl'

run 54 kubectl-get-ns-test-kubectl 'kubectl get namespace test-kubectl'

echo "STAGE 06c DONE"
