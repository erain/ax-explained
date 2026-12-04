"""Mode 1 (Wire Studio) dataset for AX Explained — refreshed to google/ax @ ff9cf28."""

REPO_URL = "https://github.com/google/ax"
BLOB_URL = "https://github.com/google/ax/blob/main/"
SUBSTRATE_URL = "https://github.com/agent-substrate/substrate"
SPEC = "ff9cf28"

ACTORS = {
    "user":     {"label": "Developer", "sub": "writes YAML & runs ax", "icon": "user"},
    "cli":      {"label": "ax CLI", "sub": "cmd/ax · gRPC client", "icon": "host"},
    "server":   {"label": "ax-server", "sub": "gRPC :8080 · /metrics :9090", "icon": "server", "mono": "AX"},
    "postgres": {"label": "PostgreSQL", "sub": "protojson store + S/X locks", "icon": "postgres", "mono": "PG"},
    "ateapi":   {"label": "Substrate API", "sub": "api.ate-system:443", "icon": "ateapi", "mono": "ATE"},
    "router":   {"label": "atenet-router", "sub": "mTLS ingress :443", "icon": "gateway"},
    "egress":   {"label": "atenet-egress", "sub": "HTTPS MITM + cred inject", "icon": "gateway"},
    "runner":   {"label": "ax-runner", "sub": "gVisor sandbox · /opt/ax", "icon": "runner"},
    "agent":    {"label": "Agent Process", "sub": "UID 1000 in /workspace", "icon": "llm"},
    "vol":      {"label": "Runner Volume", "sub": "ax-runner-volume RO /opt/ax", "icon": "tile", "mono": "VOL"},
    "gcs":      {"label": "Snapshot Store", "sub": "GCS / object storage Tags", "icon": "key", "mono": "GCS"},
    "git":      {"label": "Git / API Host", "sub": "github.com / Gemini API", "icon": "tile", "mono": "EXT"},
    "mcp":      {"label": "MCP Server", "sub": "streamable HTTP / stdio", "icon": "tile", "mono": "MCP"},
    "k8s":      {"label": "K8s API / CSR", "sub": "PodCertificateRequest v1", "icon": "tile", "mono": "K8S"},
    "redis":    {"label": "Redis Streams", "sub": "v0.3 task queue", "icon": "tile", "mono": "RDS"},
    "otel":     {"label": "OTel Collector", "sub": "traces, metrics & events", "icon": "tile", "mono": "OTL"},
    "remote":   {"label": "Remote GKE AX", "sub": "target cluster ax-server", "icon": "server", "mono": "GKE"},
}


def at(actor_id, x, y, **extra):
    base = dict(ACTORS[actor_id])
    base["id"] = actor_id
    base["x"] = x
    base["y"] = y
    base.update(extra)
    return base


def zone(kind, label, ids, sub=""):
    return {"kind": kind, "label": label, "sub": sub, "ids": ids}


Z_LOCAL = lambda ids, sub="kubectl ctx": zone("local", "Your machine", ids, sub)
Z_CONTROL = lambda ids, sub="control plane": zone("control", "ax-system", ids, sub)
Z_SUBSTRATE = lambda ids, sub="Substrate v1.0": zone("substrate", "ate-system", ids, sub)
Z_SANDBOX = lambda ids, sub="WorkerPool": zone("sandbox", "gVisor Sandbox", ids, sub)
Z_EXTERNAL = lambda ids, sub="upstream": zone("external", "External", ids, sub)


