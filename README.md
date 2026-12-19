# DevOps Assistant — Google ADK on OpenShift S2I

![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Google ADK](https://img.shields.io/badge/Google-ADK-4285F4?logo=google&logoColor=white)
![OpenShift S2I](https://img.shields.io/badge/OpenShift-S2I-EE0000?logo=redhatopenshift&logoColor=white)
![No Dockerfile](https://img.shields.io/badge/Dockerfile-Not%20Required-2EA44F)

A minimal Python [Google ADK (Agent Development Kit)](https://adk.dev/) application built for a **10-minute live classroom demo**: deploy an AI agent directly from this GitHub repository onto **OpenShift** using **Source-to-Image (S2I)** — with **no Dockerfile** and **no Kubernetes YAML**.

## What the Agent Does

**DevOps Assistant** (`devops_assistant`) uses **`gemini-3.5-flash`** inside the built-in **ADK Web UI** to answer beginner-friendly questions about:

- **Linux** (files, permissions, processes, networking)
- **Docker** (images, containers, registries, commands)
- **Kubernetes** (Pods, Deployments, Services, Namespaces)
- **OpenShift** (S2I builds, Projects, Routes, Secrets)

No custom tools, databases, or multi-agent wiring are included — the focus is purely on deploying an AI agent cleanly with OpenShift S2I.

## How OpenShift S2I Deploys This App

```mermaid
flowchart LR
    GH["GitHub Repo<br/>(no Dockerfile)"] -->|Import from Git| S2I["OpenShift S2I Build<br/>(Python 3.12)"]
    S2I -->|pip install + package| POD["Pod (Non-Root UID)<br/>./app.sh -> 0.0.0.0:8080"]
    SEC["OpenShift Secret<br/>GOOGLE_API_KEY"] -.->|Injected env var| POD
    POD --> ROUTE["OpenShift Route<br/>(HTTPS :8080)"]
    ROUTE --> UI["Browser<br/>ADK Web UI"]
```

## Project Structure

```text
adk-openshift-demo/
├── devops_agent/
│   ├── __init__.py    # Exposes the agent module to ADK
│   └── agent.py       # Defines the DevOps Assistant agent (gemini-3.5-flash)
├── requirements.txt   # Only google-adk
├── app.sh             # S2I startup script (exec adk web --host 0.0.0.0 --port 8080)
├── .gitignore         # Excludes .env, .adk/, __pycache__/, .venv/
└── README.md
```

> **Classroom Demo Only:** `adk web` is an unauthenticated developer UI intended for learning and live demos — do not expose it directly to untrusted production traffic.

---

## Prerequisites

- Access to an **OpenShift** cluster (Web Console and/or the `oc` CLI)
- A **Gemini API key** from [Google AI Studio](https://aistudio.google.com/apikey) *(stored in an OpenShift Secret — never in Git)*
- This repository URL:
  ```text
  https://github.com/abhay-dandge/adk-openshift-demo.git
  ```

## Quick Jump

- [Option A: OpenShift Developer Console](#option-a-openshift-developer-console)
- [Option B: OpenShift CLI (`oc`)](#option-b-openshift-cli-oc)
- [Test the Deployed Agent](#test-the-deployed-agent)
- [Troubleshooting](#troubleshooting)

---

## Option A: OpenShift Developer Console

### 1. Import from Git & Select Python 3.12 S2I

1. Log in to the **OpenShift Web Console**.
2. Switch to the **Developer** perspective using the top-left dropdown.
3. Choose an existing **Project** (or click **Project → Create Project**, e.g., `adk-demo`).
4. Click **+Add** in the left navigation menu.
5. Under **Git Repository**, click **Import from Git**.
6. Paste the repository URL into **Git Repo URL**:
   ```text
   https://github.com/abhay-dandge/adk-openshift-demo.git
   ```
7. Wait for the green checkmark confirming OpenShift validated the repository.
8. Under **Import Strategy**, confirm **Import from Git** / **Builder Image** (Source-to-Image) is selected.
9. Choose **Python** as the builder image and select version **`3.12-ubi9`** *(or the available Python **3.12** stream)*.
10. Fill in **General**:
    - **Application:** `adk-demo-app`
    - **Name:** `devops-assistant`
11. Under **Resource type**, keep **Deployment** selected.
12. Under **Advanced options → Build configuration** *(optional check)*:
    - Confirm Git source pulls branch `main`.
    - OpenShift's Python 3.12 S2I builder automatically installs `requirements.txt` and runs `app.sh` on startup.
13. Under **Advanced options → Route**, **leave Create a route checked** *(or create it manually in step 3)*.
14. Click **Create**.

OpenShift automatically creates a **BuildConfig**, **ImageStream**, **Deployment**, **Service** (port `8080`), and **Route**. Wait until the outer circle around **`devops-assistant`** in **Topology** turns **dark blue** (*Running*).

> **Note on Non-Root Security:** OpenShift runs containers with a random non-root UID in group `0`. Because `app.sh` listens on non-privileged port **`8080`** and ADK falls back to in-memory storage if the directory is not writable, the pod starts cleanly under OpenShift's default restricted SCC.

### 2. Add `GOOGLE_API_KEY` Using an OpenShift Secret

1. In the **Developer** perspective, click **Secrets** in the left sidebar.
2. Click **Create** (top-right) → **Key/value secret**.
3. Enter:
   - **Secret name:** `gemini-api-secret`
   - **Key:** `GOOGLE_API_KEY`
   - **Value:** paste your Gemini API key
4. Click **Create**.
5. Attach the Secret to the Deployment:
   - Click **Topology** → click **`devops-assistant`**.
   - Click **Actions → Edit Deployment**.
   - Open the **Environment** tab.
   - Under **Environment from (ConfigMap or Secret)**, click **Add from ConfigMap or Secret**.
   - Leave the **prefix** blank and select **`gemini-api-secret`**.
   - Click **Save**.
6. Wait in **Topology** for the rolling restart to complete (pod ring turns **dark blue**).

### 3. Open or Create the OpenShift Route

If OpenShift already created a Route in step 1, find it under **Topology → `devops-assistant` → Resources → Routes** (or click the small **↗** arrow on the circle).

To create it manually:

1. Go to **Topology** → click **`devops-assistant`**.
2. Open the **Resources** tab → next to **Routes**, click **Create Route**.
3. Configure:
   - **Name:** `devops-assistant`
   - **Service:** `devops-assistant`
   - **Target Port:** `8080 -> 8080 (TCP)`
   - **Security:** check **Secure route** (`TLS Termination: Edge`, `Insecure Traffic: Redirect`)
4. Click **Create** and copy the generated HTTPS **Location** URL.

### 4. Check Build & Pod Logs

- **Build logs:** **Topology → `devops-assistant` → Resources → Builds → View logs**
- **Pod logs:** **Topology → `devops-assistant` → Resources → Pods → click pod name → Logs**
- **Pod events:** **Topology → `devops-assistant` → Resources → Pods → click pod name → Events**

### 5. Redeploy After Updating Source Code

1. Edit `devops_agent/agent.py`, commit, and push to `main` on GitHub.
2. In **Topology → `devops-assistant` → Resources → Builds**, click **Start build**.
3. Wait for the new pod to turn **dark blue**, then refresh the Route URL.

> **Optional Automation:** Copy the **GitHub Webhook URL** from the **BuildConfig → Details** tab and add it under GitHub **Settings → Webhooks** to trigger builds automatically on every `git push`.

---

## Option B: OpenShift CLI (`oc`)

Do the exact same deployment from your terminal using `oc`.

### 1. Log In and Create a Project

In the OpenShift Web Console, click your username (top-right) → **Copy login command** → **Display Token**, and run it in your terminal:

```bash
oc login --token=<YOUR_TOKEN> --server=<YOUR_OPENSHIFT_API_URL>
oc new-project adk-demo
```

### 2. Build & Deploy with Python 3.12 S2I

```bash
# Check available Python 3.12 builder tags (optional)
oc get is python -n openshift

# Create BuildConfig, ImageStream, Deployment, and Service from GitHub (no Dockerfile)
oc new-app python:3.12-ubi9~https://github.com/abhay-dandge/adk-openshift-demo.git \
  --name=devops-assistant

# Stream the S2I build logs (pip install google-adk + push image)
oc logs -f buildconfig/devops-assistant
```

> If your cluster does not have `python:3.12-ubi9`, substitute `python:3.12` (or `registry.access.redhat.com/ubi9/python-312`).

### 3. Create the Secret & Attach `GOOGLE_API_KEY`

```bash
# Store the API key in an OpenShift Secret (never in Git)
oc create secret generic gemini-api-secret \
  --from-literal=GOOGLE_API_KEY="YOUR_GEMINI_API_KEY"

# Inject the Secret as environment variables into the Deployment
oc set env deployment/devops-assistant --from=secret/gemini-api-secret

# Wait for the new pod rollout to finish
oc rollout status deployment/devops-assistant
```

*(If your builder image did not auto-detect `app.sh`, also run:)*

```bash
oc set env deployment/devops-assistant APP_SCRIPT=app.sh
```

### 4. Create a Secure HTTPS Route

```bash
oc create route edge devops-assistant \
  --service=devops-assistant \
  --port=8080 \
  --insecure-policy=Redirect

# Print the public Route URL
oc get route devops-assistant -o jsonpath='https://{.spec.host}{"\n"}'
```

### 5. Inspect Status, Logs & Events

```bash
# Check pod status
oc get pods

# Follow application logs (confirm "Uvicorn running on http://0.0.0.0:8080")
oc logs -f deployment/devops-assistant

# Inspect recent events if something fails to start
oc get events --sort-by='.lastTimestamp'

# Verify resources created
oc get all,secret -l app=devops-assistant
```

### 6. Redeploy After Updating Source Code

After pushing changes to `main` on GitHub:

```bash
oc start-build devops-assistant --follow
oc rollout status deployment/devops-assistant
```

### 7. Clean Up After the Demo

```bash
oc delete project adk-demo
```

---

## Test the Deployed Agent

1. Open the Route URL (`https://devops-assistant-<project>.apps.<cluster>/`) in your browser.
2. The default **Google ADK Web UI** loads.
3. In the top-left agent selector dropdown, choose **`devops_agent`**.
4. Send a test prompt:
   - *"What is a Pod in Kubernetes?"*
   - *"Explain the difference between a Deployment and a Route in OpenShift."*
   - *"Give me 3 basic Linux commands to inspect disk usage."*
5. Confirm you receive a response from **DevOps Assistant**.

---

## Troubleshooting

| Symptom | Likely Cause | Fix |
| --- | --- | --- |
| Build succeeds but pod exits immediately | Builder image did not auto-detect `app.sh` | Set `APP_SCRIPT=app.sh` (Console: **Deployment → Environment**, CLI: `oc set env deployment/devops-assistant APP_SCRIPT=app.sh`) |
| ADK Web UI loads but replies fail with auth/API error | `GOOGLE_API_KEY` Secret not attached or wrong key name | Confirm `gemini-api-secret` has exact key `GOOGLE_API_KEY` and is linked to `deployment/devops-assistant` |
| Route shows `Application is not available` | Pod still starting, failed, or wrong port | Check pod status/logs (`oc get pods`, `oc logs -f deployment/devops-assistant`) and verify Route port is `8080` |
| `devops_agent` missing from UI dropdown | Wrong Git branch or nested folder | Confirm BuildConfig pulls `main` and `devops_agent/`, `app.sh`, `requirements.txt` are at the repo root |
| Changes pushed to GitHub don't appear | New S2I build hasn't been triggered | Console: **Builds → Start build**, CLI: `oc start-build devops-assistant --follow` |
