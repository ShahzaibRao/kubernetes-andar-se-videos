#!/bin/bash
# Capture harness for Chapter 4 VM capture (hyperframes-ch4).
# Source this file, then use cap / caplocal / grab.
# Capture format (matches hyperframes-ch3/captured-outputs-v2):
#   # <exact command, every line #-prefixed>
#   <full stdout+stderr>
#   # exit code: N
# File copies of configs/unit files are exact copies, no header.

OUTDIR="$HOME/workspace/kubernetes-teaching/hyperframes-ch4/captured-outputs"
mkdir -p "$OUTDIR"

CP_IP=13.51.207.252
W1_IP=16.171.144.30
W2_IP=13.60.74.243

SSH_BASE=(ssh -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i "$HOME/.ssh/id_ed25519")
SCP_BASE=(scp -o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=20 -i "$HOME/.ssh/id_ed25519")

_vm_ip() {
  case "$1" in
    CP) echo "$CP_IP" ;;
    W1) echo "$W1_IP" ;;
    W2) echo "$W2_IP" ;;
    *) echo "UNKNOWN-VM:$1" >&2; return 1 ;;
  esac
}

# cap <VM: CP|W1|W2> <num> <slug>  — command script on stdin (heredoc)
cap() {
  local vm="$1" num="$2" slug="$3"
  local ip; ip="$(_vm_ip "$vm")" || return 1
  local script="/tmp/ch4-cap-script-$$.sh" out="/tmp/ch4-cap-out-$$.txt"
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

# caplocal <num> <slug> — command script on stdin, run on THIS machine
caplocal() {
  local num="$1" slug="$2"
  local script="/tmp/ch4-cap-script-$$.sh" out="/tmp/ch4-cap-out-$$.txt"
  cat > "$script"
  timeout 600 bash "$script" > "$out" 2>&1
  local rc=$?
  { sed 's/^/# /; s/^# $/#/' "$script"; cat "$out"; echo "# exit code: $rc"; } > "$OUTDIR/$num-$slug.txt"
  echo "CAP $num-$slug vm=LOCAL rc=$rc"
  rm -f "$script" "$out"
}

# grab <VM> <remote-path> <local-name> [sudo] — exact file copy, no header
grab() {
  local vm="$1" remote="$2" localname="$3" use_sudo="${4:-}"
  local ip; ip="$(_vm_ip "$vm")" || return 1
  if [ -n "$use_sudo" ]; then
    timeout 120 "${SSH_BASE[@]}" "ubuntu@$ip" "sudo cat '$remote'" > "$OUTDIR/$localname" 2>/tmp/ch4-grab-err.txt
  else
    timeout 120 "${SSH_BASE[@]}" "ubuntu@$ip" "cat '$remote'" > "$OUTDIR/$localname" 2>/tmp/ch4-grab-err.txt
  fi
  local rc=$?
  if [ $rc -ne 0 ]; then echo "GRAB FAIL $localname rc=$rc: $(cat /tmp/ch4-grab-err.txt | head -3)"; rm -f "$OUTDIR/$localname"; else echo "GRAB $localname ($vm:$remote)"; fi
}
