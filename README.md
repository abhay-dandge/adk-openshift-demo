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

- Access to an **OpenShift** cluster with the **Developer** perspective enabled
- A **Gemini API key** from [Google AI Studio](https://aistudio.google.com/apikey) *(you will store this in an OpenShift Secret — never in Git)*
- This repository URL:
  ```text
  https://github.com/abhay-dandge/adk-openshift-demo.git
  ```

---

## Step-by-Step OpenShift Deployment

### Step 1: Import from Git & Select Python 3.12 S2I

1. Log in to the **OpenShift Web Console**.
2. Switch to the **Developer** perspective using the top-left dropdown.
3. Choose an existing **Project** (or click **Project → Create Project** and give it a name such as `adk-demo`).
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
13. Under **Advanced options → Route**, **leave Create a route checked** *(or create it manually in Step 3)*.
14. Click **Create**.

### What Happens During the Build
- OpenShift creates a **BuildConfig**, **ImageStream**, **Deployment**, **Service** (port `8080`), and **Route** automatically.
- To watch progress, stay in **Topology**, click **`devops-assistant`**, open the **Resources** tab, and click **View logs** next to the running **Build**.
- You will see `pip install -r requirements.txt` install `google-adk`, push the new image to OpenShift's internal registry, and start the pod.
- Wait until the outer circle around **`devops-assistant`** in **Topology** turns **dark blue** (*Running*).

> **Note on Non-Root Security:** OpenShift automatically runs the container with a random non-root UID in group `0`. Because `app.sh` listens on non-privileged port **`8080`** and ADK falls back to in-memory storage if the directory is not writable, the pod starts cleanly under OpenShift's default restricted SCC.

---

### Step 2: Add `GOOGLE_API_KEY` Using an OpenShift Secret

Never commit your API key to GitHub. Inject it into the running pod through an OpenShift Secret:

1. In the **Developer** perspective, click **Secrets** in the left sidebar.
2. Click **Create** (top-right) → **Key/value secret**.
3. Enter the exact fields:
   - **Secret name:** `gemini-api-secret`
   - **Key:** `GOOGLE_API_KEY`
   - **Value:** paste your Gemini API key
4. Click **Create**.
5. Attach the Secret to the Deployment:
   - Click **Topology** in the left sidebar.
   - Click the **`devops-assistant`** node.
   - Click the **Actions** dropdown (top-right of the side panel) → **Edit Deployment**.
   - Click the **Environment** tab.
   - Scroll to **Environment from (ConfigMap or Secret)** and click **Add from ConfigMap or Secret**.
   - Leave the **prefix** blank.
   - Under **ConfigMap or Secret**, select **`gemini-api-secret`**.
   - Click **Save**.
6. Return to **Topology**. OpenShift automatically performs a rolling restart so the new pod starts with `GOOGLE_API_KEY` loaded as an environment variable.
7. Wait until the new pod ring turns **dark blue** (*Running*).

> **Verify the Secret is Attached:** Click **`devops-assistant`** → **Resources** tab → click the running **Pod** → **Logs**. You should see `Uvicorn running on http://0.0.0.0:8080` and no permission errors.

---

### Step 3: Open or Create the OpenShift Route

If OpenShift already created a Route during Step 1, find it under **Topology → `devops-assistant` → Resources → Routes** (or click the small **↗** arrow on the top-right corner of the circle in Topology).

If you need to create it manually:

1. Go to **Topology** and click **`devops-assistant`**.
2. Open the **Resources** tab → next to **Routes**, click **Create Route**.
3. Configure:
   - **Name:** `devops-assistant`
   - **Service:** `devops-assistant`
   - **Target Port:** `8080 -> 8080 (TCP)`
   - **Security:** check **Secure route**
     - **TLS Termination:** `Edge`
     - **Insecure Traffic:** `Redirect`
4. Click **Create**.

Copy the generated HTTPS **Location** URL (format: `https://devops-assistant-<project>.apps.<cluster>/`).

---

### Step 4: Test the Deployed Agent

1. Open the Route **Location** URL in your browser.
2. The default **Google ADK Web UI** loads.
3. In the top-left agent selector dropdown, choose **`devops_agent`**.
4. Send a test prompt:
   - *"What is a Pod in Kubernetes?"*
   - *"Explain the difference between a Deployment and a Route in OpenShift."*
   - *"Give me 3 basic Linux commands to inspect disk usage."*
5. Confirm you receive a formatted response from **DevOps Assistant**.

---

### Step 5: Check Build & Pod Logs (Useful During Live Demo)

- **Build logs** *(shows S2I cloning GitHub & installing `google-adk`)*:
  **Topology → `devops-assistant` → Resources → Builds → View logs**
- **Pod logs** *(shows `adk web` starting on `0.0.0.0:8080` and incoming HTTP requests)*:
  **Topology → `devops-assistant` → Resources → Pods → click pod name → Logs**
- **Pod events** *(useful if a pod is stuck in Pending/CrashLoopBackOff)*:
  **Topology → `devops-assistant` → Resources → Pods → click pod name → Events**

---

### Step 6: Redeploy After Updating Source Code

1. Edit `devops_agent/agent.py` (for example, update the `instruction` text).
2. Commit and push the change to the `main` branch on GitHub:
   ```bash
   git add devops_agent/agent.py
   git commit -m "Update DevOps Assistant instructions"
   git push
   ```
3. In the OpenShift **Developer** perspective:
   - Go to **Topology** → click **`devops-assistant`**.
   - In the **Resources** tab under **Builds**, click **Start build**.
4. Wait for the build to complete and the new pod to turn **dark blue**.
5. Refresh the Route URL in your browser to see the updated agent.

> **Optional Automation:** To rebuild automatically on every `git push`, open the **BuildConfig → Details** tab, copy the **GitHub Webhook URL**, and add it in GitHub under **Settings → Webhooks**.

---

## Troubleshooting

| Symptom | Likely Cause | Fix |
| --- | --- | --- |
| Build succeeds but pod exits immediately | Builder image did not auto-detect `app.sh` | Open **Deployment → Environment** and add `APP_SCRIPT` = `app.sh`, then **Save** |
| ADK Web UI loads but replies fail with auth/API error | `GOOGLE_API_KEY` Secret not attached or wrong key name | Confirm `gemini-api-secret` has exact key `GOOGLE_API_KEY` and is added under **Environment from** in the Deployment |
| Route shows `Application is not available` | Pod still starting, failed, or wrong port | Wait for pod ring to turn **dark blue**, inspect **Pod → Logs**, and verify Route **Target Port** is `8080` |
| `devops_agent` missing from UI dropdown | Wrong Git branch or nested folder | Confirm BuildConfig pulls `main` and `devops_agent/`, `app.sh`, `requirements.txt` are at the repo root |
| Changes pushed to GitHub don't appear | New S2I build hasn't been triggered | Click **Start build** under **Topology → `devops-assistant` → Resources → Builds** |