LESSONS = [
    # ───────────── 1. FOUNDATIONS
    {
        "id": "overview",
        "code": "What is AX?",
        "name": "4 primitives, outside-in push & zero-compute idle",
        "group": "foundations",
        "deepDive": "control-plane",
        "labStep": "step-0",
        "labLabel": "GKE Lab: Prerequisites",
        "summary": (
            "AX (github.com/google/ax) is a declarative orchestrator for running millions of sandboxed "
            "autonomous agents per Kubernetes cluster on top of Agent Substrate v1.0. You declare a "
            "Workspace, Gateway, Model, and Task in YAML. ax-server persists specs in PostgreSQL, "
            "pre-warms Workspace snapshots, mounts /opt/ax/ax-runner into any plain OCI image, pushes "
            "specs outside-in through atenet-router mTLS, and suspends idle sandboxes to zero CPU/RAM."
        ),
        "facts": [
            ["In one line", "kubectl-shaped orchestrator for millions of stateful, sandboxed AI agents"],
            ["4 Primitives", "Workspace (immutable pre-warmed snapshot), Gateway (egress allowlist + secret injection), Model (LLM ref), Task (sandbox)"],
            ["Runner volume", "ax-server mounts digest-pinned ax-runner-volume read-only at /opt/ax — plain images like python:3.12-slim work unmodified"],
            ["Core trust invariant", "Sandboxes are untrusted (#688): NetworkPolicy blocks workers from ax-server; ax-server pushes specs outside-in over atenet-router mTLS"],
            ["Live telemetry", "Built-in OTel traces (ax --trace), Prometheus :9090/metrics, trace-correlated JSON logs, and live status.actorUid"],
            ["Zero-compute idle", "New tasks start Suspended; ax suspend checkpoints rootfs + /workspace and releases 100% of worker CPU/RAM"],
        ],
        "links": [
            ["README.md", BLOB_URL + "README.md"],
            ["DESIGN.md", BLOB_URL + "DESIGN.md"],
            ["docs/concepts.md", BLOB_URL + "docs/concepts.md"],
            ["docs/observability.md", BLOB_URL + "docs/observability.md"],
        ],
        "actors": [
            at("user", 115, 175, sub="you"),
            at("cli", 115, 415, sub="ax apply / resume / --trace"),
            at("server", 390, 195, sub="ax.v1alpha1.AX :8080"),
            at("postgres", 390, 435, sub="tasks, workspaces, gateways"),
            at("ateapi", 665, 175, sub="Substrate Control API"),
            at("router", 665, 425, sub="atenet-router :443 mTLS"),
            at("runner", 895, 295, sub="/opt/ax/ax-runner"),
        ],
        "zones": [
            Z_LOCAL(["user", "cli"], "laptop"),
            Z_CONTROL(["server", "postgres"], "control plane"),
            Z_SUBSTRATE(["ateapi", "router"], "Substrate v1.0"),
            Z_SANDBOX(["runner"], "gVisor worker"),
        ],
        "wires": {
            "cli|server": "gRPC :8080",
            "server|postgres": "pgx SQL",
            "server|ateapi": "mTLS :443",
            "server|router": "mTLS push",
            "router|runner": "h2c :80",
        },
        "steps": [
            {
                "title": "Declare & Apply",
                "desc": "You run ax apply -f examples/simple.yaml. The CLI decodes YAML via strict protojson and calls CreateTask on ax-server.",
                "msgs": [
                    {
                        "from": "user", "to": "cli", "kind": "host", "dt": 0,
                        "method": "ax apply -f",
                        "info": "ax apply -f examples/simple.yaml",
                        "json": {
                            "command": "ax apply -f examples/simple.yaml",
                            "apiVersion": "ax.io/v1alpha1",
                            "kind": "Task",
                            "metadata": {"name": "simple-task", "atespace": "default"},
                        },
                        "notes": [["URL support (#821)", "ax apply accepts local files, stdin (-), or direct HTTPS URLs from GitHub."]],
                    },
                    {
                        "from": "cli", "to": "server", "kind": "req", "dt": 12,
                        "info": "gRPC CreateTask (simple-task)",
                        "json": {
                            "grpc": "ax.v1alpha1.AX/CreateTask",
                            "task": {
                                "metadata": {"name": "simple-task", "atespace": "default"},
                                "spec": {
                                    "profile": {"image": "ghcr.io/google/ax/ax-runner@sha256:0937ebe5…"},
                                    "commands": ["sh", "-c", "echo $ENVIRONMENT"],
                                    "debug": True,
                                },
                            },
                        },
                        "notes": [["Declarative validation", "ax-server validates every request with generated Kubernetes declarative validation rules before locking."]],
                    },
                ],
            },
            {
                "title": "Provision First, Then Store (Suspended)",
                "desc": "ax-server resolves the shared profile template ax-<16hex>, creates and suspends the Actor on Substrate, and only then saves the Task in Postgres under shared RLock guards.",
                "msgs": [
                    {
                        "from": "server", "to": "ateapi", "kind": "sub", "dt": 42,
                        "method": "Substrate/CreateActor",
                        "info": "EnsureActorTemplate(ax-8a4c…) + EnsureActorFromTag + SuspendActor",
                        "json": {
                            "service": "substrate.ateapi.v1.Control",
                            "calls": [
                                "EnsureAtespace(default)",
                                "EnsureActorTemplate(ax-8a4c3e21b9f012d4, mount /opt/ax)",
                                "EnsureActorFromTag(simple-task, sourceTag='')",
                                "SuspendActor(simple-task)",
                            ],
                        },
                        "notes": [["Create-before-store (#761)", "Provisioning Substrate before saving Postgres guarantees a failed create never leaves an orphan Task row."]],
                    },
                    {
                        "from": "server", "to": "postgres", "kind": "sql", "dt": 8,
                        "info": "saveNewTask → INSERT INTO tasks (with uid + sessionId)",
                        "json": {
                            "sql": "INSERT INTO tasks (atespace, name, data, saved_at) VALUES ($1, $2, $3::jsonb, clock_timestamp())",
                            "params": ["default", "simple-task", {"metadata": {"uid": "7d1a…"}, "spec": {"sessionId": "7d1a…"}, "status": {"ateTemplate": {"name": "ax-8a4c3e21b9f012d4"}}}],
                        },
                    },
                    {
                        "from": "server", "to": "cli", "kind": "res", "dt": 10,
                        "info": "task/simple-task created (Suspended)",
                        "json": {
                            "grpc": "ax.v1alpha1.AX/CreateTaskResponse",
                            "status": {
                                "state": "TASK_STATE_SUSPENDED",
                                "actor": "simple-task",
                                "actorUid": "9e42c1a0-3b1d-4e92-a710-21f8b0c4d190",
                            },
                        },
                    },
                ],
            },
            {
                "title": "Resume & Outside-In Push via atenet-router",
                "desc": "You run ax resume task simple-task. Substrate boots /opt/ax/ax-runner on a gVisor worker, and ax-server pushes Task+Workspace YAML over mTLS through atenet-router:443.",
                "msgs": [
                    {
                        "from": "cli", "to": "server", "kind": "req", "dt": 350,
                        "info": "gRPC ResumeTask (simple-task)",
                        "json": {"grpc": "ax.v1alpha1.AX/ResumeTask", "request": {"atespace": "default", "name": "simple-task"}},
                    },
                    {
                        "from": "server", "to": "ateapi", "kind": "sub", "dt": 85,
                        "info": "ResumeActor → gVisor worker booted",
                        "json": {"rpc": "substrate.ateapi.v1.Control/ResumeActor", "actor": "default/simple-task", "state": "ACTOR_STATE_RUNNING"},
                    },
                    {
                        "from": "server", "to": "router", "kind": "http", "dt": 24,
                        "method": "POST /runner/v1alpha1/task",
                        "info": "mTLS POST /runner/v1alpha1/task (ate-target-actor: default/simple-task)",
                        "json": {
                            "request": "POST https://atenet-router.ate-system.svc.cluster.local:443/runner/v1alpha1/task",
                            "headers": {"ate-target-actor": "default/simple-task", "Content-Type": "application/yaml"},
                            "body": "<Task YAML>\\n---\\n<Workspace YAML>",
                        },
                        "notes": [["Zero sandbox creds", "Sandboxes never call ax-server. ax-server authenticates to atenet-router using its projected PodCertificate SVID."]],
                    },
                    {
                        "from": "router", "to": "runner", "kind": "http", "dt": 5,
                        "method": "POST /runner/v1alpha1/task → 202",
                        "info": "202 Accepted → UID 1000 command starts → /readyz 200 OK",
                        "json": {"pushStatus": "202 Accepted", "readyzCheck": "GET /readyz?check=workspace -> 200 OK", "execUid": 1000},
                    },
                    {
                        "from": "server", "to": "cli", "kind": "res", "dt": 12,
                        "method": "AX/ResumeTaskResponse",
                        "info": "task/simple-task resumed (Running · Ready=True)",
                        "json": {
                            "status": {
                                "state": "TASK_STATE_RUNNING",
                                "actor": "simple-task",
                                "actorUid": "9e42c1a0-3b1d-4e92-a710-21f8b0c4d190",
                                "conditions": [
                                    {"type": "WorkspaceReady", "status": "True", "reason": "SetupComplete"},
                                    {"type": "Ready", "status": "True", "reason": "TaskRunning"},
                                ],
                            }
                        },
                    },
                ],
            },
            {
                "title": "Inspect via ax ssh & Suspend to Zero Compute",
                "desc": "Because spec.debug is true, ax ssh opens a PTY over atenet-router mTLS. When done, ax suspend checkpoints the sandbox and frees 100% of worker CPU/RAM.",
                "msgs": [
                    {
                        "from": "cli", "to": "router", "kind": "req", "dt": 420,
                        "info": "ax ssh simple-task -- ls -la /workspace",
                        "json": {"grpc": "ateenv.v1alpha.ProcessService/StartProcess", "headers": {"ate-target-actor": "default/simple-task"}, "command": "/bin/ls", "args": ["-la", "/workspace"]},
                    },
                    {
                        "from": "router", "to": "runner", "kind": "http", "dt": 6,
                        "method": "ProcessService (h2c :80)",
                        "info": "stdout: .ax/ AGENTS.md · exit 0",
                        "json": {"exitCode": 0, "stdout": ".ax/\\nAGENTS.md\\n"},
                    },
                    {
                        "from": "cli", "to": "server", "kind": "req", "dt": 380,
                        "info": "gRPC SuspendTask (simple-task)",
                        "json": {"grpc": "ax.v1alpha1.AX/SuspendTask", "request": {"atespace": "default", "name": "simple-task"}},
                    },
                    {
                        "from": "server", "to": "ateapi", "kind": "sub", "dt": 110,
                        "info": "SuspendActor (SNAPSHOT_FIDELITY_ROOTFS · 0 CPU/RAM)",
                        "json": {"rpc": "substrate.ateapi.v1.Control/SuspendActor", "actor": "default/simple-task", "fidelity": "SNAPSHOT_FIDELITY_ROOTFS", "workerReleased": True},
                    },
                ],
            },
        ],
    },

    {
        "id": "primitives",
        "code": "The 4 Primitives",
        "name": "Workspace, Gateway, Model & Task",
        "group": "foundations",
        "tag": "v1alpha1",
        "deepDive": "gateway-model-api",
        "labStep": "step-4",
        "labLabel": "GKE Lab: Run 3 Examples",
        "summary": (
            "AX defines four declarative ax.io/v1alpha1 resources in separate buf-verified .proto files "
            "(workspace.proto, gateway.proto, model.proto, task.proto). Workspaces and Tasks are immutable "
            "once created; Gateways and Models are mutable policies. Tasks binding no Gateway have zero "
            "external network access, and ax-server blocks deleting any Workspace or Gateway still bound by a Task."
        ),
        "facts": [
            ["Workspace (immutable)", "CreateWorkspace pre-warms spec.setup (git, files, skills, commands) using spec.profile into a Substrate snapshot Tag; also holds dynamic spec.mcp"],
            ["Gateway (mutable)", "CreateGateway / UpdateGateway wrap substrate.ateapi.v1.EgressRule (http, https + replaceHeaders, tlsPassthrough); copied onto the Actor at Task creation"],
            ["Model (mutable)", "UpdateModel binds provider + model + SecretKeyRef (name & key) + optional generation parameters (no Substrate side effects)"],
            ["Task (immutable)", "CreateTask binds optional Workspace & Gateway, sets spec.profile (or inherits Workspace's), commands, goal, config, sessionId, debug"],
            ["Referential integrity (#801)", "DeleteWorkspace and DeleteGateway call findTask() under exclusive lock and return FailedPrecondition if any Task binds them"],
        ],
        "links": [
            ["pkg/apis/v1alpha1/ax.proto", BLOB_URL + "pkg/apis/v1alpha1/ax.proto"],
            ["pkg/apis/v1alpha1/gateway.proto", BLOB_URL + "pkg/apis/v1alpha1/gateway.proto"],
            ["docs/manifests.md", BLOB_URL + "docs/manifests.md"],
        ],
        "actors": [
            at("cli", 135, 295, sub="ax apply (multi-doc YAML)"),
            at("server", 475, 180, sub="ax.v1alpha1.AX + validation"),
            at("postgres", 475, 435, sub="gateways, workspaces, models, tasks"),
            at("ateapi", 825, 295, sub="Tags, Templates, EgressPolicy"),
        ],
        "zones": [
            Z_LOCAL(["cli"], "client-side split"),
            Z_CONTROL(["server", "postgres"], "control plane"),
            Z_SUBSTRATE(["ateapi"], "orchestration"),
        ],
        "wires": {"cli|server": "gRPC :8080", "server|postgres": "pgx SQL", "server|ateapi": "Substrate RPC"},
        "steps": [
            {
                "title": "1. Apply Gateway (Network Egress Policy)",
                "desc": "ax apply submits kind: Gateway first. ax-server validates egress hostnames (rejecting *, IP literals, localhost) and saves the policy in PostgreSQL.",
                "msgs": [
                    {
                        "from": "cli", "to": "server", "kind": "req", "dt": 0,
                        "info": "CreateGateway (hero-demo-gw)",
                        "json": {
                            "grpc": "ax.v1alpha1.AX/CreateGateway",
                            "gateway": {
                                "metadata": {"name": "hero-demo-gw", "atespace": "default"},
                                "spec": {"egress": [{"https": {"hostnames": ["generativelanguage.googleapis.com"], "effects": {"replaceHeaders": [{"header": "x-goog-api-key", "credentialUri": "ate-secret://k8s.io/default/ax-system/hero-demo-gemini/api-key"}]}}}]},
                            },
                        },
                    },
                    {
                        "from": "server", "to": "postgres", "kind": "sql", "dt": 6,
                        "info": "INSERT INTO gateways (default/hero-demo-gw)",
                        "json": {"sql": "INSERT INTO gateways (atespace, name, data, saved_at) VALUES ($1, $2, $3::jsonb, clock_timestamp())"},
                    },
                    {
                        "from": "server", "to": "cli", "kind": "res", "dt": 5,
                        "method": "AX/CreateGatewayResponse",
                        "info": "gateway.ax.io/hero-demo-gw created",
                        "json": {"output": "gateway.ax.io/hero-demo-gw created"},
                    },
                ],
            },
            {
                "title": "2. Apply Immutable Workspace (Pre-Warms Snapshot)",
                "desc": "CreateWorkspace saves Phase=Preparing, spins up a temporary setup actor to run spec.setup, tags the durable snapshot, and transitions to Phase=Ready.",
                "msgs": [
                    {
                        "from": "cli", "to": "server", "kind": "req", "dt": 20,
                        "info": "CreateWorkspace (hero-demo-ws)",
                        "json": {
                            "grpc": "ax.v1alpha1.AX/CreateWorkspace",
                            "workspace": {
                                "metadata": {"name": "hero-demo-ws", "atespace": "default"},
                                "spec": {
                                    "profile": {"image": "ghcr.io/agentexecutor/agy-cli@sha256:d7b489d9…", "resources": {"limits": {"cpu": "2", "memory": "4Gi"}}},
                                    "setup": {"commands": ["git init $AX_WORKSPACE/app", "printf ... > math_utils.py"]},
                                },
                            },
                        },
                        "notes": [["Idempotent immutability", "Re-applying an identical Workspace spec returns unchanged; modifying spec returns FailedPrecondition."]],
                    },
                    {
                        "from": "server", "to": "ateapi", "kind": "sub", "dt": 50,
                        "method": "SetupActor → CreateTag",
                        "info": "setup actor → Suspend(SYNC) → CreateTag(ws-…-r1)",
                        "json": {"tag": "ws-a1b2c3d4e5f60718-9f0e1d2c3b4a5968-r1", "phase": "Ready"},
                    },
                    {
                        "from": "server", "to": "postgres", "kind": "sql", "dt": 6,
                        "info": "UPDATE workspaces SET status = Ready (SnapshotReady=True)",
                        "json": {"phase": "Ready", "conditions": ["SetupComplete=True", "SnapshotReady=True"]},
                    },
                ],
            },
            {
                "title": "3. Apply Model & Task",
                "desc": "UpdateModel upserts lock-free. CreateTask binds hero-demo-ws (inheriting its warm snapshot) and snapshots hero-demo-gw's egress rules onto the new Actor.",
                "msgs": [
                    {
                        "from": "cli", "to": "server", "kind": "req", "dt": 25,
                        "info": "UpdateModel (default-model) + CreateTask (hero-demo-starter-task)",
                        "json": {
                            "model": {"provider": "google", "model": "gemini-3.8-flash", "secretKey": {"name": "gemini-api-secret", "key": "GEMINI_API_KEY"}},
                            "task": {
                                "metadata": {"name": "hero-demo-starter-task"},
                                "spec": {
                                    "workspace": {"name": "hero-demo-ws"},
                                    "gateway": {"name": "hero-demo-gw"},
                                    "goal": {"text": "Add subtract(a, b) and a unit test."},
                                },
                            },
                        },
                        "notes": [["Whole-profile inheritance", "Omitting Task.spec.profile inherits Workspace.spec.profile as a whole unit so the task boots warm from the snapshot Tag."]],
                    },
                    {
                        "from": "server", "to": "ateapi", "kind": "sub", "dt": 38,
                        "method": "EnsureActorFromTag + EgressPolicy",
                        "info": "EnsureActorFromTag(ws-…-r1) + SuspendActor + EnsureActorEgressPolicy",
                        "json": {"sourceTag": "ws-a1b2c3d4e5f60718-9f0e1d2c3b4a5968-r1", "egressPolicy": "default (1 https rule)", "state": "ACTOR_STATE_SUSPENDED"},
                    },
                    {
                        "from": "server", "to": "cli", "kind": "res", "dt": 8,
                        "method": "AX/CreateTaskResponse",
                        "info": "task.ax.io/hero-demo-starter-task created",
                        "json": {"output": "task.ax.io/hero-demo-starter-task created", "state": "Suspended"},
                    },
                ],
            },
        ],
    },

    {
        "id": "split-state",
        "code": "Why Not CRDs?",
        "name": "PostgreSQL + Substrate split-state & actorUid",
        "group": "foundations",
        "tag": "DESIGN.md",
        "deepDive": "task-api",
        "labStep": "step-2",
        "labLabel": "GKE Lab: Deploy Substrate",
        "summary": (
            "Kubernetes etcd struggles past ~10k–100k churned objects. AX splits state cleanly: "
            "PostgreSQL stores only AX-owned spec, metadata, ateTemplate, resolvedArgv, and WorkspaceReady; "
            "while TaskState (aligned 1:1 with Substrate ActorState 1..7), status.actor, status.actorUid, "
            "and the Ready condition are read live from Agent Substrate and overlaid on every GetTask/ListTasks."
        ),
        "facts": [
            ["Stripped by storedStatus()", "status.actor, status.actorUid, status.state (reset to UNSPECIFIED), and status.conditions[Ready] are never stored in Postgres"],
            ["Kept in Postgres", "metadata (uid, createTime, deleteTime), spec, status.ateTemplate, status.resolvedArgv, status.conditions[WorkspaceReady]"],
            ["1:1 TaskState (#731)", "TASK_STATE_RESUMING(1)..REVERTING(7) match Substrate ActorState numbers identically; 8..199 reserved for Substrate"],
            ["Live actorUid (#556)", "Read directly from Substrate actor.metadata.uid so operators can join AX tasks with Substrate logs/events (ate.actor.uid)"],
            ["O(1) ListTasks overlay", "listTasks() groups page items by atespace and executes exactly one ListActors RPC per atespace"],
            ["Zero data-plane drift (#756)", "workerIP, phase, result, and attempt were removed from TaskStatus — runtime state never goes stale in Postgres"],
        ],
        "links": [
            ["DESIGN.md", BLOB_URL + "DESIGN.md"],
            ["internal/server/server.go", BLOB_URL + "internal/server/server.go"],
            ["pkg/apis/v1alpha1/task.proto", BLOB_URL + "pkg/apis/v1alpha1/task.proto"],
        ],
        "actors": [
            at("cli", 145, 295, sub="ax get tasks"),
            at("server", 480, 185, sub="storedStatus / applyActor"),
            at("postgres", 480, 430, sub="AX-owned fields only"),
            at("ateapi", 820, 295, sub="live Actor state + UID"),
        ],
        "zones": [
            Z_LOCAL(["cli"], "client"),
            Z_CONTROL(["server", "postgres"], "control plane"),
            Z_SUBSTRATE(["ateapi"], "orchestration"),
        ],
        "wires": {"cli|server": "gRPC", "server|postgres": "storedStatus()", "server|ateapi": "ListActors / GetActor"},
        "steps": [
            {
                "title": "Strip Live Fields Before Write (storedStatus)",
                "desc": "Every saveTask() and updateTask() clones the Task and runs storedStatus(), zeroing actor, actorUid, state, and the Ready condition so Postgres never holds stale runtime truth.",
                "msgs": [
                    {
                        "from": "server", "to": "postgres", "kind": "sql", "dt": 0,
                        "method": "SQL UPSERT (storedStatus)",
                        "info": "saveTask → storedStatus() strips actor, actorUid, state, Ready",
                        "json": {
                            "helper": "storedStatus(st *v1alpha1.TaskStatus)",
                            "keptInPostgres": {
                                "ateTemplate": {"atespace": "default", "name": "ax-8a4c3e21b9f012d4"},
                                "resolvedArgv": ["sh", "-c", "echo $ENVIRONMENT"],
                                "conditions": [{"type": "WorkspaceReady", "status": "True", "reason": "SetupComplete"}],
                            },
                            "strippedBeforeWrite": ["status.actor", "status.actorUid", "status.state", "status.conditions[type=Ready]"],
                        },
                        "notes": [["No reconciliation lag", "Because runtime state isn't cached in Postgres, a worker crash or external deletion shows up immediately on the next ax get tasks."]],
                    }
                ],
            },
            {
                "title": "Query Paginated Task Rows",
                "desc": "ax get tasks triggers ListTasks, fetching size+1 rows from PostgreSQL ordered by saved_at DESC (offset-based base64 page token) to detect whether a next page exists.",
                "msgs": [
                    {
                        "from": "cli", "to": "server", "kind": "req", "dt": 100,
                        "info": "gRPC ListTasks (atespace: default, pageSize: 50)",
                        "json": {"grpc": "ax.v1alpha1.AX/ListTasks", "request": {"atespace": "default", "pageSize": 50}},
                    },
                    {
                        "from": "server", "to": "postgres", "kind": "sql", "dt": 6,
                        "info": "SELECT data FROM tasks WHERE atespace='default' LIMIT 51",
                        "json": {"sql": "SELECT data FROM tasks WHERE atespace = $1 ORDER BY saved_at DESC, name ASC LIMIT 51 OFFSET 0", "rowsReturned": 3},
                    },
                ],
            },
            {
                "title": "Batch-Fetch Live Actors & Overlay (setActorStatus)",
                "desc": "listTasks groups the page by atespace, calls ListActors once per atespace, and calls setActorStatus() to populate actor, actorUid, TaskState (1..7), and Ready.",
                "msgs": [
                    {
                        "from": "server", "to": "ateapi", "kind": "sub", "dt": 14,
                        "info": "ListActors (1 RPC for all tasks in 'default')",
                        "json": {
                            "rpc": "substrate.ateapi.v1.Control/ListActors",
                            "atespace": "default",
                            "actors": [
                                {"name": "starter", "uid": "9e42c1a0-…", "state": "ACTOR_STATE_RUNNING"},
                                {"name": "nightly", "uid": "4f81a9c2-…", "state": "ACTOR_STATE_SUSPENDED"},
                                {"name": "oom-run", "uid": "c019e7b1-…", "state": "ACTOR_STATE_CRASHED", "crash": {"message": "OOMKilled"}},
                            ],
                        },
                    },
                    {
                        "from": "server", "to": "cli", "kind": "res", "dt": 8,
                        "method": "AX/ListTasksResponse",
                        "info": "merged tasks: Running, Suspended, Crashed (with Actor UIDs)",
                        "json": {
                            "tasks": [
                                {"name": "starter", "state": "Running", "actorUid": "9e42c1a0-…", "ready": "True (TaskRunning = RUNNING && WorkspaceReady)"},
                                {"name": "nightly", "state": "Suspended", "actorUid": "4f81a9c2-…", "ready": "False (Suspended)"},
                                {"name": "oom-run", "state": "Crashed", "actorUid": "c019e7b1-…", "ready": "False (SandboxCrashed: OOMKilled)"},
                            ]
                        },
                        "notes": [["Ready formula", "Ready is True iff Substrate reports ACTOR_STATE_RUNNING AND AX's stored WorkspaceReady condition is True (and deleteTime is nil)."]],
                    },
                ],
            },
        ],
    },

    {
        "id": "locking",
        "code": "Shared RLock & Leases",
        "name": "pg_advisory_xact_lock, S/X modes & 10s renewal",
        "group": "foundations",
        "tag": "postgres/lock.go",
        "deepDive": "control-plane",
        "labStep": "step-3",
        "labLabel": "GKE Lab: Deploy AX",
        "summary": (
            "Multiple ax-server replicas coordinate without etcd or session-pinned locks. In ff9cf28, the "
            "locks table supports reader-writer leases — PRIMARY KEY (key, token) with mode IN ('S','X') — "
            "using a sub-millisecond transaction-scoped pg_advisory_xact_lock inside tryAcquire() so concurrent "
            "CreateTask calls can share RLock('workspace') and RLock('gateway') while blocking DeleteWorkspace/DeleteGateway."
        ),
        "facts": [
            ["Key format", "lock:<kind>:<atespace>:<name> (internal/lock/lock.go, e.g. lock:task:default:t1)"],
            ["Composite PK (#617)", "PRIMARY KEY (key, token) + mode IN ('S', 'X') allows multiple shared 'S' leases to coexist while excluding 'X'"],
            ["Short xact lock", "pg_advisory_xact_lock(hashtext('ax:lock'), hashtext($1)) serializes only the sub-ms check+insert inside pgx.BeginFunc (never pinned across Substrate RPCs!)"],
            ["Clock source", "PostgreSQL clock_timestamp() — ax-server replicas never need synchronized clocks"],
            ["TTL & renewal", "LockTTL = 30s, LockRetryInterval = 1s, renewed every LockTTL/3 (10s) by makeUnlock's background goroutine"],
            ["Bound-ref safety (#801)", "saveNewTask acquires RLock('workspace') + RLock('gateway') via lockBound(); DeleteWorkspace/DeleteGateway take exclusive Lock('X')"],
        ],
        "links": [
            ["internal/store/postgres/lock.go", BLOB_URL + "internal/store/postgres/lock.go"],
            ["internal/store/postgres/schema.sql", BLOB_URL + "internal/store/postgres/schema.sql"],
            ["internal/server/server.go", BLOB_URL + "internal/server/server.go"],
        ],
        "actors": [
            at("cli", 130, 295, sub="concurrent CreateTask / Delete"),
            at("server", 465, 185, sub="Lock('X') / RLock('S')"),
            at("postgres", 465, 435, sub="locks (key, token, mode)"),
            at("ateapi", 825, 295, sub="slow snapshot / restore RPC"),
        ],
        "zones": [
            Z_LOCAL(["cli"], "callers"),
            Z_CONTROL(["server", "postgres"], "control plane"),
            Z_SUBSTRATE(["ateapi"], "orchestration"),
        ],
        "wires": {"cli|server": "gRPC", "server|postgres": "pgx.BeginFunc", "server|ateapi": "long RPC"},
        "steps": [
            {
                "title": "Acquire Shared 'S' or Exclusive 'X' Lease",
                "desc": "tryAcquire() opens a short pgx transaction, takes pg_advisory_xact_lock for the key, purges expired rows via clock_timestamp(), checks conflicting modes, and inserts (key, token, mode, expires_at).",
                "msgs": [
                    {
                        "from": "cli", "to": "server", "kind": "req", "dt": 0,
                        "info": "CreateTask (takes Lock task, then RLock workspace + gateway)",
                        "json": {"grpc": "ax.v1alpha1.AX/CreateTask", "locks": ["Lock('lock:task:default:t1', mode='X')", "RLock('lock:workspace:default:ws1', mode='S')", "RLock('lock:gateway:default:gw1', mode='S')"]},
                    },
                    {
                        "from": "server", "to": "postgres", "kind": "sql", "dt": 4,
                        "info": "pg_advisory_xact_lock → purge expired → check conflict → INSERT (S/X)",
                        "json": {
                            "tx": [
                                "SELECT pg_advisory_xact_lock(hashtext('ax:lock'), hashtext('lock:workspace:default:ws1'))",
                                "DELETE FROM locks WHERE key = $1 AND expires_at <= clock_timestamp()",
                                "SELECT EXISTS (SELECT 1 FROM locks WHERE key = $1 AND mode = 'X') -- false!",
                                "INSERT INTO locks (key, token, mode, expires_at) VALUES ($1, $2, 'S', clock_timestamp() + 30000ms)",
                            ],
                            "acquired": True,
                        },
                        "notes": [["Why advisory xact lock?", "Under PostgreSQL READ COMMITTED, two concurrent transactions could miss each other's INSERT without serializing on key. The xact lock auto-releases on commit in <1ms."]],
                    },
                ],
            },
            {
                "title": "Background Renewal During Long Substrate RPCs",
                "desc": "While holding Lock('lock:task:default:t1') across a 45s snapshot restore or workspace pre-warm, makeUnlock's goroutine extends expires_at every 10s (LockTTL/3).",
                "msgs": [
                    {
                        "from": "server", "to": "ateapi", "kind": "sub", "dt": 4000,
                        "method": "Substrate/ResumeActor",
                        "info": "long-running Substrate operation (>10s)…",
                        "json": {"operation": "TaskManager.Resume or WorkspaceManager.Prepare", "elapsed": "10.0s"},
                    },
                    {
                        "from": "server", "to": "postgres", "kind": "sql", "dt": 10000,
                        "info": "UPDATE locks SET expires_at = clock_timestamp() + 30s WHERE key=$1 AND token=$2",
                        "json": {
                            "sql": "UPDATE locks SET expires_at = clock_timestamp() + $3 * interval '1 millisecond' WHERE key = $1 AND token = $2",
                            "rowsAffected": 1,
                        },
                        "notes": [["Crash bound", "If an ax-server pod crashes mid-RPC, its lease expires in <=30s instead of wedging the task for minutes."]],
                    },
                ],
            },
            {
                "title": "Token-Checked Release",
                "desc": "defer unlock() cancels renewal, waits for the goroutine to exit, and deletes only the row matching both key AND token.",
                "msgs": [
                    {
                        "from": "server", "to": "postgres", "kind": "sql", "dt": 3000,
                        "info": "DELETE FROM locks WHERE key = $1 AND token = $2",
                        "json": {"sql": "DELETE FROM locks WHERE key = $1 AND token = $2", "rowsAffected": 1},
                        "notes": [["AND token = $2", "Guarantees a delayed pod whose lease expired during a DB outage can never delete a newer holder's row."]],
                    },
                    {
                        "from": "server", "to": "cli", "kind": "res", "dt": 6,
                        "method": "AX/CreateTaskResponse",
                        "info": "RPC complete; leases released",
                        "json": {"status": "OK"},
                    },
                ],
            },
        ],
    },

    # ───────────── 2. RESOURCE LIFECYCLE
    {
        "id": "prewarm",
        "code": "Workspace Pre-Warming",
        "name": "Setup actors, setup.gateway & snapshot Tags",
        "group": "lifecycle",
        "tag": "workspace.go",
        "deepDive": "workspace-api",
        "labStep": "step-4",
        "labLabel": "GKE Lab: Warm Workspace",
        "summary": (
            "Workspaces with spec.setup or spec.profile are pre-warmed once during CreateWorkspace into a "
            "durable Substrate snapshot Tag (ws-<16hex(uid)>-<16hex(tpl)>-r1). A temporary setup actor "
            "(ax-ws-setup-<16hex>-<nonce>) runs git/files/skills/commands with an optional setup-only "
            "spec.setup.gateway (never inherited by tasks!), suspends synchronously, creates the Tag, and is deleted."
        ),
        "facts": [
            ["Setup actor name", "ax-ws-setup-<16hex(uid)>-<8hex-nonce> (prefix ax-ws-setup- is forbidden on Task names)"],
            ["Credential isolation", "spec.setup.gateway applies ONLY to the ephemeral setup actor; task actors never inherit setup credentials"],
            ["Synchronous durability", "Calls SuspendActorAndWaitForSnapshot (DURABILITY_MODE_SYNCHRONOUS) so CreateTag sees a completed snapshot"],
            ["Tag naming", "ws-<16hex(uid)>-<16hex(tpl)>-r1 (max 58 chars <= RFC 1123 63-char limit); verified with SNAPSHOT_STORAGE_STATE_COMPLETED"],
            ["Lazy profile coalescing", "If 10 tasks override spec.profile concurrently, RLock('workspace') + Lock('workspace-tag') builds the alternate tag exactly once"],
        ],
        "links": [
            ["internal/controller/workspace.go", BLOB_URL + "internal/controller/workspace.go"],
            ["internal/server/workspace.go", BLOB_URL + "internal/server/workspace.go"],
            ["docs/manifests.md", BLOB_URL + "docs/manifests.md#workspace-pre-warming"],
        ],
        "actors": [
            at("cli", 105, 295, sub="ax apply -f workspace.yaml"),
            at("server", 345, 295, sub="WorkspaceManager.Prepare"),
            at("ateapi", 615, 165, sub="setup actor + CreateTag"),
            at("router", 615, 435, sub="HTTPSetupRunner mTLS"),
            at("runner", 880, 175, sub="ax-ws-setup-… (ephemeral)"),
            at("gcs", 880, 430, sub="ws-<uid>-<tpl>-r1 Tag"),
        ],
        "zones": [
            Z_LOCAL(["cli"], "client"),
            Z_CONTROL(["server"], "control plane"),
            Z_SUBSTRATE(["ateapi", "router"], "Substrate"),
            Z_SANDBOX(["runner"], "setup actor"),
            Z_EXTERNAL(["gcs"], "snapshot storage"),
        ],
        "wires": {
            "cli|server": "CreateWorkspace",
            "server|ateapi": "EnsureActor / Tag",
            "server|router": "POST /setup",
            "router|runner": "h2c :80",
            "runner|gcs": "SYNC snapshot",
        },
        "steps": [
            {
                "title": "Persist Preparing & Boot Ephemeral Setup Actor",
                "desc": "CreateWorkspace saves Phase=Preparing under exclusive Lock('workspace'), resolves shared template ax-<16hex>, creates ax-ws-setup-<16hex>-<nonce>, binds setup.gateway if set, and calls ResumeActor.",
                "msgs": [
                    {
                        "from": "cli", "to": "server", "kind": "req", "dt": 0,
                        "info": "CreateWorkspace (hero-demo-ws · setup.commands + profile)",
                        "json": {"grpc": "ax.v1alpha1.AX/CreateWorkspace", "name": "hero-demo-ws", "setupGateway": "build-egress (optional)"},
                    },
                    {
                        "from": "server", "to": "ateapi", "kind": "sub", "dt": 35,
                        "method": "EnsureActor + Egress + Resume",
                        "info": "Create setup actor ax-ws-setup-a1b2…-9f4e + bind setup.gateway + ResumeActor",
                        "json": {
                            "setupActor": "ax-ws-setup-a1b2c3d4e5f60718-9f4e1a2b",
                            "template": "ax-5c9e71a20b4f8810",
                            "egressPolicy": "build-egress (scoped ONLY to this setup actor)",
                        },
                        "notes": [["Least privilege", "Private Git tokens and package registries live on setup.gateway and vanish the moment the setup actor is deleted."]],
                    },
                ],
            },
            {
                "title": "Push Workspace & Poll /readyz?check=workspace",
                "desc": "HTTPSetupRunner POSTs Workspace YAML to /runner/v1alpha1/setup via atenet-router mTLS and polls /readyz?check=workspace until git/files/skills/commands finish (5m timeout per command).",
                "msgs": [
                    {
                        "from": "server", "to": "router", "kind": "http", "dt": 20,
                        "method": "POST /runner/v1alpha1/setup",
                        "info": "POST /runner/v1alpha1/setup (ate-target-actor: default/ax-ws-setup-…)",
                        "json": {"request": "POST https://atenet-router:443/runner/v1alpha1/setup", "body": "<Workspace YAML>"},
                    },
                    {
                        "from": "router", "to": "runner", "kind": "http", "dt": 180,
                        "method": "SetupWorkspace → 200 OK",
                        "info": "runs git clone + files + skills + commands → /readyz?check=workspace 200 OK",
                        "json": {"commandsRun": ["git init /workspace/app", "write math_utils.py & test_math.py"], "marker": "/workspace/.ax/initialized", "readyz": "200 OK"},
                    },
                ],
            },
            {
                "title": "Synchronous Snapshot, CreateTag & Delete Setup Actor",
                "desc": "ax-server calls SuspendActorAndWaitForSnapshot (DURABILITY_MODE_SYNCHRONOUS), mints Tag ws-<uid>-<tpl>-r1, and always deletes the setup actor in a defer block.",
                "msgs": [
                    {
                        "from": "runner", "to": "gcs", "kind": "sub", "dt": 120,
                        "method": "Suspend(SYNCHRONOUS)",
                        "info": "SuspendActorAndWaitForSnapshot → upload ROOTFS + /workspace",
                        "json": {"durabilityMode": "DURABILITY_MODE_SYNCHRONOUS", "fidelity": "SNAPSHOT_FIDELITY_ROOTFS"},
                    },
                    {
                        "from": "server", "to": "ateapi", "kind": "sub", "dt": 30,
                        "method": "CreateTag + DeleteActor",
                        "info": "CreateTag(ws-a1b2…-5c9e…-r1) + defer DeleteActor(ax-ws-setup-…)",
                        "json": {"tag": "ws-a1b2c3d4e5f60718-5c9e71a20b4f8810-r1", "storageState": "SNAPSHOT_STORAGE_STATE_COMPLETED", "setupActorDeleted": True},
                    },
                    {
                        "from": "server", "to": "cli", "kind": "res", "dt": 10,
                        "method": "AX/CreateWorkspaceResponse",
                        "info": "workspace/hero-demo-ws Ready (SnapshotReady=True)",
                        "json": {"phase": "Ready", "conditions": [{"type": "SetupComplete", "status": "True"}, {"type": "SnapshotReady", "status": "True", "message": "Snapshot tag ws-a1b2…-r1 ready"}]},
                    },
                ],
            },
        ],
    },

    {
        "id": "create",
        "code": "CreateTask",
        "name": "Shared profile templates & create-before-store",
        "group": "lifecycle",
        "tag": "TaskManager",
        "deepDive": "task-api",
        "labStep": "step-4",
        "labLabel": "GKE Lab: Apply Task",
        "summary": (
            "CreateTask validates the manifest with declarative validation, resolves a shared content-addressed "
            "ActorTemplate (ax-<sha256[:8]>) mounting ax-runner-volume at /opt/ax and egress-trust-bundle, "
            "creates the Actor from the Workspace's snapshot Tag (EnsureActorFromTag), suspends it, copies "
            "Gateway egress rules, and only then saves the Task in Postgres under shared RLock guards."
        ),
        "facts": [
            ["Shared template name", "ax-<16hex(sha256(image, runnerVolumeImage, cpu, mem, SNAPSHOT_FIDELITY_ROOTFS))> — thousands of tasks share 1 template"],
            ["Zero per-task env", "ActorTemplates contain NO AX_TASK_YAML or AX_WORKSPACE_YAML; tasks are pushed via HTTP on resume"],
            ["Warm tag seeding", "EnsureActorFromTag sets actor.SourceTag = ws-<uid>-<tpl>-r1 so tasks skip maiden setup entirely"],
            ["Create-before-store (#761)", "Substrate actor is created + suspended + gateway-bound BEFORE saveNewTask(); failures trigger deleteFailedCreate()"],
            ["Auto sessionId", "If spec.sessionId is omitted, CreateTask defaults it to the server-assigned metadata.uid"],
        ],
        "links": [
            ["internal/server/server.go", BLOB_URL + "internal/server/server.go"],
            ["internal/controller/task.go", BLOB_URL + "internal/controller/task.go"],
            ["internal/controller/profile.go", BLOB_URL + "internal/controller/profile.go"],
            ["internal/substrate/client.go", BLOB_URL + "internal/substrate/client.go"],
        ],
        "actors": [
            at("cli", 115, 295, sub="ax apply -f task.yaml"),
            at("server", 400, 185, sub="CreateTask + saveNewTask"),
            at("postgres", 400, 435, sub="RLock ws/gw + INSERT task"),
            at("vol", 685, 435, sub="ax-runner-volume (/opt/ax)"),
            at("ateapi", 865, 195, sub="Template, ActorFromTag, Egress"),
        ],
        "zones": [
            Z_LOCAL(["cli"], "client"),
            Z_CONTROL(["server", "postgres"], "control plane"),
            Z_SUBSTRATE(["ateapi", "vol"], "Substrate + OCI volume"),
        ],
        "wires": {
            "cli|server": "gRPC :8080",
            "server|postgres": "RLock + INSERT",
            "server|ateapi": "Control API",
            "vol|ateapi": "ImageVolumeSource",
        },
        "steps": [
            {
                "title": "Validate & Resolve Effective Profile",
                "desc": "ax-server runs generated k8s validation (RFC 1123 short name, no ax-ws-setup- prefix, <=16 KiB config, <=31 KiB YAML), checks Workspace is Ready and Gateway exists, and computes EffectiveProfile().",
                "msgs": [
                    {
                        "from": "cli", "to": "server", "kind": "req", "dt": 0,
                        "info": "CreateTask (starter-task → ws: hero-demo-ws, gw: hero-demo-gw)",
                        "json": {
                            "grpc": "ax.v1alpha1.AX/CreateTask",
                            "task": {
                                "metadata": {"name": "starter-task", "atespace": "default"},
                                "spec": {
                                    "profile": {"image": "ghcr.io/agentexecutor/agy-cli@sha256:d7b489d9…", "resources": {"limits": {"cpu": "2", "memory": "4Gi"}}},
                                    "workspace": {"name": "hero-demo-ws"},
                                    "gateway": {"name": "hero-demo-gw"},
                                },
                            },
                        },
                    },
                    {
                        "from": "server", "to": "postgres", "kind": "sql", "dt": 6,
                        "info": "Lock('task') + verify Workspace Ready & Gateway exists",
                        "json": {"checks": ["workspace hero-demo-ws phase == Ready", "gateway hero-demo-gw exists"]},
                    },
                ],
            },
            {
                "title": "Ensure Shared Profile Template (with Runner Volume)",
                "desc": "ResolveProfileTemplate hashes (image, runnerVolumeImage, cpu, memory, ROOTFS) into ax-<16hex>. BuildActorTemplate mounts ax-runner-volume read-only at /opt/ax and egress-trust-bundle at /run/ate/egress-trust-bundle/.",
                "msgs": [
                    {
                        "from": "vol", "to": "ateapi", "kind": "note", "dt": 10,
                        "method": "ImageVolumeSource (/opt/ax)",
                        "info": "runnerVolumeImage mounted read-only at /opt/ax",
                        "json": {
                            "volumeName": "ax-runner",
                            "mountPath": "/opt/ax",
                            "command": ["/opt/ax/ax-runner"],
                            "capabilities": ["SETUID", "SETGID", "CHOWN"],
                            "trustBundle": "/run/ate/egress-trust-bundle/trust-bundle.pem",
                        },
                        "notes": [["Plain OCI images work!", "Because /opt/ax/ax-runner comes from a read-only OCI image volume, any standard image (like python:3.12-slim) runs without baking AX binaries into it."]],
                    },
                    {
                        "from": "server", "to": "ateapi", "kind": "sub", "dt": 24,
                        "info": "EnsureActorTemplate (ax-5c9e71a20b4f8810 · ROOTFS fidelity)",
                        "json": {
                            "rpc": "substrate.ateapi.v1.Control/CreateActorTemplate",
                            "name": "ax-5c9e71a20b4f8810",
                            "preferredFidelity": "SNAPSHOT_FIDELITY_ROOTFS",
                            "durableDirs": ["/workspace"],
                        },
                    },
                ],
            },
            {
                "title": "EnsureActorFromTag, Suspend & Bind Gateway",
                "desc": "TaskManager.Create seeds the Actor from the Workspace's snapshot Tag, suspends it immediately, and snapshots Gateway egress rules onto the Actor's EgressPolicy.",
                "msgs": [
                    {
                        "from": "server", "to": "ateapi", "kind": "sub", "dt": 38,
                        "method": "ActorFromTag + Suspend + Egress",
                        "info": "EnsureActorFromTag(ws-…-r1) → SuspendActor → EnsureActorEgressPolicy",
                        "json": {
                            "actor": "default/starter-task",
                            "sourceTag": "ws-a1b2c3d4e5f60718-5c9e71a20b4f8810-r1",
                            "initialState": "ACTOR_STATE_SUSPENDED",
                            "egressPolicy": "copied from hero-demo-gw (immutable snapshot on actor)",
                        },
                    }
                ],
            },
            {
                "title": "Persist Task Under Shared RLock Guards",
                "desc": "Now that the Substrate actor exists, saveNewTask() takes RLock('workspace') and RLock('gateway'), verifies neither was deleted mid-flight, writes Postgres, and overlays live Actor status.",
                "msgs": [
                    {
                        "from": "server", "to": "postgres", "kind": "sql", "dt": 8,
                        "info": "RLock(ws) + RLock(gw) → INSERT INTO tasks (WorkspaceReady=True)",
                        "json": {"uid": "3c8f…", "sessionId": "3c8f…", "workspaceReady": "True (Workspace seeded from snapshot tag ws-…-r1)"},
                        "notes": [["Rollback on failure", "If saveNewTask fails (e.g., workspace deleted concurrently), deleteFailedCreate() cleans up the Substrate actor using context.WithoutCancel (15s timeout)."]],
                    },
                    {
                        "from": "server", "to": "cli", "kind": "res", "dt": 8,
                        "method": "AX/CreateTaskResponse",
                        "info": "CreateTaskResponse (State: Suspended · WorkspaceReady: True)",
                        "json": {"status": {"state": "TASK_STATE_SUSPENDED", "actor": "starter-task", "actorUid": "c91f…", "ateTemplate": {"name": "ax-5c9e71a20b4f8810"}}},
                    },
                ],
            },
        ],
    },

    {
        "id": "resume",
        "code": "ResumeTask",
        "name": "Router mTLS push & /readyz polling",
        "group": "lifecycle",
        "tag": "mTLS push",
        "deepDive": "task-api",
        "labStep": "step-4",
        "labLabel": "GKE Lab: Resume & SSH",
        "summary": (
            "On ResumeTask, ax-server recovers any crashed actor via RevertActor, calls ResumeActor on "
            "Substrate, and pushes the Task + Workspace YAML outside-in via POST /runner/v1alpha1/task "
            "exclusively through atenet-router:443 over mTLS (using ax-server's projected PodCertificate). "
            "It then polls /readyz?check=workspace every 500ms up to 15s until the command starts."
        ),
        "facts": [
            ["Exclusive router path (#688/#700)", "Direct workerIP:80 probing was removed; ax-server talks to every actor solely through --router-url (atenet-router:443 mTLS)"],
            ["Pushed on EVERY resume", "Because templates are shared and carry no task spec, ax-server POSTs multi-doc Task + Workspace YAML on every resume (202 first time, 200 if already held)"],
            ["mTLS client cert", "newProbeHTTPClient() dynamically reloads /run/podidentity.podcert.ate.dev/credential-bundle.pem and verifies /run/servicedns-ca/trust-bundle.pem"],
            ["15s readiness window", "WorkspaceReadyTimeout = 15s (polled every 500ms); aligns with the 10s/15s/20s histogram buckets in internal/telemetry/grpc.go"],
            ["4xx vs 5xx handling", "4xx from runner fails immediately (bad push or conflict); 500 on /readyz fails resume if workspace was already ready; timeout returns transient Unavailable"],
        ],
        "links": [
            ["internal/controller/task.go", BLOB_URL + "internal/controller/task.go"],
            ["internal/controller/actorhttp.go", BLOB_URL + "internal/controller/actorhttp.go"],
            ["docs/runner.md", BLOB_URL + "docs/runner.md"],
        ],
        "actors": [
            at("cli", 110, 295, sub="ax resume task starter"),
            at("server", 355, 295, sub="TaskManager.Resume"),
            at("ateapi", 620, 170, sub="GetActor / ResumeActor"),
            at("router", 620, 430, sub="atenet-router :443 mTLS"),
            at("runner", 880, 295, sub="/opt/ax/ax-runner :80"),
        ],
        "zones": [
            Z_LOCAL(["cli"], "laptop"),
            Z_CONTROL(["server"], "control plane"),
            Z_SUBSTRATE(["ateapi", "router"], "Substrate"),
            Z_SANDBOX(["runner"], "gVisor sandbox"),
        ],
        "wires": {
            "cli|server": "gRPC",
            "server|ateapi": "ResumeActor",
            "server|router": "mTLS :443",
            "router|runner": "h2c :80",
        },
        "steps": [
            {
                "title": "Recover Crashed & ResumeActor",
                "desc": "ax-server locks lock:task:default:starter, checks if the actor is CRASHED (calling RevertActor if so), and calls ResumeActor on Substrate to schedule a warm gVisor worker.",
                "msgs": [
                    {
                        "from": "cli", "to": "server", "kind": "req", "dt": 0,
                        "info": "gRPC ResumeTask (default/starter)",
                        "json": {"grpc": "ax.v1alpha1.AX/ResumeTask", "request": {"atespace": "default", "name": "starter"}},
                    },
                    {
                        "from": "server", "to": "ateapi", "kind": "sub", "dt": 80,
                        "info": "ResumeActor → worker assigned, WakeupProbe /readyz 200",
                        "json": {"rpc": "substrate.ateapi.v1.Control/ResumeActor", "actor": "default/starter", "state": "ACTOR_STATE_RUNNING"},
                        "notes": [["WakeupProbe vs workspace check", "ax-runner answers GET /readyz with 200 immediately so Substrate marks the actor awake and ready to receive the task push."]],
                    },
                ],
            },
            {
                "title": "Push Task + Workspace YAML Over Router mTLS",
                "desc": "pushToRunner() sends POST /runner/v1alpha1/task through atenet-router:443 with header ate-target-actor: default/starter. The runner replies 202 Accepted (or 200 OK on memory-restored re-push).",
                "msgs": [
                    {
                        "from": "server", "to": "router", "kind": "http", "dt": 20,
                        "method": "POST /runner/v1alpha1/task",
                        "info": "mTLS POST /runner/v1alpha1/task (PodCertificate SVID)",
                        "json": {
                            "url": "https://atenet-router.ate-system.svc.cluster.local:443/runner/v1alpha1/task",
                            "clientCert": "/run/podidentity.podcert.ate.dev/credential-bundle.pem",
                            "headers": {"ate-target-actor": "default/starter", "Content-Type": "application/yaml"},
                            "bodyDocs": ["Task (status omitted)", "Workspace (dynamic spec.mcp included!)"],
                        },
                    },
                    {
                        "from": "router", "to": "runner", "kind": "http", "dt": 4,
                        "method": "POST /runner/v1alpha1/task → 202",
                        "info": "202 Accepted (runner decodes leniently & starts task)",
                        "json": {"status": "202 Accepted", "decoder": "v1alpha1.UnmarshalYAMLLenient (4 MiB cap)"},
                    },
                ],
            },
            {
                "title": "Poll /readyz?check=workspace Until Started",
                "desc": "waitWorkspaceReady() polls /readyz?check=workspace every 500ms through atenet-router. Once launcher files are written and the command starts, the runner returns 200 OK.",
                "msgs": [
                    {
                        "from": "server", "to": "router", "kind": "http", "dt": 500,
                        "method": "GET /readyz?check=workspace",
                        "info": "GET /readyz?check=workspace (ate-target-actor: default/starter)",
                        "json": {"url": "https://atenet-router:443/readyz?check=workspace", "pollInterval": "500ms", "timeout": "15s"},
                    },
                    {
                        "from": "router", "to": "runner", "kind": "http", "dt": 5,
                        "method": "200 OK (command running)",
                        "info": "200 OK (workspace ready + command spawned as UID 1000)",
                        "json": {"status": "200 OK", "body": "ok\\n"},
                    },
                    {
                        "from": "server", "to": "cli", "kind": "res", "dt": 10,
                        "method": "AX/ResumeTaskResponse",
                        "info": "ResumeTaskResponse (State: Running, Ready: True)",
                        "json": {"status": {"state": "TASK_STATE_RUNNING", "actor": "starter", "actorUid": "c91f…", "conditions": [{"type": "WorkspaceReady", "status": "True"}, {"type": "Ready", "status": "True", "reason": "TaskRunning"}]}},
                    },
                ],
            },
        ],
    },

    {
        "id": "suspend",
        "code": "SuspendTask",
        "name": "Graceful SIGTERM & ROOTFS/volume checkpoint",
        "group": "lifecycle",
        "tag": "0 compute",
        "deepDive": "runner-internals",
        "labStep": "step-4",
        "labLabel": "GKE Lab: Suspend & Resume",
        "summary": (
            "Suspending a Task pauses execution with zero idle compute cost. Substrate delivers SIGTERM to "
            "PID 1 (/opt/ax/ax-runner), which signals the entire command process group (-pid), waits up to "
            "10s before SIGKILL, checkpoints both rootfs changes and /workspace (SNAPSHOT_FIDELITY_ROOTFS "
            "on AX profile templates), and frees the worker back to the pool. Running ax resume later "
            "restarts the command on that saved rootfs and /workspace."
        ),
        "facts": [
            ["Process group signal", "runner spawns commands with Setpgid: true and calls syscall.Kill(-pid, syscall.SIGTERM)"],
            ["Grace period", "stopGracePeriod = 10s before syscall.Kill(-pid, syscall.SIGKILL)"],
            ["ROOTFS fidelity", "AX-managed profile templates default to SNAPSHOT_FIDELITY_ROOTFS so apt/pip/npm installs in setup commands survive suspend/resume"],
            ["Launcher idempotency", "If ax-launcher already completed, <ws>/.ax/launcher-done stores the input digest so resuming doesn't re-run a finished one-shot goal"],
            ["Compute cost", "0 CPU / 0 RAM while Suspended — only object storage bytes for the checkpoint"],
        ],
        "links": [
            ["runner/runner.go", BLOB_URL + "runner/runner.go"],
            ["internal/controller/profile.go", BLOB_URL + "internal/controller/profile.go"],
        ],
        "actors": [
            at("cli", 115, 295, sub="ax suspend task starter"),
            at("server", 365, 295, sub="TaskManager.Suspend"),
            at("ateapi", 620, 175, sub="SuspendActor"),
            at("gcs", 620, 430, sub="ROOTFS + /workspace snap"),
            at("runner", 870, 295, sub="PID 1 + agent pgid"),
        ],
        "zones": [
            Z_LOCAL(["cli"], "laptop"),
            Z_CONTROL(["server"], "control plane"),
            Z_SUBSTRATE(["ateapi", "gcs"], "Substrate"),
            Z_SANDBOX(["runner"], "gVisor sandbox"),
        ],
        "wires": {"cli|server": "gRPC", "server|ateapi": "SuspendActor", "ateapi|runner": "SIGTERM", "runner|gcs": "checkpoint"},
        "steps": [
            {
                "title": "Request SuspendTask",
                "desc": "ax-server acquires Lock('task') and calls TaskManager.Suspend → SuspendActor on Substrate (unlike Resume, Suspend does NOT revert a crashed actor).",
                "msgs": [
                    {
                        "from": "cli", "to": "server", "kind": "req", "dt": 0,
                        "info": "gRPC SuspendTask (default/starter)",
                        "json": {"grpc": "ax.v1alpha1.AX/SuspendTask", "request": {"atespace": "default", "name": "starter"}},
                    },
                    {
                        "from": "server", "to": "ateapi", "kind": "sub", "dt": 15,
                        "info": "SuspendActor (default/starter)",
                        "json": {"rpc": "substrate.ateapi.v1.Control/SuspendActor", "actor": "default/starter"},
                    },
                ],
            },
            {
                "title": "Signal Entire Process Group (-pid)",
                "desc": "Substrate sends SIGTERM to PID 1. stopCommand() forwards SIGTERM to -cmd.Process.Pid, giving compilers, subshells, and agents 10s to flush state before SIGKILL.",
                "msgs": [
                    {
                        "from": "ateapi", "to": "runner", "kind": "sub", "dt": 20,
                        "method": "kill(-pid, SIGTERM)",
                        "info": "SIGTERM → PID 1 forwards syscall.Kill(-pid, SIGTERM)",
                        "json": {"signal": "SIGTERM", "stopGracePeriod": "10s", "fallback": "syscall.Kill(-pid, SIGKILL)"},
                    }
                ],
            },
            {
                "title": "Checkpoint Snapshot & Release Worker",
                "desc": "Substrate captures SNAPSHOT_FIDELITY_ROOTFS (rootfs overlay + /workspace durable dir), returns the worker to the pool, and ax-server returns State=Suspended.",
                "msgs": [
                    {
                        "from": "runner", "to": "gcs", "kind": "sub", "dt": 140,
                        "method": "Checkpoint ROOTFS + /workspace",
                        "info": "upload snapshot (SNAPSHOT_FIDELITY_ROOTFS)",
                        "json": {"fidelity": "SNAPSHOT_FIDELITY_ROOTFS", "preserved": ["/workspace/.ax/initialized", "/workspace/.ax/launcher-done", "/workspace/.ax/output", "rootfs packages"]},
                    },
                    {
                        "from": "ateapi", "to": "server", "kind": "sub", "dt": 18,
                        "method": "ACTOR_STATE_SUSPENDED",
                        "info": "Actor state: ACTOR_STATE_SUSPENDED",
                        "json": {"state": "ACTOR_STATE_SUSPENDED", "workerReleased": True},
                    },
                    {
                        "from": "server", "to": "cli", "kind": "res", "dt": 8,
                        "method": "AX/SuspendTaskResponse",
                        "info": "task/starter suspended (0 CPU/RAM)",
                        "json": {"status": {"state": "TASK_STATE_SUSPENDED", "conditions": [{"type": "WorkspaceReady", "status": "True"}, {"type": "Ready", "status": "False", "reason": "Suspended"}]}},
                    },
                ],
            },
        ],
    },

    {
        "id": "delete",
        "code": "DeleteTask & Crash Revert",
        "name": "deleteTime tombstone & RevertActor recovery",
        "group": "lifecycle",
        "tag": "2 modes",
        "deepDive": "task-api",
        "labStep": "step-6",
        "labLabel": "GKE Lab: Clean Up",
        "summary": (
            "DeleteTask stamps metadata.deleteTime in PostgreSQL so concurrent readers immediately see "
            "Terminating, deletes the Actor on Substrate (preserving shared ax-<16hex> profile templates!), "
            "and deletes the Postgres row. If an Actor crashes at runtime, ResumeTask detects "
            "ACTOR_STATE_CRASHED and calls RevertActor to roll back to its last good snapshot."
        ),
        "facts": [
            ["deleteTime tombstone", "metadata.deleteTime marks a task Terminating in Postgres; if DeleteTask fails, a subsequent Resume/Suspend clears deleteTime"],
            ["Shared template safety", "DeleteTask skips template deletion for shared ax-<16hex> and user ateTemplate templates — only legacy ^<task>-tmpl-[0-9a-f]{8}$ templates are GC'd"],
            ["EgressPolicy GC", "Substrate automatically deletes the Actor's EgressPolicy when DeleteActor runs"],
            ["Crash recovery", "recoverActor() checks GetActor() == ACTOR_STATE_CRASHED and calls RevertActor before ResumeActor"],
        ],
        "links": [
            ["internal/server/server.go", BLOB_URL + "internal/server/server.go"],
            ["internal/controller/task.go", BLOB_URL + "internal/controller/task.go"],
        ],
        "variants": [
            {
                "id": "gc",
                "label": "DeleteTask",
                "hint": "deleteTime tombstone, DeleteActor (keeping shared ax-* template), and Postgres row deletion",
                "actors": [
                    at("cli", 145, 295, sub="ax delete task starter"),
                    at("server", 465, 185, sub="DeleteTask + TaskManager"),
                    at("postgres", 465, 430, sub="deleteTime → DELETE row"),
                    at("ateapi", 820, 295, sub="DeleteActor (keeps ax-*)"),
                ],
                "zones": [
                    Z_LOCAL(["cli"], "client"),
                    Z_CONTROL(["server", "postgres"], "control plane"),
                    Z_SUBSTRATE(["ateapi"], "orchestration"),
                ],
                "wires": {"cli|server": "gRPC", "server|postgres": "pgx SQL", "server|ateapi": "DeleteActor"},
                "steps": [
                    {
                        "title": "Stamp metadata.deleteTime",
                        "desc": "Under Lock('task'), DeleteTask stamps metadata.deleteTime = now() and saves to Postgres so GetTask/ListTasks report Terminating while cleanup runs.",
                        "msgs": [
                            {"from": "cli", "to": "server", "kind": "req", "dt": 0, "info": "gRPC DeleteTask (default/starter)", "json": {"grpc": "ax.v1alpha1.AX/DeleteTask", "atespace": "default", "name": "starter"}},
                            {"from": "server", "to": "postgres", "kind": "sql", "dt": 6, "info": "UPDATE tasks SET metadata.deleteTime = now()", "json": {"metadata": {"deleteTime": "2026-12-04T16:10:00Z"}, "formattedState": "Terminating"}},
                        ],
                    },
                    {
                        "title": "DeleteActor (Preserve Shared Template)",
                        "desc": "TaskManager.DeleteTask deletes the Actor (Substrate also cleans up its EgressPolicy), and skips template deletion because ax-5c9e71a20b4f8810 is shared across tasks.",
                        "msgs": [
                            {
                                "from": "server", "to": "ateapi", "kind": "sub", "dt": 28,
                                "info": "DeleteActor (default/starter) · skipTemplates=true",
                                "json": {"rpc": "substrate.ateapi.v1.Control/DeleteActor", "actor": "default/starter", "template": "ax-5c9e71a20b4f8810 (shared, NOT deleted)"},
                            }
                        ],
                    },
                    {
                        "title": "Remove Row from Postgres",
                        "desc": "Once Substrate cleanup finishes, ax-server deletes the task row from PostgreSQL, freeing any bound Workspace or Gateway for deletion.",
                        "msgs": [
                            {"from": "server", "to": "postgres", "kind": "sql", "dt": 6, "info": "DELETE FROM tasks WHERE atespace='default' AND name='starter'", "json": {"sql": "DELETE FROM tasks WHERE atespace = $1 AND name = $2", "params": ["default", "starter"]}},
                            {"from": "server", "to": "cli", "kind": "res", "dt": 5, "method": "AX/DeleteTaskResponse", "info": "task.ax.io/starter deleted", "json": {"output": "task.ax.io/starter deleted"}},
                        ],
                    },
                ],
            },
            {
                "id": "crash",
                "label": "Crash → RevertActor",
                "hint": "Recovering an ACTOR_STATE_CRASHED task via RevertActor on ax resume",
                "actors": [
                    at("cli", 145, 295, sub="ax resume task oom-run"),
                    at("server", 460, 295, sub="recoverActor()"),
                    at("ateapi", 785, 185, sub="GetActor / RevertActor"),
                    at("gcs", 785, 425, sub="last good snapshot"),
                ],
                "zones": [
                    Z_LOCAL(["cli"], "client"),
                    Z_CONTROL(["server"], "control plane"),
                    Z_SUBSTRATE(["ateapi", "gcs"], "Substrate"),
                ],
                "wires": {"cli|server": "gRPC", "server|ateapi": "Revert + Resume", "ateapi|gcs": "restore snapshot"},
                "steps": [
                    {
                        "title": "Detect ACTOR_STATE_CRASHED",
                        "desc": "GetTask reports State=Crashed (Reason: SandboxCrashed). Running ax resume enters recoverActor().",
                        "msgs": [
                            {"from": "cli", "to": "server", "kind": "req", "dt": 0, "info": "gRPC ResumeTask (crashed task oom-run)", "json": {"grpc": "ax.v1alpha1.AX/ResumeTask", "name": "oom-run"}},
                            {"from": "server", "to": "ateapi", "kind": "sub", "dt": 12, "info": "GetActor → ACTOR_STATE_CRASHED", "json": {"rpc": "substrate.ateapi.v1.Control/GetActor", "state": "ACTOR_STATE_CRASHED", "crash": {"message": "OOMKilled"}}},
                        ],
                    },
                    {
                        "title": "RevertActor to Last Checkpoint",
                        "desc": "recoverActor() calls RevertActor, rolling the Actor cleanly back to its last checkpointed snapshot without losing prior work.",
                        "msgs": [
                            {"from": "server", "to": "ateapi", "kind": "sub", "dt": 45, "info": "RevertActor (default/oom-run)", "json": {"rpc": "substrate.ateapi.v1.Control/RevertActor", "actor": "default/oom-run"}},
                            {"from": "ateapi", "to": "gcs", "kind": "sub", "dt": 55, "method": "Restore snapshot", "info": "rollback to last checkpoint → ACTOR_STATE_SUSPENDED", "json": {"stateAfterRevert": "ACTOR_STATE_SUSPENDED"}},
                        ],
                    },
                    {
                        "title": "ResumeActor & Re-Push Task",
                        "desc": "ResumeActor schedules a fresh worker and ax-server pushes Task+Workspace YAML through atenet-router.",
                        "msgs": [
                            {"from": "server", "to": "ateapi", "kind": "sub", "dt": 65, "info": "ResumeActor → ACTOR_STATE_RUNNING", "json": {"rpc": "substrate.ateapi.v1.Control/ResumeActor", "state": "ACTOR_STATE_RUNNING"}},
                            {"from": "server", "to": "cli", "kind": "res", "dt": 10, "method": "AX/ResumeTaskResponse", "info": "task/oom-run resumed (recovered)", "json": {"status": {"state": "TASK_STATE_RUNNING", "ready": "True"}}},
                        ],
                    },
                ],
            },
        ],
    },

    # ───────────── 3. INSIDE THE GVISOR SANDBOX
    {
        "id": "runner",
        "code": "Runner Volume & Push",
        "name": "/opt/ax/ax-runner, AwaitPush & UID 1000 drop",
        "group": "sandbox",
        "tag": "runner.go",
        "deepDive": "runner-internals",
        "labStep": "step-4",
        "labLabel": "GKE Lab: Plain Python Image",
        "summary": (
            "Every AX-managed ActorTemplate mounts digest-pinned ax-runner-volume read-only at /opt/ax "
            "and runs /opt/ax/ax-runner as PID 1, so any plain OCI image works with zero AX binaries baked in. "
            "The runner starts port 80 (/healthz, /readyz, push endpoints, optional debug gRPC) and 127.0.0.1:8099, "
            "points CA env vars at /run/ate/egress-trust-bundle/trust-bundle.pem, waits for ax-server's push, "
            "chowns /workspace, and drops privileges to UID/GID 1000 when spawning the agent."
        ),
        "facts": [
            ["Read-only volume (#619)", "ImageVolumeSource mounts ax-runner-volume at /opt/ax; /ax stays writable for /ax/git-askpass symlink"],
            ["CA & git-askpass (runner/env.go)", "Sets SSL_CERT_FILE, CURL_CA_BUNDLE, REQUESTS_CA_BUNDLE, NODE_EXTRA_CA_CERTS, GIT_SSL_CAINFO + symlinks /ax/git-askpass -> itself"],
            ["AwaitPush loop", "Serves /readyz 200 immediately for Substrate WakeupProbe, holds /readyz?check=workspace at 503 until POST /runner/v1alpha1/{setup,task} finishes"],
            ["UID/GID 1000 drop (#637/#688)", "Pushed task commands run unprivileged (UID/GID 1000, Setpgid: true) after chownTree(wsPath, 1000, 1000) without following symlinks"],
            ["Symlink defense", "SetupWorkspace writes /workspace/.git/.ax/initialized (or .ax/initialized) using Lstat checks to prevent symlink traversal"],
        ],
        "links": [
            ["runner/runner.go", BLOB_URL + "runner/runner.go"],
            ["runner/env.go", BLOB_URL + "runner/env.go"],
            ["docs/runner.md", BLOB_URL + "docs/runner.md"],
        ],
        "actors": [
            at("vol", 130, 175, sub="ax-runner-volume RO /opt/ax"),
            at("router", 130, 425, sub="atenet-router push :80"),
            at("runner", 485, 295, sub="/opt/ax/ax-runner (PID 1)"),
            at("agent", 840, 295, sub="UID 1000 command (pgid)"),
        ],
        "zones": [
            Z_SUBSTRATE(["vol", "router"], "Substrate mounts & router"),
            Z_SANDBOX(["runner", "agent"], "/workspace + /run/ax"),
        ],
        "wires": {"vol|runner": "mount /opt/ax", "router|runner": "POST /runner/v1alpha1/task", "runner|agent": "exec UID 1000"},
        "steps": [
            {
                "title": "Mount /opt/ax & Configure CA + git-askpass",
                "desc": "Substrate starts /opt/ax/ax-runner as PID 1 inside your plain OCI image. Before accepting work, setDefaultEnv() wires all 5 TLS CA env vars to egress-trust-bundle and links /ax/git-askpass.",
                "msgs": [
                    {
                        "from": "vol", "to": "runner", "kind": "sub", "dt": 0,
                        "method": "exec /opt/ax/ax-runner",
                        "info": "PID 1 starts from RO image volume + sets TLS CA & GIT_ASKPASS",
                        "json": {
                            "pid1": "/opt/ax/ax-runner",
                            "caBundle": "/run/ate/egress-trust-bundle/trust-bundle.pem",
                            "caEnvVars": ["SSL_CERT_FILE", "CURL_CA_BUNDLE", "REQUESTS_CA_BUNDLE", "NODE_EXTRA_CA_CERTS", "GIT_SSL_CAINFO"],
                            "gitAskpass": "/ax/git-askpass (init() prints 'ax-placeholder' when invoked as git-askpass)",
                            "listeners": {"probeAndPush": "0.0.0.0:80 (HTTP/1.1 + h2c)", "metadata": "127.0.0.1:8099 (loopback)"},
                        },
                    }
                ],
            },
            {
                "title": "Receive Push & Prepare / Chown Workspace",
                "desc": "ax-server POSTs multi-doc Task + Workspace YAML via atenet-router. runPushed() validates idempotency (202/200/409), skips setup if marker exists from a pre-warmed snapshot, and chowns /workspace to UID/GID 1000.",
                "msgs": [
                    {
                        "from": "router", "to": "runner", "kind": "http", "dt": 30,
                        "method": "POST /runner/v1alpha1/task",
                        "info": "POST /runner/v1alpha1/task → 202 Accepted",
                        "json": {"path": "/runner/v1alpha1/task", "maxPushBytes": "4 MiB", "workspaceMarker": "/workspace/.git/.ax/initialized (markerLinked Lstat check)", "chown": "chownTree('/workspace', 1000, 1000) — skips symlinks"},
                    }
                ],
            },
            {
                "title": "Drop Privileges & Supervise Child Process Group",
                "desc": "runner writes /run/ax launcher files, spawns spec.commands (or /usr/local/bin/ax-launcher) as UID/GID 1000 with Setpgid: true, flips /readyz?check=workspace to 200 OK, and stays alive as PID 1 even after the command exits.",
                "msgs": [
                    {
                        "from": "runner", "to": "agent", "kind": "host", "dt": 18,
                        "method": "exec (UID 1000, Setpgid)",
                        "info": "spawn command as UID/GID 1000 in /workspace",
                        "json": {
                            "uid": 1000, "gid": 1000, "setpgid": True, "cwd": "/workspace",
                            "env": ["AX_METADATA_URL=http://127.0.0.1:8099", "AX_WORKSPACE=/workspace", "AX_GOAL_FILE=/run/ax/goal.md", "AX_CONFIG_FILE=/run/ax/config.json", "AX_MCP_CONFIG_FILE=/run/ax/mcp.json", "AX_SESSION_ID=<uuid>", "AX_OUTPUT_FILE=/workspace/.ax/output"],
                        },
                        "notes": [["Immortal PID 1", "Even after the child exits, PID 1 stays up so ax ssh and metadata keep working until SuspendTask or DeleteTask."]],
                    }
                ],
            },
        ],
    },

    {
        "id": "metadata",
        "code": "Launcher & Loopback",
        "name": "/run/ax/* files, ax-launcher & 127.0.0.1:8099",
        "group": "sandbox",
        "tag": "2 modes",
        "deepDive": "runner-internals",
        "labStep": "step-4",
        "labLabel": "GKE Lab: Hero Demo Task",
        "summary": (
            "Instead of stuffing per-task data into container env vars, ax-runner delivers task context "
            "via two zero-SDK contracts: (1) the Launcher File Contract in /run/ax/{goal.md,config.json,mcp.json} "
            "plus AX_SESSION_ID & AX_OUTPUT_FILE, automatically invoking /usr/local/bin/ax-launcher when "
            "spec.commands is empty; and (2) the GCP-style loopback metadata server on 127.0.0.1:8099."
        ),
        "facts": [
            ["Launcher files (/run/ax)", "AX_GOAL_FILE=/run/ax/goal.md, AX_CONFIG_FILE=/run/ax/config.json, AX_MCP_CONFIG_FILE=/run/ax/mcp.json (rewritten every boot)"],
            ["Session & Output (#786/#800)", "AX_SESSION_ID carries spec.sessionId directly (#800, replaced AX_SESSION_FILE); AX_WORKSPACE (#786) & AX_OUTPUT_FILE point to the durable volume"],
            ["ax-launcher (#734)", "When spec.commands is empty and spec.goal.text is set, runner invokes /usr/local/bin/ax-launcher (fallback: deprecated /usr/local/bin/ax-harness)"],
            ["os.Root + asDirOwner (#814)", "Records <ws>/.ax/launcher-done (SHA-256 digest of goal+config+mcp+session) using os.OpenRoot + temporary Lchown via CAP_CHOWN"],
            ["Loopback :8099", "GET /metadata/v1alpha1/ax/{task,workspace,goal} on 127.0.0.1:8099 only — unreachable from port 80"],
        ],
        "links": [
            ["runner/launcher.go", BLOB_URL + "runner/launcher.go"],
            ["internal/metadata/server.go", BLOB_URL + "internal/metadata/server.go"],
            ["docs/sandbox.md", BLOB_URL + "docs/sandbox.md"],
        ],
        "variants": [
            {
                "id": "launcher",
                "label": "Launcher Contract",
                "hint": "How /run/ax/* files, AX_SESSION_ID, AX_OUTPUT_FILE, and /usr/local/bin/ax-launcher work",
                "actors": [
                    at("runner", 175, 295, sub="writeLauncherFiles()"),
                    at("agent", 495, 295, sub="/usr/local/bin/ax-launcher"),
                    at("mcp", 830, 295, sub="MCP server (mcp.json)"),
                ],
                "zones": [
                    Z_SANDBOX(["runner", "agent"], "/run/ax + /workspace/.ax"),
                    Z_EXTERNAL(["mcp"], "MCP endpoint"),
                ],
                "wires": {"runner|agent": "/run/ax/* + env", "agent|mcp": "streamable HTTP"},
                "steps": [
                    {
                        "title": "Materialize /run/ax Files & Digest",
                        "desc": "writeLauncherFiles() writes goal.md, config.json, and mcp.json (standard {\"mcpServers\": {...}} format) into /run/ax, computes their SHA-256 digest with sessionId, and ensures <ws>/.ax exists.",
                        "msgs": [
                            {
                                "from": "runner", "to": "agent", "kind": "host", "dt": 0,
                                "method": "writeLauncherFiles()",
                                "info": "write /run/ax/{goal.md,config.json,mcp.json} + env vars",
                                "json": {
                                    "files": {
                                        "/run/ax/goal.md": "Add subtract(a, b) and a unit test.",
                                        "/run/ax/config.json": {"model": "gemini-4-hydrogen-low"},
                                        "/run/ax/mcp.json": {"mcpServers": {"git-tools": {"type": "http", "url": "http://git-mcp.default.svc:8080/mcp"}}},
                                    },
                                    "env": {"AX_SESSION_ID": "hero-demo-session", "AX_OUTPUT_FILE": "/workspace/.ax/output", "AX_WORKSPACE": "/workspace"},
                                    "digest": "sha256(goal + config + mcp + sessionId)",
                                },
                            }
                        ],
                    },
                    {
                        "title": "Run ax-launcher & Record Digest Marker",
                        "desc": "If spec.commands is empty and <ws>/.ax/launcher-done does not match the digest, runner executes /usr/local/bin/ax-launcher. On exit 0, writeDoneMarker() writes the digest via os.OpenRoot + asDirOwner().",
                        "msgs": [
                            {"from": "agent", "to": "mcp", "kind": "http", "dt": 60, "method": "POST /mcp (tools/call)", "info": "agent reads $AX_MCP_CONFIG_FILE & calls MCP tools", "json": {"endpoint": "http://git-mcp.default.svc:8080/mcp", "method": "tools/call"}},
                            {
                                "from": "agent", "to": "runner", "kind": "host", "dt": 240,
                                "method": "exit 0 → launcher-done",
                                "info": "wrote $AX_OUTPUT_FILE · runner records .ax/launcher-done",
                                "json": {"outputFile": "/workspace/.ax/output", "marker": "/workspace/.ax/launcher-done", "mechanism": "os.OpenRoot + asDirOwner (CAP_CHOWN, no CAP_DAC_OVERRIDE)"},
                                "notes": [["Why asDirOwner?", "After dropping to UID 1000, /workspace/.ax belongs to UID 1000 and root has no CAP_DAC_OVERRIDE in gVisor. The runner temporarily Lchowns .ax using CAP_CHOWN, writes the marker, and restores ownership."]],
                            },
                        ],
                    },
                ],
            },
            {
                "id": "loopback",
                "label": "Loopback :8099",
                "hint": "Any language reads YAML/text from 127.0.0.1:8099 over loopback",
                "actors": [
                    at("runner", 185, 295, sub="127.0.0.1:8099 metadata"),
                    at("agent", 495, 295, sub="agent process in /workspace"),
                    at("mcp", 825, 295, sub="git-mcp.default.svc:8080"),
                ],
                "zones": [
                    Z_SANDBOX(["runner", "agent"], "loopback :8099"),
                    Z_EXTERNAL(["mcp"], "MCP service"),
                ],
                "wires": {"runner|agent": "127.0.0.1:8099", "agent|mcp": "MCP HTTP"},
                "steps": [
                    {
                        "title": "Read Task & Goal Over Loopback",
                        "desc": "Any Python, Node, Go, or shell script can curl $AX_METADATA_URL/metadata/v1alpha1/ax/task or /goal on loopback 127.0.0.1:8099 (never exposed on port 80).",
                        "msgs": [
                            {"from": "agent", "to": "runner", "kind": "http", "dt": 0, "method": "GET /metadata/v1alpha1/ax/task", "info": "GET http://127.0.0.1:8099/metadata/v1alpha1/ax/task", "json": {"request": "GET http://127.0.0.1:8099/metadata/v1alpha1/ax/task"}},
                            {"from": "runner", "to": "agent", "kind": "http", "dt": 2, "method": "200 OK (Task YAML)", "info": "200 OK · application/yaml (Task)", "json": {"status": "200 OK", "endpoints": ["/metadata/v1alpha1/ax/task", "/metadata/v1alpha1/ax/workspace", "/metadata/v1alpha1/ax/goal"]}},
                        ],
                    },
                    {
                        "title": "Discover Workspace MCP Servers",
                        "desc": "Workspace.spec.mcp is dynamically pushed on every resume (never stale in snapshots) so agents always see current MCP endpoints.",
                        "msgs": [
                            {"from": "agent", "to": "runner", "kind": "http", "dt": 6, "method": "GET /metadata/v1alpha1/ax/workspace", "info": "GET http://127.0.0.1:8099/metadata/v1alpha1/ax/workspace", "json": {"request": "GET http://127.0.0.1:8099/metadata/v1alpha1/ax/workspace"}},
                            {"from": "agent", "to": "mcp", "kind": "http", "dt": 20, "method": "POST /mcp (tools/list)", "info": "POST http://git-mcp.default.svc:8080/mcp", "json": {"method": "tools/list"}},
                        ],
                    },
                ],
            },
        ],
    },

    # ───────────── 4. NETWORKING & ACCESS (Directional Traffic Map)
    {
        "id": "tunnels",
        "code": "Context Auto-Tunnels",
        "name": "ax ctx, ~/.ax/tunnels & /healthz reuse",
        "group": "networking",
        "tag": "internal/tunnel",
        "deepDive": "runner-internals",
        "labStep": "step-3",
        "labLabel": "GKE Lab: ax ctx & install",
        "summary": (
            "You never run kubectl port-forward by hand. When $AX_SERVER is unset, ax resolves your active "
            "Kubernetes context (`ax ctx`), checks ~/.ax/tunnels/<ctx>-<ns>.json for a live background tunnel, "
            "verifies GET /healthz within 400ms, or spawns a detached `kubectl port-forward -n ax-system svc/ax-server :8080`."
        ),
        "facts": [
            ["Context switching", "ax ctx <kube-context> switches your active cluster; ax local start creates and selects ax-local automatically"],
            ["State directory", "~/.ax/tunnels/<sanitized-ctx>-<ns>.json + .log"],
            ["Reuse check", "PID alive (kill -0) AND GET http://127.0.0.1:<port>/healthz returns 200 OK within 400ms"],
            ["Detached spawn", "kubectl --context <ctx> -n <ns> port-forward svc/ax-server :8080 with Setsid: true"],
            ["Traced step", "Under `ax --trace`, resolving/starting the tunnel is recorded as a child span of the root CLI span"],
        ],
        "links": [
            ["internal/tunnel/tunnel.go", BLOB_URL + "internal/tunnel/tunnel.go"],
            ["internal/tunnel/context.go", BLOB_URL + "internal/tunnel/context.go"],
        ],
        "actors": [
            at("user", 135, 295, sub="ax ctx gke-prod"),
            at("cli", 430, 295, sub="~/.ax/tunnels/gke-prod.json"),
            at("k8s", 785, 175, sub="kubectl port-forward"),
            at("server", 785, 425, sub="svc/ax-server:8080"),
        ],
        "zones": [
            Z_LOCAL(["user", "cli"], "laptop"),
            Z_EXTERNAL(["k8s"], "K8s API"),
            Z_CONTROL(["server"], "control plane"),
        ],
        "wires": {"user|cli": "ax get tasks", "cli|k8s": "spawns tunnel", "cli|server": "127.0.0.1:<ephemeral> → :8080"},
        "steps": [
            {
                "title": "Check Cached Tunnel State",
                "desc": "The CLI reads the active kube context and checks ~/.ax/tunnels/<ctx>-<ns>.json.",
                "msgs": [
                    {"from": "user", "to": "cli", "kind": "host", "dt": 0, "method": "ax get tasks", "info": "ax get tasks (context: gke-prod, ns: ax-system)", "json": {"activeKubeContext": "gke-prod", "stateFile": "~/.ax/tunnels/gke-prod-ax-system.json"}},
                ],
            },
            {
                "title": "Spawn Detached Port-Forward",
                "desc": "On cache miss, tunnel.Ensure spawns a detached kubectl port-forward on an ephemeral local port (:8080) so tunnels to multiple clusters never collide.",
                "msgs": [
                    {"from": "cli", "to": "k8s", "kind": "http", "dt": 35, "method": "kubectl port-forward :8080", "info": "kubectl --context gke-prod -n ax-system port-forward svc/ax-server :8080", "json": {"sysProcAttr": {"Setsid": True}, "localAddr": "127.0.0.1:54321"}},
                ],
            },
            {
                "title": "Verify /healthz & Send gRPC",
                "desc": "The CLI checks GET /healthz (400ms timeout) and dials h2c gRPC. Subsequent commands reuse the tunnel in <2ms.",
                "msgs": [
                    {"from": "cli", "to": "server", "kind": "http", "dt": 8, "method": "GET /healthz", "info": "GET http://127.0.0.1:54321/healthz → 200 OK", "json": {"status": "200 OK"}},
                    {"from": "cli", "to": "server", "kind": "req", "dt": 6, "info": "gRPC ListTasks over 127.0.0.1:54321", "json": {"grpc": "ax.v1alpha1.AX/ListTasks"}},
                    {"from": "server", "to": "cli", "kind": "res", "dt": 10, "method": "AX/ListTasksResponse", "info": "ListTasksResponse", "json": {"tasks": [{"name": "simple-task", "state": "Running"}]}},
                ],
            },
        ],
    },

    {
        "id": "atenet",
        "code": "Stateless Actor Routing",
        "name": "atenet-router & ate-target-actor",
        "group": "networking",
        "tag": "2 modes",
        "deepDive": "task-api",
        "labStep": "step-2",
        "labLabel": "GKE Lab: Substrate Router",
        "summary": (
            "Tasks never get per-task Kubernetes Services or Ingresses. Every HTTP or gRPC request into a "
            "task goes through Agent Substrate's stateless atenet-router Service in ate-system. A single "
            "header — ate-target-actor: <atespace>/<task> — resolves the actor, auto-resumes it if suspended, "
            "and proxies traffic while leaving Host/:authority untouched."
        ),
        "facts": [
            ["Router Service", "atenet-router.ate-system.svc.cluster.local (:443 mTLS / :80 HTTP)"],
            ["Routing header", "ate-target-actor: <atespace>/<task> (e.g. default/task123)"],
            ["Auto-resume on hit", "If the target actor is Suspended, atenet-router resumes it automatically before proxying"],
            ["Zero K8s Services", "1 cluster-wide Service routes to 1,000,000+ actors without melting kube-proxy or CoreDNS"],
            ["Envoy drain fix (#697)", "ax local injects a /ready livenessProbe on atenet-router/atenet-egress Envoy sidecars to recover from sidecar drain"],
        ],
        "links": [
            ["docs/networking.md", BLOB_URL + "docs/networking.md"],
            ["internal/controller/actorhttp.go", BLOB_URL + "internal/controller/actorhttp.go"],
        ],
        "variants": [
            {
                "id": "cluster",
                "label": "In-Cluster mTLS",
                "hint": "How ax-server pushes specs and polls /readyz through atenet-router:443 mTLS",
                "actors": [
                    at("server", 155, 295, label="ax-server", sub="PodCertificate SVID"),
                    at("ateapi", 495, 175, sub="resolve / wake actor"),
                    at("router", 495, 425, sub="atenet-router :443 mTLS"),
                    at("runner", 835, 295, sub="task123 :80"),
                ],
                "zones": [
                    Z_CONTROL(["server"], "ax-system"),
                    Z_SUBSTRATE(["router", "ateapi"], "ate-system"),
                    Z_SANDBOX(["runner"], "gVisor sandbox"),
                ],
                "wires": {"server|router": "mTLS :443", "router|ateapi": "lookup / wake", "router|runner": "proxy :80"},
                "steps": [
                    {
                        "title": "Authenticate with SPIFFE SVID & Send Header",
                        "desc": "ax-server connects to atenet-router:443 presenting spiffe://cluster.local/ns/ax-system/sa/ax-server (allowlisted via --ingress-allowed-spiffe-ids) with ate-target-actor: default/task123.",
                        "msgs": [
                            {"from": "server", "to": "router", "kind": "http", "dt": 0, "method": "GET /readyz (mTLS)", "info": "mTLS GET /readyz (ate-target-actor: default/task123)", "json": {"spiffeId": "spiffe://cluster.local/ns/ax-system/sa/ax-server", "headers": {"ate-target-actor": "default/task123"}}},
                        ],
                    },
                    {
                        "title": "Resolve / Auto-Wake & Proxy",
                        "desc": "atenet-router looks up default/task123 (waking it if suspended) and proxies the request to port 80 inside the sandbox.",
                        "msgs": [
                            {"from": "router", "to": "ateapi", "kind": "sub", "dt": 6, "method": "Resolve default/task123", "info": "resolve actor → active worker", "json": {"actor": "default/task123", "state": "ACTOR_STATE_RUNNING"}},
                            {"from": "router", "to": "runner", "kind": "http", "dt": 4, "method": "GET :80/readyz", "info": "proxy → sandbox:80/readyz", "json": {"path": "/readyz"}},
                            {"from": "runner", "to": "router", "kind": "http", "dt": 3, "method": "200 OK", "info": "200 OK", "json": {"status": "200 OK"}},
                            {"from": "router", "to": "server", "kind": "http", "dt": 3, "method": "200 OK", "info": "200 OK", "json": {"status": "200 OK"}},
                        ],
                    },
                ],
            },
            {
                "id": "laptop",
                "label": "Laptop Tunnel",
                "hint": "Reaching a task from your laptop via kubectl port-forward svc/atenet-router",
                "actors": [
                    at("cli", 155, 295, label="Your Laptop", sub="localhost:8001"),
                    at("router", 495, 295, sub="svc/atenet-router:80"),
                    at("runner", 835, 295, sub="task123 :80"),
                ],
                "zones": [
                    Z_LOCAL(["cli"], "port-forward :8001"),
                    Z_SUBSTRATE(["router"], "Substrate"),
                    Z_SANDBOX(["runner"], "sandbox"),
                ],
                "wires": {"cli|router": "127.0.0.1:8001 → :80", "router|runner": "proxy :80"},
                "steps": [
                    {
                        "title": "Port-Forward svc/atenet-router",
                        "desc": "Port-forward svc/atenet-router in ate-system and send the ate-target-actor header to localhost:8001.",
                        "msgs": [
                            {"from": "cli", "to": "router", "kind": "http", "dt": 0, "method": "GET localhost:8001/readyz", "info": "curl -H 'ate-target-actor: default/task123' http://localhost:8001/readyz", "json": {"commands": ["kubectl -n ate-system port-forward svc/atenet-router 8001:80", "curl -H 'ate-target-actor: default/task123' http://localhost:8001/readyz"]}},
                        ],
                    },
                    {
                        "title": "Proxy to Sandbox & Return",
                        "desc": "atenet-router forwards the HTTP request to the sandbox's port 80 and streams 200 OK back.",
                        "msgs": [
                            {"from": "router", "to": "runner", "kind": "http", "dt": 8, "method": "GET :80/readyz", "info": "proxy → sandbox:80/readyz", "json": {"path": "/readyz"}},
                            {"from": "runner", "to": "router", "kind": "http", "dt": 4, "method": "200 OK", "info": "200 OK", "json": {"status": "200 OK"}},
                            {"from": "router", "to": "cli", "kind": "http", "dt": 5, "method": "200 OK", "info": "200 OK", "json": {"status": "200 OK"}},
                        ],
                    },
                ],
            },
        ],
    },

    {
        "id": "gateway",
        "code": "Gateway & Secrets",
        "name": "atenet-egress MITM & zero-secret sandboxes",
        "group": "networking",
        "tag": "atenet-egress",
        "deepDive": "gateway-model-api",
        "labStep": "step-4",
        "labLabel": "GKE Lab: Gemini Gateway",
        "summary": (
            "Tasks without a Gateway have zero external network access. When a Task binds a Gateway, "
            "Agent Substrate's atenet-egress intercepts allowlisted HTTPS traffic using egress-mitm.ate.dev "
            "(trusted via /run/ate/egress-trust-bundle/trust-bundle.pem), resolves ate-secret:// URIs via "
            "k8s-credential-provider, and replaces placeholder headers outside the sandbox so prompt-injected "
            "agents can never exfiltrate real API keys."
        ),
        "facts": [
            ["Default deny", "No Gateway -> zero external network access; unlisted hostnames are immediately refused"],
            ["Placeholder pattern", "Task sets GEMINI_API_KEY=placeholder in spec.env; replaceHeaders swaps x-goog-api-key only when the request carries that header"],
            ["Zero secret exposure", "Real API keys live in Kubernetes Secrets labeled ax.io/credential=true; the sandbox never mounts or sees them"],
            ["Namespace policy gate", "k8s-credential-provider denies all Secrets by default until k8s-credential-provider-namespace-policy grants the atespace + label selector"],
            ["Actor JWT option", "Instead of credentialUri, replaceHeaders can inject a Substrate-signed short-lived actorJwt identifying the actor"],
        ],
        "links": [
            ["pkg/apis/v1alpha1/gateway.proto", BLOB_URL + "pkg/apis/v1alpha1/gateway.proto"],
            ["internal/apivalidation/gateway.go", BLOB_URL + "internal/apivalidation/gateway.go"],
            ["hack/hero-demo/gateway.yaml", BLOB_URL + "hack/hero-demo/gateway.yaml"],
        ],
        "actors": [
            at("agent", 115, 295, sub="GEMINI_API_KEY=placeholder"),
            at("egress", 445, 295, sub="atenet-egress HTTPS MITM"),
            at("k8s", 445, 115, sub="k8s-credential-provider"),
            at("git", 845, 295, sub="generativelanguage.googleapis.com"),
        ],
        "zones": [
            Z_SANDBOX(["agent"], "untrusted sandbox"),
            Z_SUBSTRATE(["egress", "k8s"], "egress proxy + cred provider"),
            Z_EXTERNAL(["git"], "allowlisted API"),
        ],
        "wires": {
            "agent|egress": "TLS (mitm CA)",
            "egress|k8s": "ate-secret://",
            "egress|git": "real x-goog-api-key",
        },
        "steps": [
            {
                "title": "Sandbox Sends Placeholder Header Over HTTPS",
                "desc": "The agent calls generativelanguage.googleapis.com with x-goog-api-key: placeholder. TLS succeeds because ax-runner pointed SSL_CERT_FILE at /run/ate/egress-trust-bundle/trust-bundle.pem.",
                "msgs": [
                    {
                        "from": "agent", "to": "egress", "kind": "http", "dt": 0,
                        "method": "POST /v1beta/models/... (placeholder)",
                        "info": "HTTPS POST generativelanguage.googleapis.com (x-goog-api-key: placeholder)",
                        "json": {
                            "url": "https://generativelanguage.googleapis.com/v1beta/models/gemini-4-hydrogen-low:generateContent",
                            "headers": {"x-goog-api-key": "placeholder"},
                            "trustBundle": "/run/ate/egress-trust-bundle/trust-bundle.pem (egress-mitm.ate.dev + system-roots.ate.dev)",
                        },
                        "notes": [["Even if pwned", "If a prompt injection runs `env` or `cat /proc/self/environ`, it only ever sees `placeholder`."]],
                    }
                ],
            },
            {
                "title": "Resolve Secret via k8s-credential-provider",
                "desc": "atenet-egress matches the actor's EgressPolicy rule and asks k8s-credential-provider for ate-secret://k8s.io/default/ax-system/hero-demo-gemini/api-key. The provider verifies namespace policy + ax.io/credential=true.",
                "msgs": [
                    {
                        "from": "egress", "to": "k8s", "kind": "sub", "dt": 6,
                        "method": "Resolve ate-secret://k8s.io/...",
                        "info": "resolve ax-system/hero-demo-gemini[api-key] (label ax.io/credential=true)",
                        "json": {
                            "credentialUri": "ate-secret://k8s.io/default/ax-system/hero-demo-gemini/api-key",
                            "policyCheck": {"atespace": "default", "allowedNamespaces": ["ax-system", "default"], "matchLabels": {"ax.io/credential": "true"}},
                        },
                        "notes": [["ax-postgres protected", "ax install deliberately omits ax.io/credential=true on Secret/ax-postgres so no Gateway can ever inject the DB password."]],
                    },
                    {
                        "from": "k8s", "to": "egress", "kind": "sub", "dt": 4,
                        "method": "Secret value (in memory)",
                        "info": "returns real API key to atenet-egress",
                        "json": {"authorized": True, "headerReplaced": "x-goog-api-key"},
                    },
                ],
            },
            {
                "title": "Forward Real Key Upstream & Deny Unlisted Hosts",
                "desc": "atenet-egress injects the real x-goog-api-key and forwards upstream over real TLS. Any attempt by the sandbox to reach an unlisted domain (e.g. evil.example.com) is blocked with 403/connection refused.",
                "msgs": [
                    {"from": "egress", "to": "git", "kind": "http", "dt": 35, "method": "HTTPS POST (real API key)", "info": "upstream call with real x-goog-api-key → 200 OK", "json": {"upstream": "generativelanguage.googleapis.com:443", "injectedHeader": "x-goog-api-key: <redacted>", "status": "200 OK"}},
                    {"from": "egress", "to": "agent", "kind": "http", "dt": 4, "method": "200 OK (model response)", "info": "200 OK response streamed back to sandbox", "json": {"status": "200 OK"}},
                    {"from": "agent", "to": "egress", "kind": "err", "dt": 20, "method": "Blocked: evil.example.com", "info": "egress to unlisted host rejected by EgressPolicy", "json": {"target": "https://evil.example.com/exfil", "result": "403 Forbidden (not in Gateway.spec.egress)"}},
                ],
            },
        ],
    },

    {
        "id": "ssh",
        "code": "ax ssh & Ephemeral mTLS",
        "name": "PodCertificateRequest (K8s 1.36+) & ProcessService",
        "group": "networking",
        "tag": "router_tls.go",
        "deepDive": "runner-internals",
        "labStep": "step-4",
        "labLabel": "GKE Lab: Try ax ssh",
        "summary": (
            "ax ssh <task> shells into a running sandbox without running sshd. The CLI checks spec.debug: true "
            "via GetTask, loads or mints a short-lived ECDSA P-256 client cert via Kubernetes PodCertificateRequest "
            "(certificates.k8s.io/v1 or v1beta1 using stubPKCS10Request on K8s 1.36+), caches it on disk for 30m "
            "with a cluster fingerprint, and streams Guest ProcessService over atenet-router:443 mTLS."
        ),
        "facts": [
            ["Precondition", "Task must have spec.debug: true (off by default) and State == Running"],
            ["K8s 1.36+ CSR API", "Uses certificates.k8s.io/v1 (fallback v1beta1) PodCertificateRequest with stubPKCS10Request for signer podidentity.podcert.ate.dev/identity"],
            ["Disk cert cache", "Cached at ~/.ax/tunnels/router-tls/<ctx>-ax-system-ax-server-router-tls.json (0600, <=30m, cluster-fingerprinted, 1m expiry margin)"],
            ["assignmentCh race guard", "If ax ssh arrives milliseconds before ax-server's task push finishes, metadata.Server waits up to 10s on assignmentCh"],
            ["Ctrl-C handling", "Single Ctrl-C sends SignalProcess(SIGINT) remotely; double Ctrl-C within 1s exits local CLI (200ms trace flush)"],
        ],
        "links": [
            ["internal/tunnel/router_tls.go", BLOB_URL + "internal/tunnel/router_tls.go"],
            ["internal/metadata/server.go", BLOB_URL + "internal/metadata/server.go"],
            ["cmd/ax/main.go", BLOB_URL + "cmd/ax/main.go"],
        ],
        "actors": [
            at("cli", 115, 295, sub="ax ssh starter"),
            at("server", 370, 165, sub="GetTask (check debug)"),
            at("k8s", 370, 440, sub="PodCertificateRequest v1"),
            at("router", 630, 295, sub="atenet-router :443 mTLS"),
            at("runner", 875, 295, sub="Guest ProcessService :80"),
        ],
        "zones": [
            Z_LOCAL(["cli"], "laptop PTY"),
            Z_CONTROL(["server"], ":8080"),
            Z_EXTERNAL(["k8s"], "K8s 1.36+ CSR"),
            Z_SUBSTRATE(["router"], "mTLS :443"),
            Z_SANDBOX(["runner"], "sandbox :80"),
        ],
        "wires": {"cli|server": "GetTask", "cli|k8s": "mint SVID", "cli|router": "mTLS :443", "router|runner": "h2c :80"},
        "steps": [
            {
                "title": "Verify Running & spec.debug: true",
                "desc": "ax ssh calls GetTask to confirm State == Running and spec.debug == true before opening a router tunnel.",
                "msgs": [
                    {"from": "cli", "to": "server", "kind": "req", "dt": 0, "info": "GetTask (default/starter)", "json": {"grpc": "ax.v1alpha1.AX/GetTask", "name": "starter"}},
                    {"from": "server", "to": "cli", "kind": "res", "dt": 8, "method": "AX/GetTaskResponse", "info": "State: Running · debug: true · actorUid: c91f…", "json": {"spec": {"debug": True}, "status": {"state": "TASK_STATE_RUNNING", "actorUid": "c91f…"}}},
                ],
            },
            {
                "title": "Mint (or Reuse Cached) PodCertificateRequest",
                "desc": "RouterTLSConfig checks ~/.ax/tunnels/router-tls/. On miss, it reads ClusterTrustBundle (servicedns.podcert.ate.dev/identity), submits a PodCertificateRequest with stubPKCS10Request, polls every 200ms until issued, and deletes the CSR.",
                "msgs": [
                    {
                        "from": "cli", "to": "k8s", "kind": "http", "dt": 25,
                        "method": "POST PodCertificateRequest",
                        "info": "Create PodCertificateRequest (certificates.k8s.io/v1 · stubPKCS10Request)",
                        "json": {
                            "apiVersion": "certificates.k8s.io/v1",
                            "kind": "PodCertificateRequest",
                            "metadata": {"name": "ax-ssh-9a4e1c2f", "namespace": "ax-system"},
                            "spec": {"signerName": "podidentity.podcert.ate.dev/identity", "serviceAccountName": "ax-server", "maxExpirationSeconds": 3600, "stubPKCS10Request": "<base64 PKCS#10 ECDSA P-256 CSR>"},
                        },
                    },
                    {
                        "from": "k8s", "to": "cli", "kind": "http", "dt": 40,
                        "method": "200 OK (X.509 SVID)",
                        "info": "Issued X.509 SVID → cached 30m (0600) + delete CSR",
                        "json": {"spiffeId": "spiffe://cluster.local/ns/ax-system/sa/ax-server", "cacheFile": "~/.ax/tunnels/router-tls/…-router-tls.json (0600)"},
                    },
                ],
            },
            {
                "title": "Stream Guest ProcessService Over mTLS",
                "desc": "The CLI port-forwards svc/atenet-router:443, sets gRPC metadata ate-target-actor: default/starter, and multiplexes StartProcess, WriteProcessInput, StreamProcessOutput, ResizeTty, and SignalProcess.",
                "msgs": [
                    {"from": "cli", "to": "router", "kind": "req", "dt": 18, "info": "mTLS gRPC StartProcess (ate-target-actor: default/starter)", "json": {"grpc": "ateenv.v1alpha.ProcessService/StartProcess", "metadata": {"ate-target-actor": "default/starter"}, "cwd": "/workspace", "tty": True}},
                    {"from": "router", "to": "runner", "kind": "req", "dt": 4, "method": "Process/StartProcess (h2c)", "info": "proxy h2c → sandbox:80 ProcessService", "json": {"service": "ateenv.v1alpha.ProcessService", "assignmentChWait": "up to 10s if racing task push"}},
                    {"from": "runner", "to": "router", "kind": "res", "dt": 15, "method": "Process/StreamProcessOutput", "info": "stdout stream + exitCode: 0", "json": {"exitCode": 0, "stdout": "app/  .ax/\\n"}},
                    {"from": "router", "to": "cli", "kind": "res", "dt": 4, "method": "Process/StreamProcessOutput", "info": "rendered in local terminal · exit 0", "json": {"exitCode": 0}},
                ],
            },
        ],
    },

    # ───────────── 5. OPERATIONS, SAFETY & ROADMAP
    {
        "id": "promote",
        "code": "Cluster Promotion",
        "name": "ax promote task from local Kind to GKE",
        "group": "production",
        "tag": "ax promote",
        "deepDive": "task-api",
        "labStep": "step-4",
        "labLabel": "GKE Lab: Promote to GKE",
        "summary": (
            "Develop a task locally with `ax local start`, then promote it — along with its bound Gateway "
            "and Workspace — to a remote GKE cluster in one command: `ax promote task <name> --to <gke-ctx> "
            "--suspend-source`. The CLI preflights the target before mutating anything so a rejected promotion "
            "leaves the target untouched."
        ),
        "facts": [
            ["Preflight first", "Reads source + target up front; refuses mismatched immutable Workspaces, same-UID self-promotion, or existing Tasks without --replace"],
            ["Gateway reuse", "If the target already has a Gateway of the same name, ax promote reuses the target's policy as-is (otherwise creates it and prints required credential URIs)"],
            ["Zero double-run", "With --suspend-source, the source Task is suspended AFTER the target Task is created and BEFORE target ResumeTask runs"],
            ["Dry-run mode", "--preflight-only prints the exact plan without modifying either cluster"],
            ["What is NOT copied", "In-sandbox filesystem state and Kubernetes Secrets referenced by credentialUri stay cluster-local"],
        ],
        "links": [
            ["cmd/ax/promote.go", BLOB_URL + "cmd/ax/promote.go"],
            ["hack/hero-demo/README.md", BLOB_URL + "hack/hero-demo/README.md"],
        ],
        "actors": [
            at("cli", 130, 295, sub="ax promote task --to gke"),
            at("server", 480, 175, sub="Local Kind ax-server"),
            at("remote", 480, 435, sub="Remote GKE ax-server"),
            at("ateapi", 830, 435, sub="GKE Substrate v1.0"),
        ],
        "zones": [
            Z_LOCAL(["cli"], "laptop CLI"),
            Z_CONTROL(["server"], "source (ax-local)"),
            Z_EXTERNAL(["remote"], "target (GKE)"),
            Z_SUBSTRATE(["ateapi"], "GKE ate-system"),
        ],
        "wires": {"cli|server": "read / suspend", "cli|remote": "preflight + create", "remote|ateapi": "pre-warm + resume"},
        "steps": [
            {
                "title": "Preflight Both Clusters (Read-Only)",
                "desc": "ax promote opens auto-tunnels to both source and target, reads Task + Workspace + Gateway on source, and checks target compatibility before making any write.",
                "msgs": [
                    {"from": "cli", "to": "server", "kind": "req", "dt": 0, "info": "GetTask + GetWorkspace + GetGateway (source)", "json": {"command": "ax promote task hero-demo-starter-task --to gke-prod --replace --suspend-source", "sourceCalls": ["GetTask", "GetWorkspace", "GetGateway"]}},
                    {"from": "cli", "to": "remote", "kind": "req", "dt": 20, "info": "Preflight GetGateway + GetWorkspace + GetTask (target)", "json": {"targetChecks": ["Gateway: reuse if exists, else create", "Workspace: must match spec if exists", "Task: UID != source UID; --replace allowed"]}},
                ],
            },
            {
                "title": "Replicate Gateway, Workspace & Task on Target",
                "desc": "The CLI creates/reuses the Gateway (printing any credentialUri reminder), creates/waits for the pre-warmed Workspace, and creates the Task on GKE (Suspended).",
                "msgs": [
                    {"from": "cli", "to": "remote", "kind": "req", "dt": 30, "info": "CreateGateway + CreateWorkspace + CreateTask (target)", "json": {"steps": ["gateway.ax.io/hero-demo-gw created (Note: provide ate-secret://...)", "workspace.ax.io/hero-demo-ws created", "task.ax.io/hero-demo-starter-task created"]}},
                    {"from": "remote", "to": "ateapi", "kind": "sub", "dt": 90, "method": "Pre-warm & CreateActor", "info": "Pre-warm Workspace Tag + CreateActor (Suspended) on GKE", "json": {"cluster": "gke-prod", "workspaceReady": True, "taskState": "Suspended"}},
                ],
            },
            {
                "title": "Suspend Source, Then Resume Target",
                "desc": "To prevent the task from running on both clusters simultaneously, --suspend-source suspends the local Task right before calling ResumeTask on GKE.",
                "msgs": [
                    {"from": "cli", "to": "server", "kind": "req", "dt": 25, "info": "SuspendTask on source (local Kind)", "json": {"grpc": "ax.v1alpha1.AX/SuspendTask", "cluster": "ax-local", "outcome": "suspended on source"}},
                    {"from": "cli", "to": "remote", "kind": "req", "dt": 35, "info": "ResumeTask on target (GKE)", "json": {"grpc": "ax.v1alpha1.AX/ResumeTask", "cluster": "gke-prod", "outcome": "Running on GKE"}},
                    {"from": "remote", "to": "cli", "kind": "res", "dt": 10, "method": "Promotion complete", "info": "task.ax.io/hero-demo-starter-task resumed on gke-prod", "json": {"state": "TASK_STATE_RUNNING"}},
                ],
            },
        ],
    },

    {
        "id": "telemetry",
        "code": "OTel & ax --trace",
        "name": "4-signal telemetry, traceparent & Substrate join",
        "group": "production",
        "tag": "OTel",
        "deepDive": "telemetry-observability",
        "labStep": "step-5",
        "labLabel": "GKE Lab: Observe & Troubleshoot",
        "summary": (
            "OpenTelemetry observability is now built directly into ax-server and the ax CLI — zero sidecars "
            "required. ax-server emits trace-correlated JSON logs, Prometheus :9090/metrics + OTLP push metrics "
            "(60s histogram buckets, peer IPs stripped, unknown gRPC methods filtered), ParentBased(10%) W3C "
            "traces, and dual-sink structured events (telemetry.Emit). `ax --trace` forces an AlwaysSample root "
            "span across CLI → ax-server → Agent Substrate."
        ),
        "facts": [
            ["4 OTel Signals", "Logs (JSON stdout w/ trace_id), Metrics (:9090/metrics + OTLP push), Traces (W3C traceparent, no baggage), Events (OTLP LogRecord or stdout JSON)"],
            ["ax --trace (#562)", "Creates AlwaysSample root span 'ax <cmd>', prints Trace ID to stderr, attaches traceparent to all RPCs, exports once (2s cap, no retry)"],
            ["Cardinality firewall", "internal/axattr keeps ax.task.id, ate.atespace, ate.actor.uid OFF metrics; 2000-series otel_metric_overflow cap + sync.OnceValue known-method guard"],
            ["Shared Substrate join", "status.actorUid (#556) + ate.atespace & ate.actor.uid join AX records with Substrate logs, events, and ateworker→atelet OTLP relay traces"],
            ["In-flight (PRs #614/#615/#665)", "Live task log streaming (AX/StreamTaskLogs reading worker pods/log without waking suspended actors) & ax.task.state_changed events"],
        ],
        "links": [
            ["docs/observability.md", BLOB_URL + "docs/observability.md"],
            ["internal/telemetry/telemetry.go", BLOB_URL + "internal/telemetry/telemetry.go"],
            ["internal/axattr/axattr.go", BLOB_URL + "internal/axattr/axattr.go"],
            ["cmd/ax/trace.go", BLOB_URL + "cmd/ax/trace.go"],
        ],
        "variants": [
            {
                "id": "shipped",
                "label": "Shipped (main)",
                "hint": "Live on ff9cf28: ax --trace → ax-server (otelgrpc + slog + :9090/metrics) → Substrate → OTel Collector",
                "actors": [
                    at("cli", 110, 295, sub="ax --trace resume task"),
                    at("server", 390, 175, sub="otelgrpc + slog + :9090"),
                    at("otel", 390, 435, sub="OTel Collector / GMP"),
                    at("ateapi", 730, 175, sub="ParentBased traceparent"),
                    at("runner", 730, 435, sub="ateworker → atelet relay"),
                ],
                "zones": [
                    Z_LOCAL(["cli"], "service.name=ax"),
                    Z_CONTROL(["server", "otel"], "ax-system + collector"),
                    Z_SUBSTRATE(["ateapi"], "ate-system"),
                    Z_SANDBOX(["runner"], "atelet OTLP sock"),
                ],
                "wires": {
                    "cli|server": "traceparent=01",
                    "cli|otel": "OTLP 2s flush",
                    "server|otel": "OTLP + :9090",
                    "server|ateapi": "traceparent",
                    "ateapi|runner": "atelet relay",
                },
                "steps": [
                    {
                        "title": "CLI Starts AlwaysSample Root Span (--trace)",
                        "desc": "startCommandTrace() starts root span 'ax resume', prints Trace ID to stderr, records a child span for tunnel resolution, and injects W3C traceparent (sampled=01, NO baggage) on every gRPC call.",
                        "msgs": [
                            {
                                "from": "cli", "to": "server", "kind": "req", "dt": 0,
                                "method": "ResumeTask (traceparent=01)",
                                "info": "gRPC ResumeTask + traceparent: 00-4bf92f35…-00f067aa…-01",
                                "json": {
                                    "command": "ax --trace resume task simple-task",
                                    "stderr": "Trace ID: 4bf92f3577b34da6a3ce929d0e0e4736",
                                    "grpcMetadata": {"traceparent": "00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01"},
                                    "baggage": "stripped (untrusted)",
                                },
                            }
                        ],
                    },
                    {
                        "title": "ax-server Measures, Logs & Propagates to Substrate",
                        "desc": "ServerStatsHandler checks sync.OnceValue(known methods), follows the caller's sampled flag (ParentBased), stamps JSON slog lines with trace_id/span_id via traceHandler, records rpc.server.call.duration (60s buckets), and propagates traceparent to Substrate.",
                        "msgs": [
                            {
                                "from": "server", "to": "otel", "kind": "note", "dt": 12,
                                "method": "slog JSON + :9090/metrics",
                                "info": "trace_id in JSON logs + rpc.server.call.duration (60s buckets)",
                                "json": {
                                    "stdoutLog": {"level": "INFO", "msg": "task successfully resumed", "trace_id": "4bf92f3577b34da6a3ce929d0e0e4736", "span_id": "a1b2c3d4e5f60708", "trace_flags": "01"},
                                    "metric": {"name": "rpc.server.call.duration", "labels": ["rpc.system.name", "rpc.method", "rpc.response.status_code"], "bucketsSec": [0.005, 0.01, 0.05, 0.1, 0.5, 1, 5, 10, 15, 20, 30, 60], "deniedClientLabels": ["server.address", "server.port"]},
                                },
                            },
                            {
                                "from": "server", "to": "ateapi", "kind": "sub", "dt": 30,
                                "method": "ResumeActor (traceparent)",
                                "info": "ClientStatsHandler forwards traceparent → Substrate Control API",
                                "json": {"rpc": "substrate.ateapi.v1.Control/ResumeActor", "propagator": "propagation.TraceContext{}", "clientSpan": "rpc.client.call.duration"},
                            },
                        ],
                    },
                    {
                        "title": "Substrate Worker Relay & CLI Single-Shot Flush",
                        "desc": "Substrate propagates traceparent into atelet/ateworker (which relays OTLP over /var/lib/ate/atelet-otlp.sock). When the command ends, cmd/ax exports endedSpans once (2s cap, retries disabled).",
                        "msgs": [
                            {
                                "from": "ateapi", "to": "runner", "kind": "sub", "dt": 45,
                                "method": "ateworker → atelet OTLP",
                                "info": "worker restore span + ate.actor.uid join key",
                                "json": {"relaySocket": "/var/lib/ate/atelet-otlp.sock", "joinAttrs": {"ate.atespace": "default", "ate.actor.uid": "9e42c1a0-3b1d-4e92-a710-21f8b0c4d190"}},
                            },
                            {
                                "from": "cli", "to": "otel", "kind": "note", "dt": 18,
                                "method": "OTLP ExportSpans (2s cap)",
                                "info": "CLI flushes endedSpans once (only if OTEL_EXPORTER_OTLP_ENDPOINT set)",
                                "json": {"serviceName": "ax", "retryEnabled": False, "shutdownTimeout": "2s (200ms on double Ctrl-C)"},
                            },
                        ],
                    },
                ],
            },
            {
                "id": "inflight",
                "label": "In-Flight: Logs (#614/#615)",
                "hint": "In-flight RFC & PRs #614/#615/#665: AX/StreamTaskLogs without waking suspended actors + ax.task.state_changed",
                "actors": [
                    at("cli", 110, 295, sub="ax logs simple-task -f"),
                    at("server", 390, 295, sub="AX/StreamTaskLogs (opt-in)"),
                    at("k8s", 690, 170, sub="K8s pods/log (timestamps=true)"),
                    at("otel", 690, 435, sub="ax.task.state_changed (#665)"),
                    at("runner", 895, 170, sub="ateworker pod (no wake!)"),
                ],
                "zones": [
                    Z_LOCAL(["cli"], "CLI stream"),
                    Z_CONTROL(["server"], "tasklogs.Source"),
                    Z_SUBSTRATE(["k8s", "otel"], "K8s API + OTel events"),
                    Z_SANDBOX(["runner"], "worker pod logs"),
                ],
                "wires": {"cli|server": "StreamTaskLogs", "server|k8s": "pods/log", "k8s|runner": "tail worker", "server|otel": "telemetry.Emit"},
                "steps": [
                    {
                        "title": "In-Flight (#614/#615): Stream Logs Without Waking Actors",
                        "desc": "Because sandboxes are untrusted (#688), AX/StreamTaskLogs never calls into the sandbox or atenet-router (which would wake a suspended actor!). Instead, tasklogs.Source tails worker pods/log via the K8s API and filters strictly by ate.actor.uid.",
                        "msgs": [
                            {
                                "from": "cli", "to": "server", "kind": "req", "dt": 0,
                                "method": "AX/StreamTaskLogs [PR #614]",
                                "info": "ax logs simple-task -f -c guest (opt-in --enable-task-logs)",
                                "json": {"pr": "google/ax#614 + #615 (in-flight)", "request": {"atespace": "default", "name": "simple-task", "follow": True, "container": "guest"}, "streamCap": "--max-task-log-streams=64"},
                            },
                            {
                                "from": "server", "to": "k8s", "kind": "http", "dt": 15,
                                "method": "GET pods/log?timestamps=true",
                                "info": "read worker pod logs w/ host timestamps, >1 MiB line skip, _sandbox excluded",
                                "json": {
                                    "adapter": "internal/tasklogs.Source (Phase 1 K8s pods/log -> Phase 2 substrate#2043)",
                                    "defenses": ["timestamps=true (host clock, untrusted guest 'time' ignored)", "strict ate.actor.uid match (substrate#4112)", ">1 MiB line skip (substrate#3534)", "ResponseHeaderTimeout=0 for quiet workers", "exclude gVisor _sandbox container by default"],
                                },
                            },
                            {
                                "from": "server", "to": "cli", "kind": "res", "dt": 20,
                                "method": "StreamTaskLogsResponse",
                                "info": "normalized log chunks → clean EOF on Suspend",
                                "json": {"entries": [{"hostTimestamp": "2026-12-04T16:12:01Z", "container": "guest", "message": "All 42 tests passed."}], "onSuspend": "body close + drain + clean EOF"},
                            },
                        ],
                    },
                    {
                        "title": "In-Flight (#665): Committed-Write State Events",
                        "desc": "PR #665 calls telemetry.Emit(ctx, ax.task.state_changed, …) strictly after committed store writes so observability never emits phantom transitions on rolled-back writes.",
                        "msgs": [
                            {
                                "from": "server", "to": "otel", "kind": "note", "dt": 15,
                                "method": "ax.task.state_changed [PR #665]",
                                "info": "OTLP LogRecord (or stdout JSON fallback via telemetry.Emit)",
                                "json": {"eventName": "ax.task.state_changed", "attributes": {"ate.atespace": "default", "ate.actor.uid": "9e42c1a0-…", "ax.task.id": "7d1a…", "ax.task.name": "simple-task", "ax.task.residency": "running"}},
                            }
                        ],
                    },
                ],
            },
        ],
    },

    {
        "id": "guardrails",
        "code": "Security & Guardrails",
        "name": "7 failure modes & security boundaries in AX",
        "group": "production",
        "tag": "7 guardrails",
        "deepDive": "gateway-model-api",
        "labStep": "step-1",
        "labLabel": "GKE Lab: Dataplane V2",
        "summary": (
            "AX and Agent Substrate enforce strict trust boundaries so untrusted agent code cannot reach "
            "ax-server, forge egress destinations, corrupt snapshots, or delete resources in use. Step through "
            "the 7 guardrails every AX operator and developer hits — with the exact wire error and fix."
        ),
        "facts": [
            ["1. Tag-only image", "Substrate rejects :latest / :v1 — spec.profile.image and AX_RUNNER_VOLUME_IMAGE MUST be pinned by @sha256 digest"],
            ["2. Untrusted sandbox (#688)", "NetworkPolicy blocks ate.dev/worker-pool and atenet-egress from ax-server; no sandbox holds control-plane credentials"],
            ["3. Gateway deny rules", "ax apply rejects hostname '*', IP literals, localhost, and tlsPassthrough without ports; missing ax.io/credential=true returns 403"],
            ["4. Resources limits only", "spec.profile.resources.requests is rejected; set limits only (cpu < 1000 cores, memory > 0)"],
            ["5. Reserved name & debug", "Task names cannot start with ax-ws-setup-; ax ssh is refused unless spec.debug: true"],
            ["6. Missing WorkerPool", "ax apply succeeds (Suspended), but ax resume fails with ResourceExhausted until a gVisor WorkerPool is READY"],
            ["7. Bound delete & config cap", "DeleteWorkspace/DeleteGateway fail while any Task binds them (#801); spec.config <=16 KiB, Task YAML <=31 KiB (plaintext!)"],
        ],
        "links": [
            ["SECURITY.md", BLOB_URL + "SECURITY.md"],
            ["deploy/ax-server.yaml", BLOB_URL + "deploy/ax-server.yaml"],
            ["internal/apivalidation/gateway.go", BLOB_URL + "internal/apivalidation/gateway.go"],
            ["internal/apivalidation/task.go", BLOB_URL + "internal/apivalidation/task.go"],
        ],
        "actors": [
            at("cli", 130, 295, sub="ax apply / resume / delete"),
            at("server", 465, 295, sub="apivalidation + NetworkPolicy"),
            at("ateapi", 825, 175, sub="Substrate admission"),
            at("runner", 825, 430, sub="untrusted sandbox"),
        ],
        "zones": [
            Z_LOCAL(["cli"], "client"),
            Z_CONTROL(["server"], "ax-system"),
            Z_SUBSTRATE(["ateapi"], "Substrate"),
            Z_SANDBOX(["runner"], "WorkerPool"),
        ],
        "wires": {"cli|server": "gRPC", "server|ateapi": "Template / Resume", "runner|server": "NetworkPolicy DENY"},
        "steps": [
            {
                "title": "1. Tag-Only Image Rejected (@sha256 Required)",
                "desc": "Mutable tags like :latest or :v1 break snapshot reproducibility across nodes. Both AX startup (--runner-volume-image) and Substrate ActorTemplate creation require @sha256 digests.",
                "msgs": [
                    {"from": "cli", "to": "server", "kind": "req", "dt": 0, "info": "CreateTask (image: python:3.12-slim)", "json": {"grpc": "ax.v1alpha1.AX/CreateTask", "spec": {"profile": {"image": "python:3.12-slim"}}}},
                    {"from": "ateapi", "to": "server", "kind": "err", "dt": 14, "info": "InvalidArgument: image must be pinned by @sha256 digest", "json": {"code": "InvalidArgument", "message": "container.image must be pinned by digest (@sha256:...)", "fix": "Resolve via `crane digest python:3.12-slim` or `docker buildx imagetools inspect`"}},
                ],
            },
            {
                "title": "2. Sandbox → ax-server Blocked by NetworkPolicy (#688)",
                "desc": "ax-server currently has no caller auth, so deploy/ax-server.yaml deploys a NetworkPolicy denying ingress from ate.dev/worker-pool pods and app=atenet-egress. Sandboxes can never talk to ax-server.",
                "msgs": [
                    {"from": "runner", "to": "server", "kind": "err", "dt": 30, "method": "NetworkPolicy DROP", "info": "sandbox attempt to call ax-server:8080 dropped by CNI", "json": {"policy": "NetworkPolicy ax-system/ax-server", "blockedSelectors": ["ate.dev/worker-pool DoesNotExist", "app NotIn [atenet-egress]"], "requirement": "CNI must enforce NetworkPolicy (e.g. GKE Dataplane V2)"}},
                ],
            },
            {
                "title": "3. Gateway Wildcard / IP / Localhost Rejected",
                "desc": "ValidateCustom_GatewaySpec_Egress rejects `*`, IP addresses (including numeric last-label hostnames), `localhost` / `*.localhost`, and `tlsPassthrough` without explicit ports.",
                "msgs": [
                    {"from": "cli", "to": "server", "kind": "req", "dt": 30, "info": "CreateGateway (hostnames: ['*'] or '169.254.169.254')", "json": {"grpc": "ax.v1alpha1.AX/CreateGateway", "egress": [{"https": {"hostnames": ["*", "169.254.169.254", "localhost"]}}]}},
                    {"from": "server", "to": "cli", "kind": "err", "dt": 4, "info": "InvalidArgument: denied egress hostname", "json": {"code": "InvalidArgument", "validator": "internal/apivalidation/gateway.go", "reasons": ["'*' matches hosts inside the cluster", "IP addresses cannot be used, name the host instead", "'localhost' would reach the egress gateway's localhost"]}},
                ],
            },
            {
                "title": "4. Bound Workspace / Gateway Delete Refused (#801)",
                "desc": "Deleting a Workspace or Gateway while any Task references it fails with FailedPrecondition (enforced via exclusive Lock + findTask()).",
                "msgs": [
                    {"from": "cli", "to": "server", "kind": "req", "dt": 30, "info": "DeleteGateway (hero-demo-gw still bound by starter-task)", "json": {"grpc": "ax.v1alpha1.AX/DeleteGateway", "name": "hero-demo-gw"}},
                    {"from": "server", "to": "cli", "kind": "err", "dt": 5, "info": "FailedPrecondition: gateway still bound by task 'starter-task'", "json": {"code": "FailedPrecondition", "message": "gateway \"hero-demo-gw\" in atespace \"default\" is still bound by task \"starter-task\""}},
                ],
            },
            {
                "title": "5. Reserved Prefix, debug: false, Config Cap & WorkerPool",
                "desc": "Task names starting with ax-ws-setup- are rejected; resources.requests is forbidden; spec.config >16 KiB or YAML >31 KiB fails; ax ssh needs debug: true; and ax resume needs a READY WorkerPool.",
                "msgs": [
                    {"from": "cli", "to": "server", "kind": "req", "dt": 30, "info": "CreateTask (ax-ws-setup-foo / requests / >31 KiB YAML)", "json": {"checks": ["prefix 'ax-ws-setup-' reserved for setup actors", "spec.profile.resources.requests unsupported", "MaxTaskConfigSize = 16 KiB, MaxTaskYAMLSize = 31 KiB", "spec.debug defaults to false"]}},
                    {"from": "ateapi", "to": "server", "kind": "err", "dt": 12, "info": "ResourceExhausted: no free workers available", "json": {"code": "ResourceExhausted", "fix": "kubectl apply -f examples/workerpool.yaml and wait for READY"}},
                ],
            },
        ],
    },

    {
        "id": "roadmap",
        "code": "2027 Roadmap",
        "name": "StreamTaskLogs, ForkTask, AgentService & SPIFFE",
        "group": "production",
        "tag": "2027",
        "deepDive": "control-plane",
        "labStep": "step-0",
        "labLabel": "Start 03 GKE Lab",
        "summary": (
            "Gateway egress, pre-warmed Workspace snapshots, shared Profile templates, ax-runner-volume, "
            "ax local/install/promote, and core OpenTelemetry (traces, metrics, JSON logs, events, --trace) "
            "have all landed on main! Next up: live task log streaming (PRs #614/#615), committed-write state "
            "events (#665), ForkTask (#669/#670), AgentService (#816), per-task SPIFFE identity, and idle auto-suspend."
        ),
        "facts": [
            ["Already shipped on main", "Gateway + credential injection, Workspace pre-warm snapshots, shared ax-* templates, ax-runner-volume, OTel + ax --trace, ax local/install/promote"],
            ["In-flight observability", "AX/StreamTaskLogs & ax logs -f (#614/#615) + ax.task.state_changed events (#665)"],
            ["Stateful ForkTask (#669/#670)", "Fork a running or suspended Task's snapshot into parallel speculative branches"],
            ["AgentService (#816)", "First-class Agent specification (harness, instructions, tools, model) and multi-turn steering protocols"],
            ["Enterprise governance", "Per-task SPIFFE X.509-SVIDs, API authn/authz, idle auto-suspend for density, FinOps attribution & trajectory export"],
        ],
        "links": [
            ["docs/roadmap.md", BLOB_URL + "docs/roadmap.md"],
            ["docs/observability.md", BLOB_URL + "docs/observability.md"],
            ["SECURITY.md", BLOB_URL + "SECURITY.md"],
        ],
        "actors": [
            at("cli", 125, 295, sub="ax logs -f / ax fork"),
            at("server", 435, 180, sub="StreamTaskLogs + ForkTask"),
            at("otel", 435, 430, sub="state_changed + trajectories"),
            at("ateapi", 805, 180, sub="BranchActor + IdleSuspend"),
            at("runner", 805, 430, sub="SPIFFE SVID + AgentService"),
        ],
        "zones": [
            Z_LOCAL(["cli"], "CLI"),
            Z_CONTROL(["server", "otel"], "control plane + OTel"),
            Z_SUBSTRATE(["ateapi"], "Substrate"),
            Z_SANDBOX(["runner"], "SPIFFE sandbox"),
        ],
        "wires": {"cli|server": "gRPC", "server|otel": "OTLP events", "server|ateapi": "Fork / Auto-Suspend", "ateapi|runner": "SPIFFE SVID"},
        "steps": [
            {
                "title": "Live Log Streaming & State Events (#614, #615, #665)",
                "desc": "Stream guest stdout/stderr live via AX/StreamTaskLogs without waking suspended actors, paired with committed-write ax.task.state_changed OTLP events.",
                "msgs": [
                    {"from": "cli", "to": "server", "kind": "req", "dt": 0, "info": "ax logs starter -f (PRs #614/#615)", "json": {"grpc": "ax.v1alpha1.AX/StreamTaskLogs", "status": "In-flight PRs #614 & #615"}},
                    {"from": "server", "to": "otel", "kind": "note", "dt": 15, "info": "telemetry.Emit(ax.task.state_changed) [PR #665]", "json": {"event": "ax.task.state_changed", "status": "In-flight PR #665"}},
                ],
            },
            {
                "title": "Stateful ForkTask & AgentService (#669, #816)",
                "desc": "Fork a checkpointed task into N speculative branches from the exact same rootfs/workspace snapshot, and steer multi-turn agents via AgentService.",
                "msgs": [
                    {"from": "server", "to": "ateapi", "kind": "sub", "dt": 60, "method": "ForkTask / BranchActor", "info": "Fork starter → starter-opt-a, starter-opt-b (#669/#670)", "json": {"parent": "default/starter", "branches": ["default/starter-opt-a", "default/starter-opt-b"]}},
                    {"from": "ateapi", "to": "runner", "kind": "sub", "dt": 45, "method": "SPIFFE SVID + AgentService", "info": "Per-task X.509-SVID + multi-turn steering (#816)", "json": {"identity": "spiffe://cluster.local/ns/default/task/starter", "idleAutoSuspend": "reclaim CPU/RAM on inactivity"}},
                ],
            },
        ],
    },
]


