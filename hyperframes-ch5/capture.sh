#!/bin/bash
# Capture harness for Chapter 5 VM capture (hyperframes-ch5).
# Adapted from hyperframes-ch4/capture.sh. Source this file, then use cap / grab.
# Capture format: # <exact command> header + full stdout/stderr + # exit code: N
# File copies of configs/YAMLs are exact copies, no header.
OUTDIR="$HOME/workspace/kubernetes-teaching/hyperframes-ch5/captured-outputs"
mkdir -p "$OUTDIR"
CP_IP=13.51.207.252
W1_IP=16.171.144.30
W2_IP=13.60.74.243
SSH_BASE=(ssh -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i "$HOME/.ssh/id_ed25519")
_vm_ip() {
  case "$1" in
    CP) echo "$CP_IP" ;;
    W1) echo "$W1_IP" ;;
    W2) echo "$W2_IP" ;;
    *) echo "UNKNOWN-VM:$1" >&2; return 1 ;;
  esac
}
# cap <VM: CP|W1|W2> <num> <slug> — command script on stdin (heredoc)
cap() {
  local vm="$1" num="$2" slug="$3"
  local ip; ip="$(_vm_ip "$vm")" || return 1
  local script="/tmp/ch5-cap-script-$$.sh" out="/tmp/ch5-cap-out-$$.txt"
  cat > "$script"
  local rc=255 attempt=0
  while [ $attempt -lt 5 ]; do
    attempt=$((attempt+1))
    timeout 900 "${SSH_BASE[@]}" "ubuntu@$ip" 'bash -s' < "$script" > "$out" 2>&1
    rc=$?
    [ $rc -ne 255 ] && break
    echo "  [cap $num] ssh reset (attempt $attempt), retrying in $((attempt*5))s..." >&2
    sleep $((attempt*5))
  done
  { sed 's/^/# /; s/^# $/#/' "$script"; cat "$out"; echo "# exit code: $rc"; } > "$OUTDIR/$num-$slug.txt"
  echo "CAP $num-$slug vm=$vm rc=$rc"
  rm -f "$script" "$out"
}
# grab <VM> <num> <slug> <remote-path> — exact file copy from VM (no header)
grab() {
  local vm="$1" num="$2" slug="$3" path="$4"
  local ip; ip="$(_vm_ip "$vm")" || return 1
  timeout 300 "${SSH_BASE[@]}" "ubuntu@$ip" "sudo cat '$path'" > "$OUTDIR/$num-$slug" 2>/tmp/ch5-grab-err.txt
  local rc=$?
  echo "GRAB $num-$slug vm=$vm rc=$rc path=$path"
}
