#!/bin/bash
# Prepares Google's privacy tool, and a secret key that nobody ever sees. Safe to run again.
source ~/pellworth-data/env.sh || exit 1
cd ~/pellworth-data || exit 1
LOG=~/pellworth-data/setup5.log; : > "$LOG"
stop() { echo; echo "STOPPED: $1"; echo "Fix that, then run this script again. Details are in $LOG"; exit 1; }
try() { # try TIMES COMMAND...: new permissions and products need a moment, so ask again before giving up
  local n=$1 i; shift
  for ((i = 1; i <= n; i++)); do "$@" >> "$LOG" 2>&1 && return 0; [ "$i" -lt "$n" ] && sleep 10; done
  return 1
}
P="--project=$PROJECT_ID"; RING="--location=$REGION --keyring=pellworth"

echo "1 of 3  Switch on the products"
try 3 gcloud services enable dlp.googleapis.com cloudkms.googleapis.com bigquery.googleapis.com $P || stop "The products were not switched on"

echo "2 of 3  A key that never leaves Google's key service"
make_ring() { gcloud kms keyrings describe pellworth --location=$REGION $P || gcloud kms keyrings create pellworth --location=$REGION $P; }
make_key() { gcloud kms keys describe customers $RING $P || gcloud kms keys create customers $RING --purpose=encryption $P; }
try 6 make_ring || stop "The key ring was not created"
try 6 make_key || stop "The key was not created"

echo "3 of 3  A second key, locked by the first one"
# 32 random bytes go straight into the key service. Only the locked version comes back, and only that is saved.
lock() { (set -o pipefail; umask 077; head -c 32 /dev/urandom | gcloud kms encrypt --key=customers $RING $P \
  --plaintext-file=- --ciphertext-file=- | base64 | tr -d '\n' > .locked-key.new && [ -s .locked-key.new ] && mv .locked-key.new .locked-key); }
[ -s .locked-key ] || try 6 lock || stop "The second key was not made"
echo; echo "READY. Without permission to use the first key, the second one is useless"
