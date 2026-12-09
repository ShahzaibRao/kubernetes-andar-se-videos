# Chapter 5 VM Capture — Log

Captures: `captured-outputs/` — numbered `NN-slug.txt` (`# <exact command>` header +
full stdout/stderr + `# exit code: N`), plus exact YAML file copies
(`07-podinfo-deployment-service.yaml`, `30-podinfo-test-pod.yaml`).
Harness: `capture.sh` (adapted from hyperframes-ch4/capture.sh).
Captured 2026-12-08 ~06:14–06:25 UTC on the live recording VMs.

## Live lab (resolved values)

- Control plane 13.51.207.252 = `ip-172-31-39-12`, private IP **172.31.39.12**
- Worker-1 16.171.144.30 = `ip-172-31-39-226`, private IP 172.31.39.226, PodCIDR 10.244.0.0/24
- Worker-2 13.60.74.243 = `ip-172-31-34-27`, private IP 172.31.34.27, PodCIDR 10.244.1.0/24
- All Ubuntu 22.04.5 LTS, Kubernetes v1.34.0, etcd v3.6.4, CoreDNS 1.12.2.
- Service `podinfo` ClusterIP **10.96.238.75** (unchanged from Ch4).

## Cluster state

- **Start (captures 01–06):** both nodes Ready v1.34.0; podinfo Deployment 3/3 Running;
  Service podinfo ClusterIP 10.96.238.75; all 11 systemd services active across the
  lab (5 on CP: etcd, kube-apiserver, kube-scheduler, kube-controller-manager,
  coredns; 3 on each worker: kubelet, flanneld, kube-proxy).
- **End (captures 61–66):** identical healthy state — both nodes Ready, podinfo 3/3
  Running (new ReplicaSet `podinfo-6b7f4657d-*` after the seg-3 rollout restart),
  ClusterIP curl answers, all 11 services `active`. Test Pod `podinfo-test`
  deleted (39). No component left stopped. No files deleted, no config changed —
  only `systemctl stop/start` + the script's own kubectl operations.

## Per-segment capture mapping (script: `chapter-05-video/VOICEOVER-SCRIPT-CH5-RECORD.md`)

| Segment | Captures | What it proves |
| --- | --- | --- |
| 1 — Cluster zinda hai | 01 `get nodes`, 02 `get pods -A`, 03 `get svc`, 04 8-service status on CP, 05 worker-1 services, 06 worker-2 services | All green at start (see D1 for the CP/worker split) |
| 2 — Deployment + Service | 07 YAML file copy, 08 `kubectl apply` (unchanged — idempotent), 09 pods `-o wide`, 10 svc, 11 EndpointSlice | 3 Pods Running (2 on W2, 1 on W1), ClusterIP 10.96.238.75, EndpointSlice lists 3 endpoints |
| 3 — DNS naam se | 12 resolv.conf BEFORE restart, 13 rollout restart, 14 rollout status, 15 curl `podinfo:80`, 16 resolv.conf after, 17–19 other 3 name forms, 20 `which nslookup`, 21 nslookup FQDN, 22 nslookup short name | All 4 curl name forms work; nslookup FQDN → 10.96.238.75; short name → NXDOMAIN, exit 1 |
| 4 — ClusterIP + self-healing | 23 CLUSTER_IP=10.96.238.75, 24 curl ×3 (2 different Pods answer), 25 iptables KUBE-SERVICES on W1, 25b same command on CP (probe), 26 delete one Pod, 27 pods after, 28 EndpointSlice after, 29 ClusterIP curl after | Load balancing shown; KUBE-SVC rule exists; replacement Pod `srpxp` in 6s, EndpointSlice updated to new IPs, ClusterIP still answers |
| 5 — Request path (7 steps) | Narration only — no new commands. Evidence is captures 15 (DNS), 23–25 (ClusterIP/iptables) | Map segment; nothing to perform |
| 6 — Scheduler band | 30 test-Pod YAML, 31 stop scheduler, 32 status `inactive (dead)`, 33 apply `podinfo-test`, 34 nodeName empty, 35 describe (Pending, Events `<none>`), 36 journalctl, 37 start, 38 nodeName `ip-172-31-34-27` + Pod Running, 39 delete test Pod | Symptom exactly as script predicts; fix assigns the Pod within 5s |
| 7 — Kubelet band (worker-1) | 40 stop kubelet on W1, 41 `get nodes` after 60s (W1 NotReady, W2 Ready), 42 describe via script's `items[0]`, 42b describe of the NotReady node, 43 journalctl on W1, 44 start kubelet, 45 nodes Ready again, 46 healthz with cert → `ok` | NotReady in ~60s; describe shows `Kubelet stopped posting node status`; healthz `ok` with client cert |
| 8 — etcd band | 47 stop etcd (`--job-mode=ignore-dependencies`), 48 `get nodes` → `Error from server (Timeout)`, 49 apiserver journalctl (etcd `connection refused` lines), 50 start etcd, 51 `etcdctl endpoint health` → healthy, 52 nodes Ready | Timeout symptom reproduced exactly; apiserver stayed alive throughout |
| 9 — Apiserver band | 53 stop apiserver, 54 `get nodes` → `connection refused` to 127.0.0.1:6443, 55 status `inactive (dead)`, 56 journalctl, 57 start, 58 `cluster-info` answers, 59 nodes Ready, 60 scheduler + controller-manager both `active` | Refused symptom reproduced; no crash-loop restart-limit issue after restart (see D5) |
| 10 — Closing | Narration only. Final green verification: 61 nodes, 62 pods, 63 ClusterIP curl, 64–66 all services active | Cluster ends healthy |

