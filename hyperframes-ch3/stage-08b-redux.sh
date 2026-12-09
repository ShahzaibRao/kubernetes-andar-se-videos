#!/bin/bash
# Stage 08b-redux — Lesson 08 §8.4: self-healing delete test, bounded with --timeout
# (chapter's bare `kubectl delete pod` hangs: kubectl waits for the Terminating pod
# to disappear, and with no kubelet that never happens — see 112-...-HUNG-ATTEMPT.txt.
# Same commands, only --timeout=20s added so the capture completes.)
source ~/workspace/kubernetes-teaching/hyperframes-ch3/capture-lib.sh

run 112 pod-delete-self-healing 'POD_NAME=$(kubectl get pods -l app=podinfo -o jsonpath='"'"'{.items[0].metadata.name}'"'"')
echo "deleting: $POD_NAME"
kubectl delete pod $POD_NAME --timeout=20s; echo "delete exit: $?"
sleep 5
kubectl get pods -l app=podinfo
kubectl get replicaset podinfo'

echo "STAGE 08b-redux DONE"
