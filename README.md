# DevOps Assistant — Google ADK on OpenShift S2I

![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Google ADK](https://img.shields.io/badge/Google-ADK-4285F4?logo=google&logoColor=white)
![OpenShift S2I](https://img.shields.io/badge/OpenShift-S2I-EE0000?logo=redhatopenshift&logoColor=white)
![No Dockerfile](https://img.shields.io/badge/Dockerfile-Not%20Required-2EA44F)

A minimal Python [Google ADK (Agent Development Kit)](https://adk.dev/) application built for a **10-minute live classroom demo**: deploy an AI agent directly from **GitHub** onto **OpenShift** using **Source-to-Image (S2I)** — with **no Dockerfile**, **no custom frontend**, and **no Kubernetes YAML**.

## What the Agent Does

**DevOps Assistant** (`devops_assistant`) is a beginner-friendly conversational agent powered by **`gemini-3.5-flash`** inside the built-in **ADK Web UI**. It answers basic questions with clear explanations and short command examples on:

- **Linux** (files, permissions, processes, networking)
- **Docker** (images, containers, registries, commands)
- **Kubernetes** (Pods, Deployments, Services, Namespaces)
- **OpenShift** (S2I builds, Projects, Routes, Secrets)

No custom tools, databases, or multi-agent wiring are included so students can focus on how OpenShift S2I turns source code into a running container.

## How It Works

```mermaid
flowchart LR
    GH["GitHub Repo<br/>(no Dockerfile)"] -->|Import from Git| S2I["OpenShift S2I Build<br/>(Python 3.12)"]
    S2I -->|pip install + package| POD["Pod (Non-Root UID)<br/>./app.sh -> 0.0.0.0:8080"]
    SEC["OpenShift Secret<br/>GOOGLE_API_KEY"] -.->|Injected env var| POD
    POD --> ROUTE["OpenShift Route<br/>(HTTPS)"]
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

> **Why no Dockerfile?** OpenShift's Python 3.12 S2I builder installs dependencies from `requirements.txt` and automatically executes `app.sh` on startup. (If your cluster's builder image does not auto-detect `app.sh`, set the environment variable `APP_SCRIPT=app.sh`.)

> **Classroom Demo Only:** `adk web` is an unauthenticated developer UI designed for learning and local demos — do not expose it directly to untrusted production traffic.

---

## Quick Jump

1. [Run Locally](#1-run-locally)
2. [Push the Project to GitHub](#2-push-the-project-to-github)
3. [Deploy Using the OpenShift Developer Console](#3-deploy-using-the-openshift-developer-console)
4. [Select the Python S2I Builder](#4-select-the-python-s2i-builder)
5. [Configure `GOOGLE_API_KEY` Using OpenShift Secrets](#5-configure-google_api_key-using-openshift-secrets)
6. [Create an OpenShift Route](#6-create-an-openshift-route)
7. [Test the Deployed Agent](#7-test-the-deployed-agent)
8. [Redeploy After Changing the Source Code](#8-redeploy-after-changing-the-source-code)
9. [Quick Troubleshooting](#quick-troubleshooting)

---

## 1. Run Locally

### Prerequisites
- **Python 3.11+** (3.12 matches the OpenShift S2I builder)
- A **Gemini API key** from [Google AI Studio](https://aistudio.google.com/apikey)

### Steps

```bash
git clone https://github.com/abhay-dandge/adk-openshift-demo.git
cd adk-openshift-demo

# Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install Google ADK
pip install -r requirements.txt

# Export your API key for this terminal session (never commit keys)
export GOOGLE_API_KEY="YOUR_GEMINI_API_KEY"

# Start the ADK Web UI on 0.0.0.0:8080
./app.sh
```

Open **http://localhost:8080**, choose **`devops_agent`** from the top-left dropdown, and try asking:
- *"What is the difference between a Docker image and a container?"*
- *"How do I check running pods in OpenShift?"*

---

## 2. Push the Project to GitHub

If you are creating your own fork/copy for class:

1. Create a new empty repository on GitHub (for example, `adk-openshift-demo`).
2. Push the contents of `adk-openshift-demo/` as the **repository root** so `app.sh` and `requirements.txt` sit at the top level:

```bash
cd adk-openshift-demo
git init
git add .
git commit -m "Initial DevOps Assistant ADK S2I demo"
git branch -M main
git remote add origin https://github.com/<your-username>/adk-openshift-demo.git
git push -u origin main
```

Double-check that `.env` and `.venv/` are not committed (`.gitignore` already excludes them).

---

## 3. Deploy Using the OpenShift Developer Console

1. Log in to the **OpenShift Web Console**.
2. Switch to the **Developer** perspective (top-left dropdown).
3. Select (or create) your **Project / Namespace**.
4. Click **+Add** in the left sidebar.
5. Under **Git Repository**, click **Import from Git**.
6. Paste the GitHub repository URL:

   ```text
   https://github.com/abhay-dandge/adk-openshift-demo.git
   ```

7. OpenShift automatically validates the repository.

---

## 4. Select the Python S2I Builder

1. Under **Import Strategy**, confirm **Builder Image** (Source-to-Image) is selected.
2. Select **Python** as the builder image.
3. Choose **Builder Image Version**: **`3.12-ubi9`** (or the available Python **3.12** stream).
4. Under **General**:
   - **Application name:** `adk-demo-app`
   - **Name:** `devops-assistant`
5. Keep **Resources** as **Deployment** (default).
6. Click **Create**.

OpenShift clones the repo, runs `pip install -r requirements.txt`, builds a runnable container image, and launches `./app.sh`. Wait until the pod ring in **Topology** turns **dark blue** (*Running*). Click the build icon → **View logs** to watch it live.

---

## 5. Configure `GOOGLE_API_KEY` Using OpenShift Secrets

The API key is **never** stored in source code or Git. Inject it at runtime using an OpenShift Secret:

1. In the **Developer** perspective, open **Secrets** in the left menu *(or **Administrator → Workloads → Secrets**)*.
2. Click **Create → Key/value secret**.
3. Enter:
   - **Secret name:** `gemini-api-secret`
   - **Key:** `GOOGLE_API_KEY`
   - **Value:** your Gemini API key
4. Click **Create**.
5. Attach the Secret to the Deployment:
   - Go to **Topology** and click **`devops-assistant`**.
   - Click the Deployment name (or **Actions → Edit Deployment**).
   - Open the **Environment** tab.
   - Under **Environment from (ConfigMap or Secret)**, click **Add from ConfigMap or Secret**.
   - Leave the prefix blank and select **`gemini-api-secret`**.
   - Click **Save**.

OpenShift automatically triggers a rolling restart so the pod comes up with `GOOGLE_API_KEY` injected as an environment variable.

<details>
<summary><strong>Prefer the <code>oc</code> CLI?</strong></summary>

```bash
oc create secret generic gemini-api-secret \
  --from-literal=GOOGLE_API_KEY="YOUR_GEMINI_API_KEY"

oc set env deployment/devops-assistant --from=secret/gemini-api-secret
```

</details>

---

## 6. Create an OpenShift Route

If you enabled **Create a route to the Application** during **Import from Git**, skip to step 7. Otherwise:

1. Go to **Topology** and click **`devops-assistant`**.
2. Open the **Resources** tab and under **Routes**, click **Create Route** *(or **Networking → Routes → Create Route**)*.
3. Fill in:
   - **Name:** `devops-assistant`
   - **Service:** `devops-assistant`
   - **Target Port:** `8080 -> 8080 (TCP)`
   - **Security:** enable **Secure route**, **TLS Termination:** `Edge`, **Insecure Traffic:** `Redirect`
4. Click **Create**.

Copy the generated **Location** URL (e.g., `https://devops-assistant-<project>.apps.<cluster>/`).

---

## 7. Test the Deployed Agent

1. Open the Route URL in your browser.
2. The default **Google ADK Web UI** loads.
3. Select **`devops_agent`** from the agent selector (top-left).
4. Try these sample prompts:
   - *"What is a Pod in Kubernetes?"*
   - *"Explain the difference between a Deployment and a Route in OpenShift."*
   - *"Give me 3 basic Linux commands to inspect disk usage."*

### Arbitrary Non-Root User Support
OpenShift runs every pod with a random non-root UID in group `0`. Because `app.sh` binds to non-privileged port **`8080`**, avoids writing to root-owned directories, and ADK automatically falls back to in-memory storage if the directory is not writable, it starts cleanly under OpenShift's default restricted security context.

---

## 8. Redeploy After Changing the Source Code

1. Edit `devops_agent/agent.py` (for example, tweak the agent's `instruction`).
2. Commit and push to GitHub:

   ```bash
   git add devops_agent/agent.py
   git commit -m "Update DevOps Assistant instructions"
   git push
   ```

3. In the OpenShift **Developer** perspective, open **Topology → `devops-assistant`**.
4. Under **Builds**, click **Start build**.
5. OpenShift pulls the latest commit, rebuilds the image via S2I, and rolls out the updated pod. Refresh the Route URL once ready.

> **Tip:** To trigger rebuilds automatically on every `git push`, copy the **GitHub Webhook URL** from your BuildConfig's **Details** tab and add it under your GitHub repository's **Settings → Webhooks**.

---

## Quick Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| Build succeeds but container exits on startup | Builder did not auto-detect `app.sh` | Set `APP_SCRIPT=app.sh` in the Deployment's environment variables |
| Web UI loads but replies fail with auth error | `GOOGLE_API_KEY` not attached | Verify `gemini-api-secret` contains key `GOOGLE_API_KEY` and is linked to the Deployment |
| Route shows `Application is not available` | Pod still starting or target port mismatch | Wait for the pod to turn **dark blue** and confirm Route target port is `8080` |
| `devops_agent` missing from dropdown | Repo was pushed with an extra nested folder | Ensure `devops_agent/`, `app.sh`, and `requirements.txt` are at the root of the Git repo |