**Total: 68 files — 64 numbered command captures (01–66, with 07 and 30 as YAML
file copies instead of command output) + 2 probes (25b, 42b) + the 2 YAML copies.**

## Deviations from the script/chapter (all real, captured as-run)

- **D1 — script/chapter assume a single-node cluster; this lab is 3-node.**
  Capture 04 (the script's 8-service status on CP) returns rc=4 with
  `Unit kubelet.service could not be found`, `Unit flanneld.service could not be
  found`, `Unit kube-proxy.service could not be found` — CP runs only etcd,
  apiserver, scheduler, controller-manager, coredns. The missing three were
  captured on the workers instead (05, 06 — all active). Same split applies to:
  the kubelet test was done on **worker-1** (script: "worker machine par — wahi
  machine hai"), and the iptables KUBE-SERVICES check was done on **worker-1**
  (25); on CP the `iptables` binary does not even exist (25b probe:
  `sudo: iptables: command not found`).
- **D2 — DNS trap did NOT reproduce.** Capture 12 (resolv.conf BEFORE the
  rollout restart) already shows `nameserver 172.31.39.12` — the Ch4 Pods were
  created after the kubelet DNS config, so no `127.0.0.53` trap existed. The
  rollout restart (13/14) was still performed exactly as the script speaks it;
  it was a no-op fix, not a needed one.
- **D3 — resolv.conf has a 4th search domain.** Real file (12, 16):
  `search default.svc.cluster.local svc.cluster.local cluster.local eu-north-1.compute.internal`
  — the script lists only the 3 cluster domains. The extra domain comes from the
  node's DHCP. It also shows up in capture 22: nslookup tries
  `podinfo.eu-north-1.compute.internal` first, then the cluster domains, all NXDOMAIN.
- **D4 — script's NODE pick hits the wrong node.** `kubectl get nodes -o
  jsonpath='{.items[0].metadata.name}'` returns `ip-172-31-34-27` (worker-2,
  Ready) — not the NotReady node. Capture 42 describes that Ready node; capture
  42b describes the actual NotReady node `ip-172-31-39-226` with conditions
  `Ready Unknown / NodeStatusUnknown / Kubelet stopped posting node status`.
  The video should use 42b (or pick the node by name) for the NotReady describe.
- **D5 — apiserver stop did NOT hang.** Chapter §3.4 warns stop can stick in
  `deactivating` 14+s with a canceled job; here capture 53 stopped cleanly
  (rc=0, `inactive (dead)` 5s later). Also, after the apiserver restart,
  scheduler + controller-manager were both still `active` (60) — no
  crash-loop/restart-limit issue this time.
- **D6 — podinfo :latest is now 7.0.0, not 6.17.0.** Every `/` answer says
  `{"version": "7.0.0", "revision": "8f30e3ad3bf6e7b49dff35cf5e00bc0fa83233a0"}`
  (15, 17–19, 24, 29, 63). Same as Ch4. Nothing to fix in captures — real image.
- **D7 — source/dest-check: NO effect on any Ch5 check.** The check is still
  enabled on both workers (unchanged since Ch4; not re-tested here — Ch4
  capture 99 is the standing evidence). Ch5 performs **no cross-node Pod-IP
  curls**; every request goes via Service/ClusterIP through kube-proxy +
  Flannel VXLAN, which works with the check enabled. Cross-node proof is
  indirect but real: EndpointSlice (28) lists backends on both nodes
  (10.244.0.9 on W1, 10.244.1.9/.10 on W2) and ClusterIP curls answer from
  different Pods (24). Nothing in Ch5 is blocked by the check.
- **D8 — leftover Ch4 workloads still running, untouched:** `nginx` (2 Pods,
  43h), `client-worker-1`, `podinfo-worker-1`, `podinfo-worker-2` (all 13h).
  They appear in `get pods -A` (02, 62) but are not part of the Ch5 script and
  were not modified.

## NOT performed (by design)

- Old seg10 (8 limits + readOnlyPort), seg11 (Phase 2 preview + homework),
  seg12 (long recap) — deleted by Rao from the script; not performed, not captured.
- Chapter §4 "honest limits" table and §6 final checklists are spoken
  narration, no commands — nothing to capture.
- No cross-node Pod-IP curl was attempted in Ch5 (that was a Ch4 seg8 item);
  see D7 for the source/dest-check assessment.

## Secret sweep

Grep for `PRIVATE KEY`, key/token values across `captured-outputs/`: **clean**.
Only key-*file paths* appear, inside systemd unit command lines in status
output (e.g. `--service-account-signing-key-file=/etc/kubernetes/pki/sa.key`)
— paths, not key material. No passwords, no tokens, no private keys captured.
