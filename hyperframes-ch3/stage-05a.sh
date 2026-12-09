#!/bin/bash
# Stage 05a — Lesson 05 §5.2-5.3: etcd install, unit file, plain-HTTP checks
source ~/workspace/kubernetes-teaching/hyperframes-ch3/capture-lib.sh

run 01 etcd-download-install 'ETCD_VERSION=v3.6.4
cd ~
curl -fsSLO https://github.com/etcd-io/etcd/releases/download/${ETCD_VERSION}/etcd-${ETCD_VERSION}-linux-amd64.tar.gz
tar xzvof etcd-${ETCD_VERSION}-linux-amd64.tar.gz
sudo install -m 755 etcd-${ETCD_VERSION}-linux-amd64/{etcd,etcdctl,etcdutl} /usr/local/bin'

run 02 etcd-versions 'etcd --version
etcdctl version'

run 03 etcdctl-completion 'etcdctl completion bash | sudo tee /etc/bash_completion.d/etcdctl'

run 04 etcd-adduser 'sudo adduser \
    --system \
    --group \
    --disabled-login \
    --disabled-password \
    --home /var/lib/etcd \
    etcd'

run 05 etcd-service-write 'sudo tee /etc/systemd/system/etcd.service > /dev/null <<'"'"'EOF'"'"'
[Unit]
Description=etcd - Highly-available key value store
Documentation=https://etcd.io
After=network.target
Wants=network-online.target

[Service]
Type=notify

User=etcd
WorkingDirectory=/var/lib/etcd

ExecStart=/usr/local/bin/etcd

Environment=ETCD_DATA_DIR=/var/lib/etcd
EnvironmentFile=-/etc/default/%p

Restart=on-failure
RestartSec=5

LimitNOFILE=65536

[Install]
WantedBy=multi-user.target
EOF'

run 06 etcd-service-cat 'cat /etc/systemd/system/etcd.service'
getfile /etc/systemd/system/etcd.service etcd.service

run 07 etcd-enable-now 'sudo systemctl daemon-reload
sudo systemctl enable --now etcd'

run 08 etcd-status 'sudo systemctl status etcd --no-pager'

run 09 etcd-health-plain-curl 'curl http://127.0.0.1:2379/health'

run 10 etcd-health-plain-etcdctl 'etcdctl endpoint health'

run 11 etcd-put-get-foo 'etcdctl put foo bar
etcdctl get foo
etcdctl get foo --print-value-only'

run 12 etcd-hierarchical-keys 'etcdctl put /foo bar
etcdctl put /foo/bar baz
etcdctl put /foo/bar/baz bat
etcdctl get --prefix /foo --keys-only'

echo "STAGE 05a DONE"
