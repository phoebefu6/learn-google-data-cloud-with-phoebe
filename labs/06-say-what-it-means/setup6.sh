#!/bin/bash
# Gives the agent an identity of its own. It may read the safe tables, and nothing else. Safe to run again.
source ~/pellworth-data/env.sh || exit 1
cd ~/pellworth-data || exit 1
LOG=~/pellworth-data/setup6.log; : > "$LOG"
stop() { echo; echo "STOPPED: $1"; echo "Fix that, then run this script again. Details are in $LOG"; exit 1; }
try() { # try TIMES COMMAND...: new permissions and products need a moment, so ask again before giving up
  local n=$1 i; shift
  for ((i = 1; i <= n; i++)); do "$@" >> "$LOG" 2>&1 && return 0; [ "$i" -lt "$n" ] && sleep 10; done
  return 1
}
P="--project=$PROJECT_ID"; AGENT="pellworth-agent@$PROJECT_ID.iam.gserviceaccount.com"

echo "1 of 4  Switch on the catalog and Gemini"
try 3 gcloud services enable dataplex.googleapis.com aiplatform.googleapis.com iamcredentials.googleapis.com $P \
  || stop "The products were not switched on"

echo "2 of 4  Google's Python library for Gemini"
GENAI=3.12.0
have_lib() { .venv/bin/python -c "from importlib.metadata import version as v; assert v('google-genai') == '$GENAI'"; }
get_lib() { have_lib || { python3 -m venv .venv && .venv/bin/pip install -q "google-genai==$GENAI" && have_lib; }; }
try 2 get_lib || stop "The Python library was not installed"

echo "3 of 4  An identity for the agent"
make_agent() {
  gcloud iam service-accounts describe "$AGENT" $P || gcloud iam service-accounts create pellworth-agent \
    --display-name="Answers questions about sales" $P
}
try 6 make_agent || stop "The agent's identity was not created"
for role in roles/bigquery.jobUser roles/dataplex.catalogViewer; do
  try 12 gcloud projects add-iam-policy-binding "$PROJECT_ID" --member="serviceAccount:$AGENT" --role="$role" \
    --condition=None --format=none || stop "The agent did not get $role"
done
try 6 gcloud iam service-accounts add-iam-policy-binding "$AGENT" $P --member="user:$(gcloud config get-value account 2>/dev/null)" \
  --role=roles/iam.serviceAccountTokenCreator --format=none || stop "You may not act as the agent yet"

echo "4 of 4  Open one door: the safe tables"
open_door() {
  python3 safe.py "GRANT \`roles/bigquery.dataViewer\` ON SCHEMA \`$PROJECT_ID.pellworth_safe\` TO 'serviceAccount:$AGENT'"
}
try 6 open_door || stop "The agent may not read the safe tables yet"
act_as_agent() { gcloud auth print-access-token --impersonate-service-account="$AGENT" > /dev/null; }
try 30 act_as_agent || stop "You may not act as the agent yet"
echo; echo "READY. The agent can read two tables"