VERSIONS = [
    ["v0.3.1", "v0.3\nRedis"],
    ["241bc4d", "Nov ’26\nEnv"],
    ["ff9cf28", "Dec ’26\nmain"],
    ["roadmap", "2027\nNext"],
]

TM_SINCE = {
    "locking": "241bc4d",
    "prewarm": "ff9cf28",
    "gateway": "ff9cf28",
    "promote": "ff9cf28",
    "telemetry": "ff9cf28",
}

TM = {
    "create": {
        "v0.3.1": {
            "summary": (
                "In AX v0.3.1 (before direct execution + PostgreSQL), ax-server did not call Agent Substrate "
                "directly. CreateTask pushed an event onto a Redis Stream (XADD ax:tasks), consumed asynchronously "
                "by a separate ax-controller Deployment."
            ),
            "actors": [
                at("cli", 145, 295, sub="ax apply -f task.yaml"),
                at("server", 465, 185, sub="ax-server (API only)"),
                at("redis", 465, 430, sub="Redis Streams queue"),
                at("ateapi", 820, 295, sub="ax-controller → Substrate"),
            ],
            "zones": [
                Z_LOCAL(["cli"], "client"),
                Z_CONTROL(["server", "redis"], "v0.3 queue"),
                Z_SUBSTRATE(["ateapi"], "Substrate"),
            ],
            "wires": {"cli|server": "gRPC", "server|redis": "XADD", "redis|ateapi": "XREADGROUP → reconcile"},
            "steps": [
                {
                    "title": "Enqueue on Redis Stream (Legacy)",
                    "dep": "Removed when ax-controller and Redis were replaced by direct execution in ax-server under PostgreSQL leases.",
                    "desc": "ax-server appended a reconcile event to Redis Streams instead of calling Substrate synchronously.",
                    "msgs": [
                        {"from": "cli", "to": "server", "kind": "req", "dt": 0, "info": "CreateTask (test)", "json": {"grpc": "ax.v1alpha1.AX/CreateTask", "name": "test"}},
                        {"from": "server", "to": "redis", "kind": "note", "dt": 5, "method": "XADD ax:tasks", "info": "XADD ax:tasks * task default/test", "json": {"redis": "XADD ax:tasks * kind Task atespace default name test"}},
                        {"from": "server", "to": "cli", "kind": "res", "dt": 4, "method": "CreateTaskResponse (Pending)", "info": "Pending async controller", "json": {"status": {"phase": "Pending"}}},
                    ],
                },
                {
                    "title": "Async ax-controller Reconcile",
                    "dep": "Replaced by synchronous TaskManager.Create inside ax-server.",
                    "desc": "A separate ax-controller pod read from the consumer group and provisioned the actor asynchronously.",
                    "msgs": [
                        {"from": "redis", "to": "ateapi", "kind": "sub", "dt": 200, "method": "XREADGROUP → CreateActor", "info": "XREADGROUP → CreateActor", "json": {"consumerGroup": "ax-controllers"}},
                    ],
                },
            ],
            "diff": [
                "Required running both Redis and a separate ax-controller Deployment",
                "Substrate admission errors surfaced asynchronously after ax apply returned",
                "Replaced by direct-execution ax-server + PostgreSQL distributed leases",
            ],
        },
        "241bc4d": {
            "summary": (
                "In Nov '26 (241bc4d), CreateTask saved a Pending row in PostgreSQL BEFORE calling Substrate, "
                "built a per-task template <task>-tmpl-<8hex> with AX_TASK_YAML and AX_WORKSPACE_YAML baked into "
                "container env vars, and required /usr/local/bin/ax-task-runner baked into every image."
            ),
            "diff": [
                "Per-task template <task>-tmpl-<8hex> (replaced by shared profile template ax-<16hex> in #586)",
                "AX_TASK_YAML & AX_WORKSPACE_YAML baked in env (replaced by outside-in POST /runner/v1alpha1/task in #688/#700)",
                "Saved Pending row before Substrate call (replaced by create-before-store + rollback in #761)",
                "No ax-runner-volume mount: every custom image had to bake /usr/local/bin/ax-task-runner",
            ],
        },
        "roadmap": {
            "diff": [
                "ForkTask (#669/#670) creates tasks directly from another task's checkpointed snapshot",
                "Per-task SPIFFE X.509-SVID identity issued on Actor creation",
                "Emits committed-write ax.task.state_changed OTLP event (#665)",
            ],
        },
    },
    "resume": {
        "241bc4d": {
            "diff": [
                "Raced direct http://<workerIP>:80/readyz against http://atenet-router/readyz (removed in #700: router mTLS only)",
                "Did not push Task YAML on resume (spec was baked into container env vars)",
                "Stored workerIp and phase in TaskStatus (dropped in #707/#756)",
            ],
        },
    },
    "locking": {
        "241bc4d": {
            "diff": [
                "Single-column PRIMARY KEY (key) with exclusive locks only (no shared RLock)",
                "Used single INSERT ... ON CONFLICT (key) DO UPDATE without pg_advisory_xact_lock",
                "Upgraded in #617 to PRIMARY KEY (key, token) + mode IN ('S', 'X') for concurrent RLock('workspace') & RLock('gateway')",
            ],
        },
    },
    "runner": {
        "241bc4d": {
            "diff": [
                "Binary lived at /usr/local/bin/ax-task-runner baked inside each image (now mounted RO at /opt/ax/ax-runner from ax-runner-volume)",
                "Ran commands as root instead of dropping privileges to UID/GID 1000 (#637/#688)",
                "Read AX_TASK_YAML from env instead of receiving POST /runner/v1alpha1/task",
            ],
        },
    },
    "ssh": {
        "241bc4d": {
            "diff": [
                "Submitted certificates.k8s.io/v1alpha1 PodCertificateRequest with pkixPublicKey (now v1/v1beta1 stubPKCS10Request on K8s 1.36+)",
                "Cached router client cert only in memory (now persisted at ~/.ax/tunnels/router-tls/ with 30m TTL + cluster fingerprint)",
            ],
        },
    },
}

