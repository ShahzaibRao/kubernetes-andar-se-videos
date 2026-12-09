#!/bin/bash
# Stage 09 — Final verification: all 4 services, nodes, cluster-info, cert inventory
source ~/workspace/kubernetes-teaching/hyperframes-ch3/capture-lib.sh

run 118 services-is-active 'sudo systemctl is-active etcd kube-apiserver kube-scheduler kube-controller-manager
sudo systemctl status etcd kube-apiserver kube-scheduler kube-controller-manager --no-pager | grep -E "●|Active:|Loaded:"'

run 119 kubectl-get-nodes 'kubectl get nodes
kubectl get nodes -o wide'

run 120 kubectl-cluster-info-final 'kubectl cluster-info
kubectl cluster-info dump 2>&1 | head -5'

run 121 kubectl-get-all 'kubectl get namespaces
kubectl get pods -A
kubectl get deployments -A
kubectl get replicasets -A'

run 122 cert-inventory 'for f in /etc/etcd/pki/ca.crt /etc/etcd/pki/server.crt /etc/etcd/pki/client.crt /etc/kubernetes/pki/ca.crt /etc/kubernetes/pki/apiserver.crt /etc/kubernetes/pki/admin.crt /etc/kubernetes/pki/scheduler.crt /etc/kubernetes/pki/controller-manager.crt; do echo "== $f"; sudo openssl x509 -in $f -noout -subject -issuer -dates 2>/dev/null || openssl x509 -in $f -noout -subject -issuer -dates; done'

run 123 pki-listing 'ls -l /etc/etcd/pki/
echo ---
ls -l /etc/kubernetes/pki/
echo ---
ls -l /usr/local/bin/ | grep -E "etcd|kube|auger"
echo ---
ls -l /etc/systemd/system/ | grep -E "etcd|kube"'

run 124 kubeconfig-final-redacted 'kubectl config view | sed -E '"'"'s/^([[:space:]]*(certificate-authority-data|client-certificate-data|client-key-data|token):).*/\1 <REDACTED>/'"'"''

run 125 etcd-final-health 'bash --login -c "etcdctl endpoint health"
bash --login -c "etcdctl endpoint status --write-out=table"'

echo "STAGE 09 DONE"
