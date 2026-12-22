# Hosting the historical rainfall dashboard

The live dashboard runs on ChatGPT Sites. The repository also supports a separate private Cloud Run deployment. Hosting and build charges may apply.

1. Open Cloud Shell with a billing-enabled project selected. Check the project and budget first.
2. Clone the repository and enter the service directory.

```bash
git clone https://github.com/mkdileep2004-dotcom/Flood-Landslide-Risk-Prediction.git
cd Flood-Landslide-Risk-Prediction/hazard
export PROJECT="$(gcloud config get-value project)"
export REGION=us-central1
echo "$PROJECT"
```

3. Confirm the target project, then run the [local checks](hazard/README.md) and stop Gunicorn with Ctrl+C.
4. Run `bash deploy.sh`. This enables Cloud Storage, Cloud Build, Artifact Registry and Cloud Run, archives the panel, parameters and metrics, and deploys hazard-lab. An existing service with this name receives a new revision. Check [deployment permissions](https://cloud.google.com/run/docs/deploying-source-code).
5. Run `gcloud run services proxy hazard-lab --region "$REGION" --port 8080` and use Web Preview on port 8080. Test the example POST request in the service README.
6. Stop the proxy after testing. Review Cloud Run logs and billing. Remove unused demo services, bucket objects and images when finished.