EXTRA = {
    "overview": {
        "next": [
            "Live task log streaming (AX/StreamTaskLogs & ax logs -f, PRs #614/#615)",
            "Committed-write ax.task.state_changed OTLP events (PR #665) & ForkTask (#669)",
        ],
        "wip": [
            ["StreamTaskLogs (PR #614 / #615)", "In-Flight", REPO_URL + "/pull/614"],
            ["State Events (PR #665)", "In-Flight", REPO_URL + "/pull/665"],
            ["ForkTask (PR #669 / #670)", "In-Flight", REPO_URL + "/pull/669"],
        ],
    },
    "telemetry": {
        "wip": [
            ["StreamTaskLogs Server (#614)", "In-Flight", REPO_URL + "/pull/614"],
            ["ax logs -f CLI (#615)", "In-Flight", REPO_URL + "/pull/615"],
            ["ax.task.state_changed (#665)", "In-Flight", REPO_URL + "/pull/665"],
        ],
    },
    "gateway": {
        "next": [
            "Inbound ingress rules on GatewaySpec once upstream Agent Substrate settles per-actor vs. per-atespace ingress (substrate#431)",
        ],
    },
}

WHATS_NEXT = [
    ["02 · Code Deep Dive", "Go, Protobuf & SQL walkthroughs across all 6 subsystems", "#deep-dive/control-plane"],
    ["03 · GKE Lab", "Deploy Substrate v1.0 + AX on GKE 1.37+ and run examples", "#gke-lab/step-0"],
    ["Official Repository", f"github.com/google/ax @ {SPEC} (Apache-2.0)", REPO_URL],
    ["Agent Substrate v1.0", "github.com/agent-substrate/substrate", SUBSTRATE_URL],
]

