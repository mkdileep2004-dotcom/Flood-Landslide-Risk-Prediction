#!/bin/bash
set -euo pipefail # Stop if any step fails or a required variable is missing.
: "${PROJECT:?Export PROJECT first}" # Select an authorized Google Cloud project.
REGION=${REGION:-us-central1} # Keep storage and compute together.
BUCKET="gs://${PROJECT}-hazard-lab" # Use a project-specific archive.
gcloud config set project "$PROJECT" # Set the active project in this shell.
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com storage.googleapis.com # Enable hosting, builds, image storage and data storage.
if ! gcloud storage buckets describe "$BUCKET" >/dev/null 2>&1; then
  gcloud storage buckets create "$BUCKET" --location="$REGION" --uniform-bucket-level-access --public-access-prevention # Keep the archive private.
fi
RUN=$(date -u +%Y%m%dT%H%M%SZ) # Give this training run a unique UTC folder.
gcloud storage cp hazards.csv model.json metrics.json "$BUCKET/$RUN/" # Archive data, weights and evaluation.
gcloud run deploy hazard-lab --source . --region "$REGION" --no-allow-unauthenticated --max-instances 2 --min-instances 0 --quiet # Build and deploy privately.
