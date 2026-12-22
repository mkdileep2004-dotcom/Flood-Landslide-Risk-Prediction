# Your first Google Cloud machine learning project

**Goal** — Open a private web form, submit six measurements and receive two event probabilities and two risk scores. The data is fictional. Never use this demo for emergency decisions.

Use a computer browser. Keep this guide, Code-walkthrough.md and the [Google Cloud console](https://console.cloud.google.com/) open in separate tabs. Download hazard.zip. Upload only hazard.zip to Cloud Shell. If a console menu has moved, search for the bold service name using the top search box.

## 1 · Make a project

1. Sign in. Click the project selector beside the Google Cloud logo → **New project**. You can also open [Create project](https://console.cloud.google.com/projectcreate).
2. Type **Flood Landslide Lab**. Select your permitted organization and folder, or **No organization** for a personal account if available. Click **Create**.
3. Wait for the notification, then click **Select project**. Open the selector again and copy the **ID** column. A project ID might look like flood-lab-123456. The display name and numeric project number serve different purposes.
4. You can practice through section 4 before deploying. For deployment open **Billing → My projects**, find the project, use the actions menu → **Change billing** or **Link billing account**, select your billing account and confirm. If the project already has billing enabled, leave it linked.
5. Open **Billing → Budgets & alerts → Create budget**. Scope it to this project. Choose a small amount in your billing currency, review the email recipients and thresholds, then click **Finish** or **Save**. Alerts can arrive late and do not stop spending. Builds, storage, logs and compute may incur charges.

## 2 · Set up a browser-based coding workspace

Cloud Shell is a temporary Linux computer with a persistent home directory subject to Google’s retention limits. Cloud Run will host the finished app independently.

1. Click the **Activate Cloud Shell** terminal icon (>_) in the top toolbar. Click **Continue** if prompted. Allow startup and click **Authorize** when your own Google Cloud command asks for permission.
2. In the lower terminal toolbar click **More ⋮ → Upload → Choose files**. Select hazard.zip, choose the home directory as destination and click **Upload**. Wait for completion.
3. Run one line at a time. Press Enter after each line. Text following # is an explanation.

```bash
cd ~                        # Go to your home folder.
ls -lh hazard.zip           # Confirm the archive is present.
unzip hazard.zip            # Extract once into a folder named hazard.
cd hazard                   # Make that folder your working directory.
pwd                         # The path should end in /hazard.
ls -a                       # Include hidden files such as .gcloudignore.
python3 --version           # Use Python 3.11 or newer, preferably 3.12.
python3 -m venv .venv       # Make an isolated area for this project's libraries.
source .venv/bin/activate   # Use that area in this terminal.
python -m pip install -r training.txt  # Install Flask, Gunicorn, scikit-learn and dependencies.
```

Click **Open Editor → File → Open Folder**, select the hazard folder under your home directory, and click **OK**. Click files in the left panel. Use **Open Terminal** to return. If your session restarts, repeat the next two lines.

```bash
cd ~/hazard                  # Return to the project.
source .venv/bin/activate    # Select its Python environment again.
```

**To practice typing the code from scratch**, keep the extracted folder as a reference. Create a separate folder with `mkdir ~/hazard-practice`, open it in the editor, and use **New File** for each of the 11 filenames in Code-walkthrough.md. Create **New Folder → templates** for index.html. Keep indentation and capitalization, including the leading dot in .gcloudignore. Save with Ctrl+S or Cmd+S. Run the same setup and training commands inside the practice folder. The CSV, model and metrics are generated automatically. Use your chosen folder throughout.

## 3 · Generate and train

Read generate.py with the line guide first. Its outer loop visits days and its inner loop visits sites. The labels are random draws from invented formulas. This makes it possible to teach classification without collecting observations.

```bash
python generate.py        # Replace the supplied data with the reproducible simulation.
head -n 3 hazards.csv     # Read the column names and two site-days.
wc -l hazards.csv         # Expect 21901 lines including the header.
python train.py           # Learn from 2022 and evaluate using 2023.
cat model.json            # Inspect the starting score and four weights per hazard.
cat metrics.json          # Inspect performance on the 10,950 held-out rows.
python test.py            # Run automated checks and print the default response.
```

Each site-day is one row. Rainfall, soil moisture, river stage and slope are the four predictors. The final columns record whether each event occurs within the simulated next day. A separate logistic regression learns each outcome. For a first reading, think of each weight as a multiplier and the bias as the starting value. The sigmoid turns their combined score into a fraction between zero and one.

Look for ROC AUC near 0.941 for flood and 0.907 for landslide. An AUC of 0.941 does not mean 94.1% of forecasts were correct. It measures how often an event ranks above a non-event, giving half credit for ties. Read each matrix as [[correct negatives, false alarms], [missed events, correct positives]]. At a probability threshold of 0.5 the slide model missed 742 of 1,313 simulated events. The same locations appear in both years and the training model resembles the simulation formula. Real-world accuracy remains unknown.

## 4 · Preview before paying for hosting

```bash
gunicorn --bind 0.0.0.0:8080 app:app  # Listen for web requests on port 8080.
```

Leave this command running. Click **Web Preview → Preview on port 8080** in the Cloud Shell toolbar. If a new tab is blocked, allow pop-ups for Cloud Shell. Click **Calculate both risks**. The default inputs are 100 mm, 80%, 105%, 25 degrees, 8,000 people and 0.75 vulnerability.

| Output | Flood | Landslide |
|---|---:|---:|
| Event probability | 93.0% | 54.1% |
| Risk index | 55.82 | 32.47 |
| Label | High | Moderate |

For the flood calculation, 0.93028 × (8,000 ÷ 10,000) × 0.75 × 100 gives 55.82 after rounding. Try population 0. The risk indices drop to zero while both probabilities stay fixed. This only measures the chosen population factor. It ignores damage to roads, crops or buildings. The bands below 15, 15 to below 40 and 40 or higher are arbitrary teaching choices.

Return to the terminal and press **Ctrl+C** to release port 8080. You can stop here for a classroom demonstration.

## 5 · Enable cloud services

Check the selected project again. Open **Navigation menu ☰ → APIs & Services → Library**. Open each link below, confirm the same project at the top and click **Enable**. If you see **Manage**, it is already enabled. Return to Library for the next entry. The script repeats these checks automatically.

| Library entry | What it does |
|---|---|
| [Cloud Run Admin API](https://console.cloud.google.com/apis/library/run.googleapis.com) | Hosts the private service |
| [Cloud Build API](https://console.cloud.google.com/apis/library/cloudbuild.googleapis.com) | Builds a container image using Dockerfile |
| [Artifact Registry API](https://console.cloud.google.com/apis/library/artifactregistry.googleapis.com) | Stores the built image |
| [Cloud Storage API](https://console.cloud.google.com/apis/library/storage.googleapis.com) | Archives the CSV, model and metrics |

Confirm under **APIs & Services → Enabled APIs & services**. Service Usage is normally enabled for API management. Cloud Logging and Cloud Monitoring are normally available by default. If disabled, enable logging.googleapis.com and monitoring.googleapis.com for diagnostics. No VM, API key, database or Vertex AI endpoint is needed.

## 6 · Check identities before deployment

In the terminal replace the sample ID with your real project ID, keeping quotes.

```bash
export PROJECT="your-project-id"  # Pass the ID to the deployment script.
export REGION="us-central1"       # Use one permitted region for the bucket and service.
gcloud config set project "$PROJECT"  # Select the destination for later commands.
gcloud auth list                  # Check the account marked with an asterisk.
gcloud projects describe "$PROJECT" --format='value(projectId)'  # Verify the exact target.
gcloud builds get-default-service-account --region="$REGION"  # Find the default builder identity.
```

**IAM** controls who can do what. A service account is an identity for software. The person deploying, the builder and the running app have different jobs, even if defaults reuse an account.

- Open **IAM & Admin → IAM**. Search for the build account email printed above. If it lacks **Cloud Run Builder** (roles/run.builder), an authorized administrator can click **Grant access**, paste the builder email into **New principals**, select **Cloud Run Builder**, then click **Save**. Check the actual builder in Cloud Build history if it differs. Allow time for permissions to propagate.
- For a managed school project, ask the administrator to check your access against [Google’s source deployment requirements](https://cloud.google.com/run/docs/deploying-source-code). Typical permissions include Cloud Run Source Developer, Service Usage Consumer, Service Account User on the runtime identity and Cloud Run Invoker to test. The script also needs API enablement, bucket creation, object upload and permission to set service access. An administrator can enable APIs and provision storage in advance. Avoid granting broad Owner access or creating downloadable keys.
- A fresh project may need its default service identity provisioned. If the builder lookup fails, check Cloud Build API status and the build details before granting any role. Never guess an account email.

## 7 · Deploy once

Check that the folder contains only project files, with no credentials. Source deployment uploads files except those excluded by .gcloudignore. Use a fresh project to avoid collisions with existing resources.

```bash
pwd                       # Confirm the project directory.
ls model.json Dockerfile  # Confirm both files exist.
bash deploy.sh            # Create the archive, build the container and deploy hazard-lab.
```

Wait for the command to finish. It runs in quiet mode. If the CLI requests repository creation interactively on your version, confirm the project and default cloud-run-source-deploy repository before accepting. The service requires authentication. Its URL alone may return 403.

**Check the result in the console**

1. **Cloud Storage → Buckets → PROJECT-ID-hazard-lab → timestamp folder**. Look for hazards.csv, model.json and metrics.json. These are archived copies.
2. **Cloud Build → History**. Select the chosen region and latest build. Open **Build log** to see the Docker steps.
3. **Artifact Registry → Repositories**. Open the source deployment repository and locate the hazard-lab image.
4. **Cloud Run → Services → hazard-lab → Revisions**. Check the new revision is ready and receiving traffic. Under **Security** check that authentication is required.

Training happens in Cloud Shell. The container carries its own model.json. Replacing a file in the storage bucket alone will not update the running application.

## 8 · Test the hosted version

```bash
gcloud run services proxy hazard-lab --project="$PROJECT" --region="$REGION" --port=8080
```

This forwards requests through your signed-in identity. Keep the terminal running. Click **Web Preview → Preview on port 8080**. Repeat the earlier test. Use the **+** next to the terminal tab to open a second terminal on the same Cloud Shell machine.

```bash
cd ~/hazard  # Find the example request.
curl -i -H 'Content-Type: application/json' -d @example.json http://localhost:8080/predict
```

The -i option shows the HTTP status. The header declares JSON. The -d option sends the named file as a POST request. The final path selects the prediction endpoint. Expect HTTP 200 and a JSON object with synthetic set to true. Try the following deliberate error.

```bash
curl -i -H 'Content-Type: application/json' -d '{}' http://localhost:8080/predict
```

Expect HTTP 400 and the list of missing inputs. Stop the proxy in the first terminal with Ctrl+C. This leaves Cloud Run deployed.

## 9 · Diagnose, update and clean up

Open **Cloud Run → Services → hazard-lab → Logs** for HTTP statuses and application errors. Open **Metrics** or **Observability → Metrics** for requests, latency and instance count.

| Symptom | What to check |
|---|---|
| File missing | Run pwd and ls -a. Check you entered the extracted project directory. |
| No module named flask | Activate .venv again and reinstall training.txt. |
| No matching scikit-learn | Check python3 --version and use Python 3.11 or newer. |
| Port in use | Stop the earlier Gunicorn or proxy command with Ctrl+C. |
| Bucket already exists | Check the project and bucket ownership. For a global name collision choose a unique suffix on line 5 of deploy.sh. |
| Permission denied | Read the named permission and principal. Check billing, API status and IAM for that identity. |
| Build failed | Read the first failed step in Cloud Build History. Check builder roles and Dockerfile capitalization. |
| 403 in browser | Use the authenticated proxy and check Cloud Run Invoker access. |
| 500 on the form | Open service logs and check templates/index.html and model.json. |

After changing training code, run python train.py, python test.py and bash deploy.sh again. Each deployment creates a revision. To revert, choose **Cloud Run → hazard-lab → Manage traffic**, send 100% to the last working revision and save.

**When finished**, save any work you need. For a disposable lab project only, check its ID and contents carefully, then open **IAM & Admin → Settings → Shut down**, enter the project ID and confirm only if you intend to remove the whole project. For a shared project, keep it active. Delete only your own demo service through **Cloud Run → Services → hazard-lab → Delete**. Review demo images in Artifact Registry and your archive and build source objects in Cloud Storage. Avoid deleting shared repositories or buckets. Review **Billing → Reports** for remaining costs. Budget alerts and scale-to-zero do not guarantee zero charges.

Further reading — [Cloud Shell preview](https://cloud.google.com/shell/docs/using-web-preview) · [Private Cloud Run testing](https://cloud.google.com/run/docs/authenticating/developers) · [Billing budgets](https://cloud.google.com/billing/docs/how-to/budgets)