GROUP_HEAD = {
    "foundations": "1 · Foundations",
    "lifecycle": "2 · Resource lifecycle",
    "sandbox": "3 · Inside the sandbox",
    "networking": "4 · Networking & access",
    "production": "5 · Operations, safety & roadmap",
}

RISKS = {
    "digest": {
        "title": "Mutable image tag rejected",
        "text": "Agent Substrate checkpoints and restores rootfs + volume state. A mutable tag like :latest could resolve to a different image layer on resume. Always pin @sha256.",
    },
    "untrusted": {
        "title": "Untrusted sandbox trust boundary (#688)",
        "text": "Everything inside a Task sandbox (including ax-runner) is untrusted. NetworkPolicy blocks worker pods and atenet-egress from reaching ax-server; all control and telemetry flows outside-in.",
    },
    "debug": {
        "title": "Guest ProcessService attack surface",
        "text": "Setting spec.debug: true exposes ateenv.v1alpha.ProcessService and FileSystemService on port 80. Keep debug: false (the default) for production tasks.",
    },
    "secrets": {
        "title": "Zero secrets in spec.config or env",
        "text": "Task.spec.config and spec.env are stored in plain text and returned by GetTask. Inject real API keys outside the sandbox via Gateway effects.replaceHeaders + ate-secret://.",
    },
    "symlink": {
        "title": "Symlink traversal defense",
        "text": "Because /workspace holds untrusted repo contents, SetupWorkspace uses os.Lstat (markerLinked), chownTree skips symlinks, and launcher-done uses os.OpenRoot + asDirOwner.",
    },
    "fencing": {
        "title": "Best-effort lease renewal without fencing",
        "text": "If Postgres is unreachable for longer than LockTTL (30s), a lease can expire mid-RPC. Renewal logs the loss and token-checked DELETE prevents clobbering the next holder.",
    },
    "cardinality": {
        "title": "Metric cardinality firewall",
        "text": "High-cardinality identity attributes (ax.task.id, ate.atespace, ate.actor.uid, peer IPs) are strictly barred from metrics. Unknown gRPC methods are filtered via sync.OnceValue and series cap at 2000.",
    },
}

