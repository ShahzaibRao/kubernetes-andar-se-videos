#!/bin/bash
# Stage 05b — Lesson 05 §5.4: etcd TLS (own CA, server cert, client cert, mTLS)
source ~/workspace/kubernetes-teaching/hyperframes-ch3/capture-lib.sh

run 13 etcd-pki-mkdir 'sudo mkdir -p /etc/etcd/pki
cd /etc/etcd/pki
pwd'

run 14 etcd-ca-create 'cd /etc/etcd/pki
sudo openssl genrsa -out ca.key 4096
sudo openssl req -x509 -new -nodes -key ca.key -out ca.crt -subj "/CN=etcd" -sha256 -days 3650'

run 15 etcd-server-cnf-write 'cd /etc/etcd/pki
cat <<EOF | sudo tee server.cnf
[ req ]
default_bits       = 2048
distinguished_name = req_distinguished_name
req_extensions     = req_ext
prompt             = no

[ req_distinguished_name ]
CN = server

[ req_ext ]
subjectAltName = @alt_names

[ alt_names ]
DNS.1 = localhost
DNS.2 = $(hostname)
IP.1  = 127.0.0.1
IP.2  = ::1
IP.3 = $(hostname -I | awk '"'"'{print $1}'"'"')
EOF'

run 16 etcd-server-cnf-cat 'cat /etc/etcd/pki/server.cnf'
getfile /etc/etcd/pki/server.cnf server.cnf

run 17 etcd-server-cert 'cd /etc/etcd/pki
sudo openssl genrsa -out server.key 2048
sudo openssl req -new -key server.key -out server.csr -config server.cnf
sudo openssl x509 -req -in server.csr -out server.crt \
  -CA ca.crt -CAkey ca.key \
  -days 365 -extfile server.cnf -extensions req_ext'

run 18 etcd-ls-server-crt 'cd /etc/etcd/pki
ls -l server.crt'

run 19 etcd-chown-pki 'cd /etc/etcd/pki
sudo chown -R etcd:etcd .
ls -l'

run 20 etcd-client-cert 'cd /etc/etcd/pki
sudo openssl genrsa -out client.key 2048
sudo openssl req -new -key client.key -out client.csr -subj "/CN=client"
sudo openssl x509 -req -in client.csr -out client.crt \
  -CA ca.crt -CAkey ca.key \
  -days 365'

run 21 etcd-chmod-client-key 'cd /etc/etcd/pki
sudo chmod 644 client.key
ls -l client.key client.crt'

run 22 etcd-default-file-write 'cat <<EOF | sudo tee -a /etc/default/etcd

ETCD_LISTEN_CLIENT_URLS=https://0.0.0.0:2379

ETCD_CLIENT_CERT_AUTH=true
ETCD_CERT_FILE=/etc/etcd/pki/server.crt
ETCD_KEY_FILE=/etc/etcd/pki/server.key
ETCD_TRUSTED_CA_FILE=/etc/etcd/pki/ca.crt

ETCD_NAME=$(hostname)
ETCD_ADVERTISE_CLIENT_URLS=https://$(hostname):2379

EOF'

run 23 etcd-default-cat 'cat /etc/default/etcd'
getfile /etc/default/etcd default-etcd

run 24 etcd-restart-tls 'sudo systemctl restart etcd
sleep 2
sudo systemctl is-active etcd'

run 25 etcd-environmentfile-grep 'grep -i environmentfile /etc/systemd/system/etcd.service'

run 26 etcd-bashrc-vars 'cat <<EOF | tee -a $HOME/.bashrc $HOME/.profile

export ETCDCTL_CACERT=/etc/etcd/pki/ca.crt
export ETCDCTL_CERT=/etc/etcd/pki/client.crt
export ETCDCTL_KEY=/etc/etcd/pki/client.key
export ETCDCTL_ENDPOINTS=https://127.0.0.1:2379
EOF
tail -6 $HOME/.bashrc
echo ---
tail -6 $HOME/.profile'

run 27 etcd-health-tls-login 'bash --login -c "etcdctl endpoint health"'

run 28 etcd-mtls-proof-curl-fail 'curl https://127.0.0.1:2379/health; echo "curl exit: $?"'

run 28b etcd-mtls-proof-curl-insecure 'curl -k https://127.0.0.1:2379/health; echo "curl -k exit: $?"'

run 29 etcd-status-after-tls 'sudo systemctl status etcd --no-pager'

echo "STAGE 05b DONE"
