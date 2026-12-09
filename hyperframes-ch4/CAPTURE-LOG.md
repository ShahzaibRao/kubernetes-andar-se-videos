# Chapter 4 VM Capture — Log

Captures: `captured-outputs/` — numbered `NN-slug.txt` (`# <exact command>` header +
full stdout/stderr + `# exit code: N`), plus exact file copies (unit files, configs)
in the same dir. Harness + phase drivers: `capture.sh`, `phase-*.sh` (this dir).

## Live lab (resolved values)

- Control plane 13.51.207.252 = `ip-172-31-39-12`, private IP **172.31.39.12**, iface **ens5**
- Worker-1 16.171.144.30 = `ip-172-31-39-226`, private IP 172.31.39.226
- Worker-2 13.60.74.243 = `ip-172-31-34-27`, private IP 172.31.34.27
- All Ubuntu 22.04.5 LTS, 2 CPU / ~1 GB RAM.

## [VERIFY ON VM] flags — resolutions

1. **Control-plane private IP**: 172.31.39.12 (capture 55, `hostname -I`). Chapter example
   172.31.44.204 does NOT apply to this lab. Used everywhere (hosts entries, 99-dns.conf).
2. **Node hostname**: worker-1 = `ip-172-31-39-226`, worker-2 = `ip-172-31-34-27`
   (capture 71: node Ready, v1.34.0; CSR `Approved,Issued`, requestor `system:bootstrap:abcdef`).
3. **Loopback step**: SKIPPED — worker-1 came up Ready in 3s (capture 71/72), because
   `/etc/cni/net.d/nerdctl-bridge.conflist` already existed. No `NetworkPluginNotReady`
   anywhere. Marker file `73-loopback-SKIPPED.txt` records the reason.
4. **Worker-2 Chapter 2 setup**: DONE first (Phase A, captures 01–54) — containerd 2.2.1,
   runc 1.4.0, nerdctl 2.2.1, CNI 1.9.0, kubelet 1.34.0, static Pod podinfo, kubeletctl,
   crictl. Static Pod + healthz verified live (42/43).