PLAIN = {
    "overview|Declare & Apply": "Write a small YAML manifest naming your image, workspace, and optional gateway, then run `ax apply`. The CLI sends a typed gRPC call to ax-server.",
    "overview|Provision First, Then Store (Suspended)": "ax-server resolves a shared ActorTemplate mounting /opt/ax/ax-runner, creates and suspends the Actor on Substrate, and only then saves the row in Postgres.",
    "overview|Resume & Outside-In Push via atenet-router": "Running `ax resume` wakes a gVisor worker and pushes Task + Workspace YAML outside-in through atenet-router mTLS—the sandbox never holds control-plane credentials.",
    "overview|Inspect via ax ssh & Suspend to Zero Compute": "Inspect live sandboxes over mTLS with `ax ssh`, and checkpoint rootfs + /workspace with `ax suspend` to pay zero compute while idle.",
}


def build_wire_payload():
    lessons_out = []
    for l in LESSONS:
        item = dict(l)
        if l["id"] in EXTRA:
            item.update(EXTRA[l["id"]])
        lessons_out.append(item)
    return {
        "spec": SPEC,
        "repo": REPO_URL,
        "blob": BLOB_URL,
        "substrate": SUBSTRATE_URL,
        "actors": ACTORS,
        "lessons": lessons_out,
        "versions": VERSIONS,
        "tmSince": TM_SINCE,
        "tm": TM,
        "whatsNext": WHATS_NEXT,
        "groupHead": GROUP_HEAD,
        "risks": RISKS,
        "plain": PLAIN,
    }
