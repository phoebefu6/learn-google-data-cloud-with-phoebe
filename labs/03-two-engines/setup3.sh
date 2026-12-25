#!/bin/bash
# Adds a catalog to Pellworth's project: the list of tables that every engine reads.
source ~/pellworth-data/env.sh || exit 1
LOG=~/pellworth-data/setup3.log; : > "$LOG"
stop() { echo; echo "STOPPED: $1"; echo "Fix that, then run this script again. Details are in $LOG"; exit 1; }
try() { # try TIMES COMMAND...: new permissions and products need a moment, so ask again before giving up
  local n=$1 i; shift
  for ((i = 1; i <= n; i++)); do "$@" >> "$LOG" 2>&1 && return 0; [ "$i" -lt "$n" ] && sleep 10; done
  return 1
}

echo "1 of 3  Switch on the catalog"
try 3 gcloud services enable biglake.googleapis.com --project="$PROJECT_ID" || stop "The catalog product was not switched on"

echo "2 of 3  Let Spark's identity use it"
for role in roles/biglake.editor roles/serviceusage.serviceUsageConsumer; do
  try 6 gcloud projects add-iam-policy-binding "$PROJECT_ID" --member="serviceAccount:$SPARK_SA" \
    --role="$role" --condition=None --format=none || stop "Spark's identity did not get $role"
done

echo "3 of 3  Create the catalog, on top of your own bucket"
make_catalog() {
  gcloud biglake iceberg catalogs describe pellworth --project="$PROJECT_ID" \
    || gcloud biglake iceberg catalogs create pellworth --project="$PROJECT_ID" --catalog-type=biglake \
         --default-location="gs://$BUCKET/lake" --credential-mode=end-user
}
try 6 make_catalog || stop "The catalog was not created"
echo; echo "READY. The catalog is called pellworth"
