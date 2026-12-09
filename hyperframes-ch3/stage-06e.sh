#!/bin/bash
# Stage 06e — Lesson 06 §6.6: /registry in etcd, auger install + decode
source ~/workspace/kubernetes-teaching/hyperframes-ch3/capture-lib.sh

run 69 etcd-registry-keys 'bash --login -c "etcdctl get --prefix /registry --keys-only"'

run 70 etcd-registry-namespaces-keys 'bash --login -c "etcdctl get --prefix /registry/namespaces --keys-only"'

run 71 etcd-registry-default-value 'bash --login -c "etcdctl get /registry/namespaces/default --print-value-only"'

run 72 etcdctl-env-check 'bash --login -c "env | grep ETCDCTL"'

run 73 auger-download-install 'cd ~
curl -fsSLO https://github.com/etcd-io/auger/releases/download/v1.0.3/auger_1.0.3_linux_amd64.tar.gz
tar xzvof auger_1.0.3_linux_amd64.tar.gz
sudo install -m 755 auger /usr/local/bin
ls -l /usr/local/bin/auger'

run 74 auger-version 'auger version'

run 75 auger-decode 'bash --login -c "etcdctl get /registry/namespaces/default | auger decode"'

run 76 auger-decode-json 'bash --login -c "etcdctl get /registry/namespaces/default | auger decode -o json | jq"'

echo "STAGE 06e DONE"
