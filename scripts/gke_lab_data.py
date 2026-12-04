"""Mode 3 (GKE Lab) dataset — Step-by-step GKE 1.37+ deployment, hands-on examples & troubleshooting."""

BLOB = "https://github.com/google/ax/blob/main/"
SUBSTRATE_URL = "https://github.com/agent-substrate/substrate"

STEPS = [
    {
        "id": "step-0",
        "num": "0",
        "navTitle": "Prerequisites & Env",
        "duration": "~2 min",
        "kicker": "Step 0 · Lab Setup",
        "title": "Prerequisites, Shell Variables & GCP APIs",
        "wireLesson": "overview",
        "wireLabel": "Wire Studio: What is AX?",
        "deepDive": "control-plane",
        "deepDiveLabel": "Code Deep Dive: Control Plane",
        "lead": (
            "Run every command block in the same Bash shell so your environment variables stay populated. "
            "We target a GKE 1.37+ cluster with Dataplane V2 (NetworkPolicy enforcement), GKE Managed "
            "OpenTelemetry, and Google Cloud Managed Service for Prometheus (GMP) enabled from day one."
        ),
        "blocks": [
            {
                "type": "callout",
                "tone": "info",
                "title": "What You'll Build in This Lab",
                "body": (
                    "1. A GKE 1.37+ cluster (`c3-standard-4`, Workload Identity, Dataplane V2, Managed OTel + GMP) + GCS snapshot bucket.\n"
                    "2. **Agent Substrate `v1.0.0`** with `k8s-credential-provider` and a gVisor `WorkerPool`.\n"
                    "3. Latest **Google AX** (`v0.4.0-rc.2` via `ax install`, plus instructions for building unreleased `main`).\n"
                    "4. Three progressive examples: minimal Task, pre-warmed Workspace + plain `python:3.12-slim`, and zero-secret Gemini `Gateway`.\n"
                    "5. **Observe & troubleshoot**: wire OTLP to GKE Managed OTel, scrape GMP `:9090/metrics`, trace `ax --trace` in Cloud Trace, and correlate Cloud Logging on `trace_id` & `ate.actor.uid`."
                ),
            },
            {
                "type": "callout",
                "tone": "warn",
                "title": "Required IAM & Kubernetes RBAC (`docs/installation.md` #827)",
                "body": (
                    "`ax install` creates a `ClusterRole` and `ClusterRoleBinding` for `ax-server` and patches "
                    "deployments/ConfigMaps in `ate-system`, so your user needs Kubernetes **`cluster-admin`** "
                    "(on GKE, **`roles/container.admin`**). For day-to-day CLI use, callers need read access to "
                    "pods/services/logs, `pods/portforward` in `ax-system` and `ate-system`, `list` on "
                    "`ClusterTrustBundles`, and CRUD on `PodCertificateRequests` in `ax-system`."
                ),
            },
            {
                "type": "code",
                "title": "Export Lab Variables & Enable Required GCP APIs",
                "lang": "bash",
                "code": r"""# Required local tools: gcloud (beta), kubectl, go, curl, git, openssl
export PROJECT_ID="$(gcloud config get-value project)"
export REGION="us-central1"
export ZONE="us-central1-a"
export CLUSTER_NAME="ax-lab"
export SNAPSHOT_BUCKET="${PROJECT_ID}-ax-snapshots"

gcloud services enable \
  container.googleapis.com \
  monitoring.googleapis.com \
  logging.googleapis.com \
  cloudtrace.googleapis.com \
  storage.googleapis.com \
  --project="${PROJECT_ID}" """,
            },
        ],
    },
    {
        "id": "step-1",
        "num": "1",
        "navTitle": "Create GKE 1.37+ Cluster",
        "duration": "~8 min",
        "kicker": "Step 1 · Cluster & Storage",
        "title": "Provision a GKE 1.37+ Cluster with Managed OTel & GMP",
        "wireLesson": "guardrails",
        "wireLabel": "Wire Studio: Security & Guardrails",
        "deepDive": "control-plane",
        "deepDiveLabel": "Code Deep Dive: Control Plane",
        "lead": (
            "Agent Substrate `v1.0.0` and AX `ax ssh` require Kubernetes 1.36+ (`ClusterTrustBundle`, "
            "`PodCertificateRequest` with `stubPKCS10Request`), Linux kernel >= 6.8 (OverlayFS `lowerdir+`), "
            "and a CNI enforcing `NetworkPolicy` (GKE Dataplane V2)."
        ),
        "blocks": [
            {
                "type": "callout",
                "tone": "warn",
                "title": "Avoid e2-* Machine Types for Substrate WorkerPools",
                "body": (
                    "Use a fixed CPU architecture family like **`c3-standard-4`** or **`n2-standard-4`** rather than "
                    "`e2-*`. `e2` instances run on heterogeneous underlying CPU platforms across nodes, which can "
                    "cause gVisor checkpoint/restore incompatibilities when an actor suspends on one node and "
                    "resumes on another."
                ),
            },
            {
                "type": "code",
                "title": "Create GKE 1.37+ Cluster (Dataplane V2 + Workload Identity + GMP + Managed OTel)",
                "lang": "bash",
                "code": r"""gcloud beta container clusters create "${CLUSTER_NAME}" \
  --project="${PROJECT_ID}" \
  --zone="${ZONE}" \
  --release-channel=rapid \
  --cluster-version=1.37 \
  --machine-type=c3-standard-4 \
  --disk-type=pd-balanced \
  --disk-size=100 \
  --num-nodes=3 \
  --enable-dataplane-v2 \
  --workload-pool="${PROJECT_ID}.svc.id.goog" \
  --logging=SYSTEM,WORKLOAD \
  --monitoring=SYSTEM,POD,DEPLOYMENT \
  --enable-managed-prometheus \
  --managed-otel-scope=COLLECTION_AND_INSTRUMENTATION_COMPONENTS

gcloud container clusters get-credentials "${CLUSTER_NAME}" \
  --zone="${ZONE}" --project="${PROJECT_ID}"

export GKE_CTX="$(kubectl config current-context)"
echo "Active context: ${GKE_CTX}" """,
            },
            {
                "type": "code",
                "title": "Create GCS Snapshot Bucket & Verify Cluster Prerequisites",
                "lang": "bash",
                "code": r"""# Create durable storage bucket for Workspace & Task actor snapshots
gcloud storage buckets create "gs://${SNAPSHOT_BUCKET}" \
  --project="${PROJECT_ID}" \
  --location="${REGION}" \
  --uniform-bucket-level-access

# Verify Kubernetes >= 1.36 PodCertificateRequest & ClusterTrustBundle APIs exist
kubectl api-resources --api-group=certificates.k8s.io

# Verify GKE Managed OpenTelemetry collector is running
kubectl -n gke-managed-otel get pods,svc""",
            },
        ],
    },
    {
        "id": "step-2",
        "num": "2",
        "navTitle": "Install Substrate v1.0.0",
        "duration": "~5 min",
        "kicker": "Step 2 · Agent Substrate & WorkerPool",
        "title": "Deploy Agent Substrate v1.0.0 & gVisor WorkerPool",
        "wireLesson": "split-state",
        "wireLabel": "Wire Studio: Why Not CRDs?",
        "deepDive": "task-api",
        "deepDiveLabel": "Code Deep Dive: Task API",
        "lead": (
            "AX `ff9cf28` pins `go.ate.dev/substrate v1.0.0`. Deploy Substrate into `ate-system` with the "
            "Kubernetes Secrets credential provider enabled (`k8s.io`) and your GCS bucket as the cluster-wide "
            "snapshot store, then create a gVisor `WorkerPool` so tasks have workers to schedule onto."
        ),
        "blocks": [
            {
                "type": "code",
                "title": "Deploy Agent Substrate v1.0.0 with k8s.io Credential Provider & GCS Snapshots",
                "lang": "bash",
                "code": r"""git clone --depth 1 --branch v1.0.0 https://github.com/agent-substrate/substrate.git /tmp/substrate-v1
cd /tmp/substrate-v1

# Create the dedicated snapshot-transfer GSA required by ate-setup on GKE
export TRANSFER_GSA="ate-snapshot-transfer"
export TRANSFER_GSA_EMAIL="${TRANSFER_GSA}@${PROJECT_ID}.iam.gserviceaccount.com"
gcloud iam service-accounts create "${TRANSFER_GSA}" --project="${PROJECT_ID}" \
  --display-name="Agent Substrate snapshot transfer" || true

# Grant the transfer GSA and ate-api-server WI principal access to the snapshot bucket
export PROJECT_NUM="$(gcloud projects describe "${PROJECT_ID}" --format='value(projectNumber)')"
export ATE_API_WI="principal://iam.googleapis.com/projects/${PROJECT_NUM}/locations/global/workloadIdentityPools/${PROJECT_ID}.svc.id.goog/subject/ns/ate-system/sa/ate-api-server"
for member in "serviceAccount:${TRANSFER_GSA_EMAIL}" "${ATE_API_WI}"; do
  gcloud storage buckets add-iam-policy-binding "gs://${SNAPSHOT_BUCKET}" \
    --member="${member}" --role="roles/storage.objectAdmin"
  gcloud storage buckets add-iam-policy-binding "gs://${SNAPSHOT_BUCKET}" \
    --member="${member}" --role="roles/storage.bucketViewer"
done

# Allow ate-api-server (via GKE Workload Identity) to impersonate the transfer GSA
gcloud iam service-accounts add-iam-policy-binding "${TRANSFER_GSA_EMAIL}" \
  --project="${PROJECT_ID}" \
  --member="${ATE_API_WI}" \
  --role="roles/iam.serviceAccountTokenCreator"

# Use --image-repo/--image-tag to install pre-built v1.0.0 images (skips ko/docker builds)
# and --sandbox-classes=gvisor to skip staging microVM assets in <bucket>-assets.
go run ./cmd/ate-setup deploy ate-system \
  --gcp-project-id="${PROJECT_ID}" \
  --image-repo="ghcr.io/agent-substrate/substrate" \
  --image-tag="v1.0.0" \
  --sandbox-classes="gvisor" \
  --credential-provider='{"name":"k8s.io"}' \
  --snapshot-location="gs://${SNAPSHOT_BUCKET}/snapshots" \
  --snapshot-transfer-gsa-name="${TRANSFER_GSA}"

# Confirm ate-system control plane, ClusterTrustBundle, and SandboxConfig are healthy
kubectl -n ate-system get pods
kubectl get clustertrustbundles -l podcert.ate.dev/canarying=live
kubectl get sandboxconfigs -A""",
            },
            {
                "type": "code",
                "title": "Apply gVisor WorkerPool (examples/workerpool.yaml)",
                "file": "examples/workerpool.yaml",
                "url": BLOB + "examples/workerpool.yaml",
                "lang": "yaml",
                "code": r"""apiVersion: ate.dev/v1
kind: WorkerPool
metadata:
  name: ax-pool
  namespace: default
spec:
  replicas: 2
  workerImage: ghcr.io/agent-substrate/substrate/ateworker-gvisor:v1.0.0@sha256:f8987236c6256f58c4b2625e543b43f4ae4bdded6ee6821c03d966effb7c0f17
  sandboxClasses:
    - name: gvisor
  template:
    resources:
      requests:
        cpu: "250m"
        memory: "1Gi"
      limits:
        cpu: "1"
        memory: "1Gi" """,
            },
            {
                "type": "code",
                "title": "Create the WorkerPool & Wait Until READY",
                "lang": "bash",
                "code": r"""kubectl apply -f https://raw.githubusercontent.com/google/ax/main/examples/workerpool.yaml
kubectl get workerpools -A -w   # wait until READY shows 2/2, then Ctrl-C""",
            },
        ],
    },
    {
        "id": "step-3",
        "num": "3",
        "navTitle": "Install CLI & Deploy AX",
        "duration": "~3 min",
        "kicker": "Step 3 · Control Plane Deployment",
        "title": "Install the ax CLI & Run `ax install` on GKE",
        "wireLesson": "tunnels",
        "wireLabel": "Wire Studio: Context Auto-Tunnels",
        "deepDive": "control-plane",
        "deepDiveLabel": "Code Deep Dive: Control Plane",
        "lead": (
            "`ax install` automates every piece of Substrate/AX glue that previously required manual patches: "
            "namespace labeling, `ate-api-server` bootstrap owners, `atenet-router` SPIFFE allowlisting, "
            "`k8s-credential-provider` namespace policy, PostgreSQL Secret/StatefulSet, and `ax-server`."
        ),
        "blocks": [
            {
                "type": "code",
                "title": "Install ax CLI (v0.4.0-rc.2) & Deploy AX to GKE",
                "lang": "bash",
                "code": r"""# 1. Install the ax CLI binary to ~/.ax/bin (verifies SHA-256 checksum automatically)
curl -fsSL https://raw.githubusercontent.com/google/ax/main/install.sh | AX_VERSION=v0.4.0-rc.2 sh
export PATH="${HOME}/.ax/bin:${PATH}"
ax version

# 2. Point ax at your GKE context and install AX into ax-system
ax ctx "${GKE_CTX}"
ax install

# 3. Verify ax-postgres, ax-server, and NetworkPolicy are healthy
kubectl -n ax-system get pods,svc,networkpolicy
ax get tasks   # auto-starts background tunnel to svc/ax-server:8080""",
            },
            {
                "type": "table",
                "title": "What `ax install` Automates Under the Hood (internal/install/axdeploy)",
                "headers": ["Step", "Target Resource", "Exact Configuration Applied"],
                "rows": [
                    ["1. API Ingress Label", "Namespace/ax-system", "Labels ate.dev/api-access=true so Substrate NetworkPolicy allows ax-server"],
                    ["2. Substrate Authz", "ate-system/deploy/ate-api-server", "Appends system:serviceaccount:ax-system:ax-server to --authz-bootstrap-owners"],
                    ["3. Router mTLS", "ate-system/deploy/atenet-router", "Appends spiffe://cluster.local/ns/ax-system/sa/ax-server to --ingress-allowed-spiffe-ids"],
                    ["4. Secret Policy", "ate-system/cm/k8s-credential-provider-namespace-policy", "Grants atespace 'default' access to ax-system & default Secrets labeled ax.io/credential=true"],
                    ["5. Database", "ax-system/statefulset/ax-postgres", "Generates 24-byte Secret/ax-postgres (WITHOUT ax.io/credential=true!) + 10Gi PVC"],
                    ["6. Control Plane", "ax-system/deploy/ax-server", "Pins AX_SERVER_IMAGE & AX_RUNNER_VOLUME_IMAGE by @sha256 + applies sandbox-blocking NetworkPolicy"],
                ],
            },
            {
                "type": "callout",
                "tone": "tip",
                "title": "Deploying Cutting-Edge `main` (Past v0.4.0-rc.2, e.g. Hero Demo `$AX_WORKSPACE`)",
                "body": (
                    "If you want the newest `main` features (such as `$AX_WORKSPACE` in the hero demo manifests or "
                    "the latest `ax-runner-volume`), build and push from a `google/ax` clone into Artifact Registry, "
                    "then pass the digests to `ax install`:\n"
                    "`export AX_IMAGE_REPO=\"us-central1-docker.pkg.dev/${PROJECT_ID}/ax\"`\n"
                    "`make images IMAGE_ARCH=amd64 AX_IMAGE_REPO=\"$AX_IMAGE_REPO\"`\n"
                    "`./bin/ax install --server-image \"$AX_IMAGE_REPO/ax-server@$(cat bin/ax-server.digest)\" "
                    "--runner-volume-image \"$AX_IMAGE_REPO/ax-runner-volume@$(cat bin/ax-runner-volume.digest)\"`\n"
                    "*(Upgrading an existing pre-RLock Postgres volume? Scale `deploy/ax-server` to `0` first so "
                    "old pods don't race the `locks` primary-key upgrade in `schema.sql`.)*"
                ),
            },
        ],
    },
    {
        "id": "step-4",
        "num": "4",
        "navTitle": "Try Real Examples",
        "duration": "~10 min",
        "kicker": "Step 4 · Hands-On Workloads",
        "title": "Run 3 Real Examples: Minimal Task, Warm Workspace & Zero-Secret Gateway",
        "wireLesson": "prewarm",
        "wireLabel": "Wire Studio: Workspace Pre-Warming",
        "deepDive": "workspace-api",
        "deepDiveLabel": "Code Deep Dive: Workspace API",
        "lead": (
            "Exercise every core AX primitive on your live GKE cluster: start with `examples/simple.yaml`, "
            "pre-warm a shared Workspace and run a plain `python:3.12-slim` image via `ax-runner-volume`, "
            "then run a zero-secret Gemini agent behind an `atenet-egress` Gateway."
        ),
        "blocks": [
            {
                "type": "text",
                "heading": "Example 1 — Minimal Task & Suspend/Resume Persistence",
                "body": (
                    "`ax apply -f` supports direct GitHub raw URLs. Notice how the task starts `Suspended` "
                    "(0 compute), gains a live `Actor UID` on `describe`, lets you shell in via `ax ssh`, and "
                    "restarts the command on the saved rootfs and `/workspace` after `ax suspend` → `ax resume` "
                    "(keeping `/workspace/proof.txt` intact)."
                ),
            },
            {
                "type": "code",
                "title": "Apply, Resume, SSH & Checkpoint examples/simple.yaml",
                "lang": "bash",
                "code": r"""# Apply directly from github.com/google/ax main
ax apply -f https://raw.githubusercontent.com/google/ax/main/examples/simple.yaml

# Newly created tasks start Suspended (0 CPU / 0 RAM)
ax get tasks
ax describe task simple-task

# Resume schedules a gVisor worker & pushes Task YAML over atenet-router mTLS
ax resume task simple-task

# Capture the live Substrate Actor UID for telemetry correlation in Step 5!
export ACTOR_UID="$(ax describe task simple-task | awk '/^Actor UID:/ {print $3}')"
echo "Actor UID: ${ACTOR_UID}"

# Shell in via ephemeral PodCertificateRequest mTLS and write state to /workspace
ax ssh simple-task -- sh -c 'echo "hello from GKE" > /workspace/proof.txt && id && ls -la /opt/ax'

# Suspend (checkpoints to GCS, releases worker) → Resume → verify state survived!
ax suspend task simple-task
ax resume task simple-task
ax ssh simple-task -- cat /workspace/proof.txt""",
            },
            {
                "type": "callout",
                "tone": "warn",
                "title": "Hero Demo Manifests Require Runner Volume Newer Than v0.4.0-rc.2 (`$AX_WORKSPACE`)",
                "body": (
                    "Examples 2 and 3 below use `hack/hero-demo/*.yaml` from `main`, which reference "
                    "`${AX_WORKSPACE:?}` (added in PR #786, after `v0.4.0-rc.2`). Deploy the `main` runner volume "
                    "image using the Step 3 tip (`--runner-volume-image`), or download those YAML files locally and "
                    "replace `$AX_WORKSPACE` with `/workspace` if you installed `v0.4.0-rc.2`."
                ),
            },
            {
                "type": "text",
                "heading": "Example 2 — Pre-Warmed Workspace & Plain `python:3.12-slim` Image",
                "body": (
                    "Apply `hack/hero-demo/workspace.yaml` to watch `ax-server` spin up an ephemeral "
                    "`ax-ws-setup-*` actor, run `spec.setup.commands`, and mint a snapshot Tag `ws-...-r1`. "
                    "Then run `task-custom.yaml`, which uses an unmodified upstream **`python:3.12-slim`** image — "
                    "`ax-runner` is mounted automatically at `/opt/ax` from `ax-runner-volume`."
                ),
            },
            {
                "type": "code",
                "title": "Pre-Warm Workspace & Run Plain Python Image",
                "lang": "bash",
                "code": r"""# Watch setup actor provisioning in a second terminal if desired:
#   kubectl -n ax-system logs deploy/ax-server -f | grep -E 'setup|snapshot|tag'

ax apply -f https://raw.githubusercontent.com/google/ax/main/hack/hero-demo/workspace.yaml
ax describe workspace hero-demo-ws
# Look for: Phase: Ready · SnapshotReady: Snapshot tag ws-<uid>-<tpl>-r1 ready

# Run a task with a completely plain python:3.12-slim image (zero AX binaries baked in!)
ax apply -f https://raw.githubusercontent.com/google/ax/main/hack/hero-demo/task-custom.yaml
ax resume task hero-demo-custom-task
sleep 5
ax suspend task hero-demo-custom-task
ax resume task hero-demo-custom-task
ax ssh hero-demo-custom-task -- cat /workspace/.ax/output""",
            },
            {
                "type": "text",
                "heading": "Example 3 — Zero-Secret Egress Gateway (Gemini API)",
                "body": (
                    "Store your Gemini API key in an `ax-system` Secret labeled `ax.io/credential=true`. "
                    "The sandbox only receives `GEMINI_API_KEY=placeholder`; `atenet-egress` intercepts HTTPS to "
                    "`generativelanguage.googleapis.com` and swaps in the real `x-goog-api-key` outside gVisor."
                ),
            },
            {
                "type": "code",
                "title": "Create Credential Secret, Apply Gateway & Verify Allowlist Enforcement",
                "lang": "bash",
                "code": r"""# 1. Create the Secret with the required ax.io/credential=true label
kubectl -n ax-system create secret generic hero-demo-gemini \
  --from-literal=api-key="${GEMINI_API_KEY:?set GEMINI_API_KEY first}"
kubectl -n ax-system label secret hero-demo-gemini ax.io/credential=true

# 2. Apply Gateway & Antigravity starter task (starts warm from hero-demo-ws snapshot!)
ax apply -f https://raw.githubusercontent.com/google/ax/main/hack/hero-demo/gateway.yaml
ax apply -f https://raw.githubusercontent.com/google/ax/main/hack/hero-demo/task-starter.yaml
ax resume task hero-demo-starter-task

# 3. Verify zero-secret boundary & egress default-deny inside the sandbox
ax ssh hero-demo-starter-task -- sh -c 'echo "Env key is only: $GEMINI_API_KEY"'
ax ssh hero-demo-starter-task -- curl -sS --max-time 5 https://example.com || echo "Blocked as expected!"

# Bonus: Promote a task developed locally (`ax local start`) straight to this GKE cluster:
#   ax --context ax-local promote task hero-demo-starter-task --to "${GKE_CTX}" --replace --suspend-source""",
            },
        ],
    },
    {
        "id": "step-5",
        "num": "5",
        "navTitle": "Observe & Troubleshoot",
        "duration": "~12 min",
        "kicker": "Step 5 · Observability & Troubleshooting",
        "title": "Capture Traces, Metrics, Logs & Actor Insights on GKE",
        "wireLesson": "telemetry",
        "wireLabel": "Wire Studio: OTel & ax --trace",
        "deepDive": "telemetry-observability",
        "deepDiveLabel": "Code Deep Dive: Telemetry",
        "lead": (
            "Wire `ax-server` (and Substrate) into GKE Managed OpenTelemetry and GMP, run `ax --trace` to "
            "capture an end-to-end distributed trace waterfall in Cloud Trace, run PromQL queries across AX "
            "and Substrate WorkerPools, and correlate Cloud Logging entries by `trace_id` and `ate.actor.uid`."
        ),
        "blocks": [
            {
                "type": "text",
                "heading": "5.1 Wire ax-server to GKE Managed OpenTelemetry",
                "body": (
                    "`deploy/ax-server.yaml` ships with OTLP export off (`OTEL_TRACES_EXPORTER: none`, "
                    "`OTEL_METRICS_EXPORTER: prometheus`) so clusters without a collector never log export errors. "
                    "Patch `ConfigMap/ax-otel-config` to point at GKE Managed OTel (`:4317`) and restart `ax-server`. "
                    "*(Tip: point `ate-system/ate-otel-config` at the exact same endpoint so AX and Substrate spans "
                    "land in the same Cloud Trace project!)*"
                ),
            },
            {
                "type": "code",
                "title": "Enable OTLP Export to GKE Managed OpenTelemetry Collector",
                "lang": "bash",
                "code": r"""kubectl -n ax-system apply -f - <<'EOF'
apiVersion: v1
kind: ConfigMap
metadata:
  name: ax-otel-config
  namespace: ax-system
data:
  OTEL_EXPORTER_OTLP_ENDPOINT: "http://opentelemetry-collector.gke-managed-otel.svc.cluster.local:4317"
  OTEL_LOGS_EXPORTER: "otlp,console"
  OTEL_TRACES_SAMPLER: "parentbased_traceidratio"
  OTEL_TRACES_SAMPLER_ARG: "0.1"
EOF

kubectl -n ax-system rollout restart deployment/ax-server
kubectl -n ax-system rollout status deployment/ax-server --timeout=120s

# Confirm telemetry initialization in JSON logs (export=true for tracing & metrics):
kubectl -n ax-system logs deployment/ax-server --tail=20 | grep -E 'tracing|metrics|OTLP'""",
            },
            {
                "type": "text",
                "heading": "5.2 Scrape `:9090/metrics` with GKE Managed Prometheus (`PodMonitoring`)",
                "body": (
                    "Even if you push OTLP metrics, scraping `:9090/metrics` via GMP `PodMonitoring` also collects "
                    "Go runtime and process metrics (`go_*`, `process_*`) which `ax-server` deliberately exposes "
                    "only on `/metrics`."
                ),
            },
            {
                "type": "code",
                "title": "Apply GMP PodMonitoring & Inspect Raw Prometheus Metrics",
                "lang": "yaml",
                "code": r"""apiVersion: monitoring.googleapis.com/v1
kind: PodMonitoring
metadata:
  name: ax-server
  namespace: ax-system
spec:
  selector:
    matchLabels:
      app.kubernetes.io/name: ax-server
  endpoints:
    - port: metrics       # port 9090 on ax-server container
      path: /metrics
      interval: 30s""",
            },
            {
                "type": "code",
                "title": "Apply PodMonitoring & Quick Local Scrape Check",
                "lang": "bash",
                "code": r"""# Save the YAML above as podmonitoring.yaml and apply:
kubectl apply -f podmonitoring.yaml

# Optional instant sanity check of live histograms on :9090/metrics:
kubectl -n ax-system port-forward svc/ax-server 9090:9090 >/tmp/ax-metrics-pf.log 2>&1 &
PF_PID=$!
sleep 2
curl -s http://127.0.0.1:9090/metrics | grep -E '^(rpc_server_call_duration|rpc_client_call_duration|go_goroutines)' | head -n 20
kill "${PF_PID}" """,
            },
            {
                "type": "text",
                "heading": "5.3 Capture an End-to-End Distributed Trace with `ax --trace`",
                "body": (
                    "Passing `--trace` creates an `AlwaysSample` root span in the CLI, prints the 32-hex `Trace ID` "
                    "to stderr, and propagates `traceparent` through `ax-server` into `ate-api-server` and `atelet`. "
                    "If you also port-forward the GKE OTel Collector to `127.0.0.1:4317` and set "
                    "`OTEL_EXPORTER_OTLP_ENDPOINT`, even the local CLI root span (`ax resume` + tunnel resolution) "
                    "appears at the top of the Cloud Trace waterfall!"
                ),
            },
            {
                "type": "code",
                "title": "Trace Suspend + Resume End-to-End Across CLI → ax-server → Substrate",
                "lang": "bash",
                "code": r"""# Optional: forward GKE Managed OTel collector so CLI root spans export too
kubectl -n gke-managed-otel port-forward svc/opentelemetry-collector 4317:4317 >/tmp/otel-pf.log 2>&1 &
OTEL_PF_PID=$!
sleep 2

export OTEL_EXPORTER_OTLP_ENDPOINT="http://127.0.0.1:4317"
ax --trace suspend task simple-task
ax --trace resume task simple-task
# stderr prints:  Trace ID: 4bf92f3577b34da6a3ce929d0e0e4736

kill "${OTEL_PF_PID}"
# Open Cloud Trace Explorer → filter by Trace ID to inspect:
#   ax resume -> resolve ax-server address -> AX/ResumeTask -> Substrate/ResumeActor -> atelet restore""",
            },
            {
                "type": "text",
                "heading": "5.4 Ready-to-Run PromQL Queries (Cloud Monitoring Metrics Explorer)",
                "body": (
                    "Run these PromQL queries in **Google Cloud Monitoring → Metrics Explorer** (PromQL mode) to "
                    "pinpoint whether slow resumes come from `ax-server`, Substrate actor lifecycle, snapshot "
                    "restores, or an exhausted `WorkerPool`. Notice the **`avg`-then-`sum`** aggregation on "
                    "`ate.workerpool.workers`: every `ate-api-server` replica reports the cluster-wide pool gauge, "
                    "so naive `sum()` would double-count!"
                ),
            },
            {
                "type": "code",
                "title": "PromQL Queries for AX APIs & Agent Substrate Health",
                "lang": "promql",
                "code": r"""# 1. AX Server RPC P95 Latency by method (custom buckets up to 60s around 15s readiness timeout)
histogram_quantile(
  0.95,
  sum by (le, rpc_method) (
    rate(rpc_server_call_duration_seconds_bucket{namespace="ax-system"}[5m])
  )
)

# 2. AX -> Substrate Client RPC Error Rate (peer IPs already stripped by rpcDurationViews)
sum by (rpc_method, rpc_response_status_code) (
  rate(rpc_client_call_duration_seconds_count{namespace="ax-system", rpc_response_status_code!="OK"}[5m])
)

# Note (GMP <= GKE 1.37): if Cloud Monitoring rejects dotted OTel label names inside
# `by (...)`, copy them first with label_replace (e.g. "ate.worker.state" -> ate_worker_state).
# 3. Substrate WorkerPool Worker States (avg across ate-api-server replicas FIRST, then sum!)
sum by ("ate.workerpool.namespace", "ate.workerpool.name", "ate.worker.state") (
  avg by ("ate.workerpool.namespace", "ate.workerpool.name", "ate.worker.state", "ate.sandbox.class") (
    {"ate.workerpool.workers"}
  )
)

# 4. Substrate Actor Lifecycle P95 Latency (Create / Resume / Suspend / Revert)
histogram_quantile(
  0.95,
  sum by (le, "ate.actor.operation.name") (
    rate({"ate.actor.lifecycle.operation.duration_bucket"}[5m])
  )
)

# 5. atenet-router Auto-Resume (Wake-on-Request) Rate by Outcome
sum by ("ate.router.outcome") (
  rate({"atenet.router.route.duration_count", "ate.router.resume"="triggered"}[5m])
)""",
            },
            {
                "type": "text",
                "heading": "5.5 Cloud Logging Joins (`trace_id` & `ate.actor.uid`) & Live Actor Logs",
                "body": (
                    "Use `trace_id` to pull every `ax-server` and `ate-system` log line for a single CLI command, "
                    "or use `Actor UID` (`ate.actor.uid`) to follow a task across worker reschedules and crashes."
                ),
            },
            {
                "type": "code",
                "title": "Cloud Logging Filters + Live Actor Logs (kubectl ate logs)",
                "lang": "bash",
                "code": r"""# 1. Cloud Logging: all ax-system + ate-system JSON logs for one `ax --trace` run
gcloud logging read \
  'resource.type="k8s_container"
   AND (resource.labels.namespace_name="ax-system" OR resource.labels.namespace_name="ate-system")
   AND jsonPayload.trace_id="<PASTE_TRACE_ID>"' \
  --limit=50 --format="table(timestamp,resource.labels.container_name,jsonPayload.msg,jsonPayload.error)"

# 2. Cloud Logging: follow one Task across worker migrations & crashes by Actor UID
gcloud logging read \
  'resource.type="k8s_container"
   AND (jsonPayload."ate.actor.uid"="'"${ACTOR_UID}"'" OR labels."ate.actor.uid"="'"${ACTOR_UID}"'")' \
  --limit=50

# 3. Live actor logs today via Substrate CLI (guest stdout/stderr + lifecycle events):
kubectl ate logs actor simple-task -a default -f -c guest
kubectl ate logs actor simple-task -a default --source=lifecycle

# (Coming soon in PRs #614 & #615: `ax logs simple-task -f` directly via AX/StreamTaskLogs!)""",
            },
            {
                "type": "callout",
                "tone": "tip",
                "title": "Optional: Exporting In-Sandbox Agent OTel SDK Spans Through a Gateway",
                "body": (
                    "Because tasks have zero external network access by default, an agent running an OpenTelemetry "
                    "SDK *inside* the sandbox (e.g. GenAI prompt/tool spans) needs an explicit `http` Gateway rule "
                    "allowing `opentelemetry-collector.gke-managed-otel.svc.cluster.local` on ports `[4317, 4318]`. "
                    "Treat in-sandbox telemetry as untrusted application telemetry — keep it strictly separate from "
                    "the trusted control-plane metrics and audit logs emitted by `ax-server` and Substrate."
                ),
            },
        ],
    },
    {
        "id": "step-6",
        "num": "6",
        "navTitle": "Clean Up",
        "duration": "~2 min",
        "kicker": "Step 6 · Teardown",
        "title": "Clean Up Tasks, AX Control Plane & GKE Resources",
        "wireLesson": "delete",
        "wireLabel": "Wire Studio: DeleteTask & Revert",
        "deepDive": "gateway-model-api",
        "deepDiveLabel": "Code Deep Dive: Gateway & Model",
        "lead": (
            "Remember referential integrity (#801): delete Tasks before deleting the Workspaces and Gateways "
            "they bind, then run `ax uninstall` (or tear down the entire GKE lab cluster and GCS bucket)."
        ),
        "blocks": [
            {
                "type": "code",
                "title": "Tear Down Workloads, AX, and GKE Lab Cluster",
                "lang": "bash",
                "code": r"""# 1. Delete tasks first (ax delete takes one name per call; Workspaces & Gateways refuse deletion while bound)
ax delete task simple-task
ax delete task hero-demo-custom-task
ax delete task hero-demo-starter-task
ax delete workspace hero-demo-ws
ax delete gateway hero-demo-gw

# 2. Uninstall AX from the cluster (preserves Postgres PVC by default) & stop local tunnel
ax uninstall
ax tunnel stop "${GKE_CTX}"

# 3. Optional: Delete the entire GKE lab cluster and GCS snapshot bucket
gcloud container clusters delete "${CLUSTER_NAME}" --zone="${ZONE}" --project="${PROJECT_ID}" --quiet
gcloud storage rm -r "gs://${SNAPSHOT_BUCKET}" """,
            },
        ],
    },
]


def build_gke_lab_payload():
    return {
        "spec": "ff9cf28",
        "steps": STEPS,
    }
