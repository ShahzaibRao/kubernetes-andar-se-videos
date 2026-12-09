#!/bin/bash
# Capture helper for Chapter 3 v2 VM capture.
# run <num> <name> <command...>  -- runs command on control-plane VM via SSH,
# writes "# <command>" header + full stdout/stderr + exit code to
# captured-outputs-v2/<num>-<name>.txt
CAP=~/workspace/kubernetes-teaching/hyperframes-ch3/captured-outputs-v2
SSH_HOST=ubuntu@13.51.207.252
SSH_OPTS=(-o "ProxyCommand nc -X connect -x 198.19.0.1:3128 %h %p" -o StrictHostKeyChecking=no -o BatchMode=yes -o IdentitiesOnly=yes -i "$HOME/.ssh/id_ed25519")

run() {
  local num="$1" name="$2"; shift 2
  local cmd="$*"
  local f="$CAP/${num}-${name}.txt"
  printf '# %s\n' "$cmd" > "$f"
  ssh "${SSH_OPTS[@]}" "$SSH_HOST" "$cmd" >> "$f" 2>&1
  local rc=$?
  printf '# exit code: %s\n' "$rc" >> "$f"
  echo "== ${num}-${name} rc=$rc"
}

# getfile <remote-path> <local-name> -- scp a (world-readable) file into captures
getfile() {
  scp "${SSH_OPTS[@]}" "$SSH_HOST:$1" "$CAP/$2" && echo "== copied $1 -> $2" || echo "== COPY FAILED $1"
}

# Each ssh call is a fresh shell: env vars and cd do NOT persist between run() calls.
# etcdctl after TLS needs the env vars: use bash --login -c '...' for those.