5. **Source/dest-check + manual-routes curl**: RESOLVED BEHAVIORALLY — source/dest-check
   is **ENABLED** (still on, Rao's side, AWS console/CLI). Proof: routes were correctly
   installed (97/98 route tables: `10.244.1.0/24 via 172.31.34.27 dev ens5` and reverse),
   yet capture 99 still timed out: `curl: (28) Failed to connect to 10.244.1.2:9898
   after 132973 ms` — 133 s of SYN retransmits, packet dropped at the ENI. No AWS CLI
   and no AWS credentials exist on this machine, so the attribute could NOT be read via
   API; the behavioral test is the evidence. Consequence: the §10.2 "2 routes fix it"
   proof does NOT reproduce on this lab as-is — seg8 cannot be shown truthfully until
   Rao disables the check on the two worker instances. Flannel (§10.5+) does NOT need
   it disabled (VXLAN encapsulation), so the rest of the chapter proceeds normally.
   Ruled out locally: `net.ipv4.ip_forward = 1` on both workers, FORWARD policy ACCEPT
   (probed 2026-12-07 ~16:38 UTC) — the blackhole is the ENI check, not the host.
6. **ClusterIP**: **10.96.238.75** (runtime-assigned, captures 133/134/150/176).
   Chapter examples `10.96.0.10` / `10.96.23.42` are only examples; no fixed value spoken.
7. **Corefile bind interface**: `ens5` (capture 55/160, `ip -brief addr`). `bind eth0` in the
   chapter does NOT apply; Corefile uses `bind ens5` (capture 161).

## Deviations from the chapter (all real, captured as-run)

- **podinfo :latest is now 7.0.0, not 6.17.0**: every `/version` answer in the captures
  says `{"version": "7.0.0", "commit": "8f30e3ad..."}` (94, 116, 128). The chapter's
  version table pins podinfo 6.17.0 but all commands use `:latest`, and `:latest`
  has moved on. Nothing to fix in the captures — they show the real current image.
- **D1 — scp relay**: workers have no private key (`~/.ssh` holds only `authorized_keys`),
  so chapter's worker→control-plane `scp` cannot run as written. CA/kubeconfig copies
  are relayed through this capture machine (CP → local → worker → `sudo install`);
  relay commands captured verbatim (66, 84, 109, 122, 140, 141).
- **D2 — sudoedit → `sudo tee` heredoc** for 99-cri.conf and /etc/crictl.yaml
  (sudoedit fails on Ubuntu 22.04 — known bug, Ch3 precedent). Same file contents.
- **D3 — apt trap did not reproduce**: capture 01 `sudo apt install -y iptables jq`
  BEFORE `apt update` SUCCEEDED (rc=0) — this image's apt cache was already populated
  (cloud-init). Chapter's expected `E: Package ... has no installation candidate` FAIL
  did not occur on worker-2.
- **D4 — journalctl bounded** with `-n 50 --no-pager` (chapter shows unbounded).
- **D5 — `kubectl exec client` → `kubectl exec client-worker-1`**: chapter's `client`
  is the §10.1 shell pod `client-worker-1`; that real name is used (153, 171–175).
- **D6 — waits added**: `--timeout=180s/300s` on `kubectl wait`, `timeout 20` on the
  `-w` watch, `sleep 10` after apiserver restart, explicit `wait Ready` before the
  §11.2 ClusterIP curl (134). Chapter commands otherwise verbatim.
- **D7 — DNS refresh**: after kubelet restart with 99-dns.conf, old pods keep old
  resolv.conf (chapter §12.5 note), so client-worker-1 + Deployment pods are deleted
  and recreated before the DNS checks (169–170).
- **D8 — flannel.conf relay FAILED first (root cause found + fixed)**: `/etc/kubernetes/flannel.conf`
  on the control plane is root-owned mode 600, so plain `scp ubuntu@CP:...` got
  `Permission denied` and flanneld failed on both workers
  (`Failed to create SubnetManager: stat /etc/kubernetes/flannel.conf: no such file
  or directory`, captures 111/112/124/125 FAILED). The first relay reported rc=0
  because the trailing `rm -f` masked the error. Fix: read the file on CP with
  `sudo cat`, then relay; all relay scripts now start with `set -e`. Failed/stale
  captures renamed with `-FAILED-or-STALE` suffix (Ch3 precedent) and steps 109,
  111, 112, 114–117, 122, 124, 125, 127–130 re-run clean (phase-c-fix.sh). Same
  600-perm trap applies to kube-proxy.conf — Phase D relays (140/141) were fixed
  to the sudo-cat method BEFORE running. ca.crt relays worked because ca.crt is 644.
- **D9 — resolv.conf search domain appended**: capture 171 shows
  `search default.svc.cluster.local svc.cluster.local cluster.local eu-north-1.compute.internal`
  — kubelet appends the host's AWS search domain. Real behavior, not a chapter deviation.
- **Phase D results**: CoreDNS active, `.:53 on 172.31.39.12`, health OK (164);
  `bind ens5` Corefile (161); resolv.conf nameserver 172.31.39.12 (171); all four name
  forms resolve (172–175, rc=0). Final state (176–179): 2 nodes Ready v1.34.0,
  podinfo Deployment 3/3, Service 10.96.238.75, kubelet/flanneld/kube-proxy active on
  both workers, etcd/apiserver/scheduler/controller-manager/coredns active on CP.

## Phase status

- [x] Phase A (01–54): worker-2 Chapter 2 setup — DONE.
- [x] Phase B1 (55–72): Lesson 9 control-plane prep + worker-1 join — DONE.
  Worker-1 Ready, CSR Approved,Issued, PodCIDR 10.244.0.0/24.
- [x] Phase B2 (73–90): first workload + worker-2 join — DONE.
  Worker-2 Ready, CSR Approved,Issued, PodCIDR 10.244.1.0/24; loopback step SKIPPED (73).
- [x] Phase C (91–130): Lesson 10 Flannel — DONE (after relay fix + re-run).
  Cross-node Flannel curl WORKS (128) despite source/dest-check still enabled —
  VXLAN encapsulation confirmed live. Route tables show `10.244.1.0/24 via
  10.244.1.0 dev flannel.1 onlink` (117/129/130).
- [x] Phase D (131–179): Lessons 11–12 + final state — DONE.
  kube-proxy iptables (148/150–152), CoreDNS 1.12.2 (154–164), 99-dns.conf both
  workers (165–168), DNS proof 171–175, final state 176–179. Cluster left Ch4-complete.

## Expected FAILs (chapter FAILs, captured real)

- 12 ctr run without runc (rc=1) — exact chapter error text.
- 18 nerdctl run without bridge plugin (rc=1) — nerdctl 2.2.1 wording.
- 19 `ip -brief addr | grep nerdctl0` no match (rc=1).
- 54 crictl without sudo, permission denied (rc=1).
- 80 watch timeout (rc=124, expected — `timeout 20` on the `-w` watch).
- 96 cross-node curl timeout (rc=28 expected) — §10.1 FAIL.
- 99 manual-routes curl still timeout (rc=28 expected) — §10.2, source/dest-check proof.
- 134 ClusterIP curl timeout (rc=28 expected) — §11.2 FAIL.
- 153 name curl fail (DNS not yet) — §12.1 FAIL.

## Leftovers NOT touched (chapter does not mention them)

- Ch3 nginx Deployment (2 replicas, was Pending on fake node) — left running; its pods
  schedule onto the real workers after join. No label overlap with podinfo work.
