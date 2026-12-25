#!/usr/bin/env bash
# Builds Pellworth's data project: billing alert, network, one identity and a private bucket.
# Safe to run again: it skips whatever is already there. Nothing it creates costs money while idle.
set -uo pipefail
LAB="$HOME/pellworth-data"
LOG="$LAB/setup.log"
mkdir -p "$LAB" && cd "$LAB" || exit 1
# Forget any other project this terminal was using, then load this one.
unset PROJECT_ID BILLING_ACCOUNT
touch env.sh && source ./env.sh

say()  { echo; echo "== $1"; }
stop() { echo; echo "STOPPED: $1"; echo "Fix that, then run this script again. Details are in $LOG"; exit 1; }
# try TIMES COMMAND...: a new account or API can take a minute to exist everywhere, so ask again.
try() {
  local times=$1 i; shift
  for i in $(seq "$times"); do
    "$@" >> "$LOG" 2>&1 && return 0
    [ "$i" -lt "$times" ] && sleep 10
  done
  return 1
}

say "1 of 7  Who and what pays"
echo "Signed in as $(gcloud config get-value account 2>/dev/null)"
read -r -p "Is that your personal account? Type y or n: " yes
[ "$yes" = "y" ] || stop "Switch to a browser profile with your personal account"
if [ -z "${BILLING_ACCOUNT:-}" ]; then
  ids=(); names=()
  while IFS=$'\t' read -r id name; do
    [ -n "$id" ] && ids+=("${id#billingAccounts/}") && names+=("$name")
  done < <(gcloud billing accounts list --filter=open=true --format='value(name,displayName)' 2>> "$LOG")
  [ "${#ids[@]}" -gt 0 ] || stop "No open billing account found. Create one in the billing console"
  for i in "${!ids[@]}"; do echo "  $((i + 1))) ${names[$i]}"; done
  read -r -p "Which billing account is your personal one? Type its number: " n
  [[ "$n" =~ ^[1-9][0-9]*$ ]] && [ "$n" -le "${#ids[@]}" ] || stop "That number is not on the list"
  BILLING_ACCOUNT="${ids[$((n - 1))]}"
fi

say "2 of 7  Project, billing, region"
state=""
[ -n "${PROJECT_ID:-}" ] && state=$(gcloud projects describe "$PROJECT_ID" --format='value(lifecycleState)' 2>> "$LOG")
if [ -z "${PROJECT_ID:-}" ] || [ "$state" = "DELETE_REQUESTED" ]; then
  PROJECT_ID="pellworth-data-$(openssl rand -hex 3)"; state=""
fi
cat > env.sh <<EOF
export PROJECT_ID=$PROJECT_ID
export REGION=us-central1
export BILLING_ACCOUNT=$BILLING_ACCOUNT
export BUCKET=$PROJECT_ID-lake
export SPARK_SA=spark-run@$PROJECT_ID.iam.gserviceaccount.com
EOF
source ./env.sh
[ "$state" = "ACTIVE" ] || try 1 gcloud projects create "$PROJECT_ID" --name="Pellworth Data" \
  || stop "The project was not created"
try 1 gcloud config set project "$PROJECT_ID" || stop "The project was not selected"
try 1 gcloud config set dataproc/region "$REGION" || stop "The region was not set"
try 3 gcloud billing projects link "$PROJECT_ID" --billing-account="$BILLING_ACCOUNT" \
  || stop "Billing was not linked"

say "3 of 7  Switch on the products (1 to 2 minutes)"
try 3 gcloud services enable compute.googleapis.com dataproc.googleapis.com storage.googleapis.com \
  bigquery.googleapis.com billingbudgets.googleapis.com iam.googleapis.com cloudresourcemanager.googleapis.com \
  || stop "The products were not switched on"

say "4 of 7  Budget alert"
have_alert() {
  gcloud billing budgets list --billing-account="$BILLING_ACCOUNT" --format='value(displayName)' 2>> "$LOG" \
    | grep -qx "$PROJECT_ID-alert"
}
# 10 is in your billing currency. Credits are left out, so they cannot hide the spending.
make_alert() {
  have_alert || gcloud billing budgets create --billing-account="$BILLING_ACCOUNT" \
    --display-name="$PROJECT_ID-alert" --budget-amount=10 --calendar-period=month \
    --filter-projects="projects/$PROJECT_ID" --credit-types-treatment=exclude-all-credits \
    --threshold-rule=percent=0.5 --threshold-rule=percent=0.9 \
    --threshold-rule=percent=1.0,basis=forecasted-spend
}
try 12 make_alert || stop "The budget alert was not created"

say "5 of 7  A private network"
have_net()  { gcloud compute networks describe default --project="$PROJECT_ID" --format='value(name)'; }
have_rule() { gcloud compute firewall-rules describe default-allow-internal --project="$PROJECT_ID" --format='value(name)'; }
make_net()  { have_net || gcloud compute networks create default --subnet-mode=auto --project="$PROJECT_ID"; }
make_rule() {
  have_rule || gcloud compute firewall-rules create default-allow-internal --network=default --project="$PROJECT_ID" \
    --source-ranges=10.128.0.0/9 --allow=tcp,udp,icmp
}
try 6 have_net || try 3 make_net || stop "The network was not created"
try 6 make_rule || stop "The network rule was not created"

say "6 of 7  One identity for Spark, and a private bucket"
make_account() {
  gcloud iam service-accounts describe "$SPARK_SA" || gcloud iam service-accounts create spark-run --display-name="Spark jobs"
}
try 6 make_account || stop "The Spark identity was not created"
try 12 gcloud projects add-iam-policy-binding "$PROJECT_ID" --member="serviceAccount:$SPARK_SA" \
  --role=roles/dataproc.worker --condition=None --format=none || stop "The Spark identity did not get its role"
make_bucket() {
  gcloud storage buckets describe "gs://$BUCKET" --format='value(name)' \
    || gcloud storage buckets create "gs://$BUCKET" --location="$REGION" \
         --uniform-bucket-level-access --public-access-prevention
}
try 6 make_bucket || stop "The private bucket was not created"
echo "Spark writes its logs here" > keep.txt
try 6 gcloud storage cp keep.txt "gs://$BUCKET/logs/old/keep.txt" || stop "The log folder was not created"

say "7 of 7  How many CPUs may this project use?"
limit() { python3 -c "
import json, sys
print(next((int(q['limit']) for q in json.load(sys.stdin).get('quotas', []) if q['metric'] == '$1'), 0))"; }
here=$(gcloud compute regions describe "$REGION" --project="$PROJECT_ID" --format=json 2>> "$LOG" | limit CPUS 2>> "$LOG")
total=$(gcloud compute project-info describe --project="$PROJECT_ID" --format=json 2>> "$LOG" | limit CPUS_ALL_REGIONS 2>> "$LOG")
here=${here:-0}; total=${total:-0}
echo "This region: $here. All regions together: $total. (0 means Google gave no number)"
low=$here; [ "$total" -gt 0 ] && [ "$total" -lt "$here" ] && low=$total
if [ "$low" -gt 0 ] && [ "$low" -lt 4 ]; then stop "Tonight's small cluster needs 4 CPUs, and this project may use $low"; fi
if [ "$low" -gt 0 ] && [ "$low" -lt 12 ]; then
  echo "NOTE: enough for tonight. Session 2 needs 12, so check that your billing account is not a free trial."
fi
echo
echo "READY. In this terminal, now run: source ~/pellworth-data/env.sh"
