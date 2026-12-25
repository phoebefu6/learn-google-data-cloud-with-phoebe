#!/bin/bash
# Creates two databases as free trials: Spanner and AlloyDB. It never creates a paid one.
# Safe to run again: it skips whatever is already there, and waits for whatever is still being built.
source ~/pellworth-data/env.sh || exit 1
cd ~/pellworth-data || exit 1
LOG=~/pellworth-data/setup4.log; : > "$LOG"
stop() { echo; echo "STOPPED: $1"; echo "Fix that, then run this script again. Details are in $LOG"; exit 1; }
try() { # try TIMES COMMAND...: new permissions and products need a moment, so ask again before giving up
  local n=$1 i; shift
  for ((i = 1; i <= n; i++)); do "$@" >> "$LOG" 2>&1 && return 0; [ "$i" -lt "$n" ] && sleep 10; done
  return 1
}
P="--project=$PROJECT_ID"; HERE="--region=$REGION $P"

echo "1 of 6  Switch on the products"
try 3 gcloud services enable spanner.googleapis.com alloydb.googleapis.com servicenetworking.googleapis.com $P \
  || stop "The products were not switched on"

echo "2 of 6  Google's Python libraries"
have_libs() { .venv/bin/python -c "import google.cloud.spanner, google.cloud.alloydbconnector, pg8000"; }
get_libs() {
  have_libs || { python3 -m venv .venv && .venv/bin/pip install -q "google-cloud-spanner==3.72.3" \
    "google-cloud-alloydb-connector[pg8000]==1.16.0" "pg8000==1.31.8" && have_libs; }
}
try 2 get_libs || stop "The Python libraries were not installed"

echo "3 of 6  Spanner, as a free trial"
make_spanner() {
  gcloud spanner instances describe pellworth-shop $P || gcloud spanner instances create pellworth-shop $P \
    --instance-type=free-instance --config="regional-$REGION" --description="Pellworth shop"
}
try 3 make_spanner || stop "The Spanner trial was not created"

echo "4 of 6  A private path between your network and AlloyDB"
make_range() {
  gcloud compute addresses describe alloydb-range --global $P || gcloud compute addresses create alloydb-range --global $P \
    --purpose=VPC_PEERING --prefix-length=16 --network=default
}
make_path() {
  gcloud services vpc-peerings list --network=default $P --format='value(peering)' | grep -q . \
    || gcloud services vpc-peerings connect --service=servicenetworking.googleapis.com --ranges=alloydb-range --network=default $P
}
try 3 make_range || stop "The address range was not created"
try 6 make_path || stop "The private path was not created"

echo "5 of 6  AlloyDB, as a free trial (a few minutes)"
if [ ! -s .alloydb-password ]; then # made here, kept in a file that only you can read, and never shown
  (umask 077; python3 -c "import secrets; print('Aa1-' + secrets.token_urlsafe(24))" > .alloydb-password)
fi
state() { gcloud alloydb "$@" $HERE --format='value(state)' 2>> "$LOG"; }
wait_for() { local i; for ((i = 0; i < 90; i++)); do [ "$(state "$@")" = READY ] && { [ "$i" = 0 ] || echo; return 0; }; printf .; sleep 20; done; return 1; }
CLUSTER="clusters describe pellworth-shop"; MACHINE="instances describe main --cluster=pellworth-shop"
if [ -z "$(state $CLUSTER)" ]; then
  try 3 gcloud alloydb clusters create pellworth-shop $HERE --subscription-type=TRIAL --network=default \
    --password="$(cat .alloydb-password)" || [ -n "$(state $CLUSTER)" ] || stop "The AlloyDB trial was not created"
fi
wait_for $CLUSTER || stop "The AlloyDB cluster is not ready yet"

echo "6 of 6  The machine inside AlloyDB (about 10 minutes)"
if [ -z "$(state $MACHINE)" ]; then
  try 2 gcloud alloydb instances create main --cluster=pellworth-shop $HERE --instance-type=PRIMARY --cpu-count=8 \
    --availability-type=ZONAL --require-connectors --assign-inbound-public-ip=ASSIGN_IPV4 \
    --database-flags=password.enforce_complexity=on \
    || [ -n "$(state $MACHINE)" ] || stop "The AlloyDB machine was not created"
fi
wait_for $MACHINE || stop "The AlloyDB machine is not ready yet"
echo; echo "READY. Both databases are free trials"
