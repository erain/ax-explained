"""Mode 2 (Code Deep Dive) dataset — Core architecture, APIs, sandbox runtime & telemetry internals."""

BLOB = "https://github.com/google/ax/blob/main/"
REPO = "https://github.com/google/ax"
SUBSTRATE_BLOB = "https://github.com/agent-substrate/substrate/blob/v1.0.0/"

SYSTEM_ARCH_SVG = """<svg viewBox="0 0 920 338" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="AX End-to-End System Architecture across 4 Trust Zones">
  <defs>
    <marker id="sys-arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M0 0L10 5L0 10z" class="td-ah"/>
    </marker>
  </defs>
  <!-- 4 Trust Zones -->
  <rect x="10" y="14" width="164" height="310" rx="12" class="td-zone"/>
  <text x="22" y="34" class="td-zlabel">DEVELOPER CLI</text>
  <rect x="192" y="14" width="228" height="310" rx="12" class="td-zone td-z-pink"/>
  <text x="206" y="34" class="td-zlabel td-pink">AX-SYSTEM (CONTROL PLANE)</text>
  <rect x="438" y="14" width="230" height="310" rx="12" class="td-zone td-z-green"/>
  <text x="452" y="34" class="td-zlabel td-green">ATE-SYSTEM (SUBSTRATE V1.0)</text>
  <rect x="686" y="14" width="224" height="310" rx="12" class="td-zone td-z-amber"/>
  <text x="700" y="34" class="td-zlabel td-amber">GVISOR SANDBOX (UNTRUSTED)</text>

  <!-- Zone 1: CLI -->
  <rect x="22" y="54" width="140" height="114" rx="8" class="td-box"/>
  <text x="92" y="76" text-anchor="middle" class="td-title">ax CLI</text>
  <text x="92" y="94" text-anchor="middle" class="td-sub">cmd/ax</text>
  <text x="92" y="110" text-anchor="middle" class="td-sub">apply / resume / ssh</text>
  <text x="92" y="126" text-anchor="middle" class="td-sub">promote / install</text>
  <text x="92" y="142" text-anchor="middle" class="td-sub">ax --trace (OTel)</text>
  <text x="92" y="158" text-anchor="middle" class="td-sub">internal/tunnel</text>

  <rect x="22" y="196" width="140" height="110" rx="8" class="td-box"/>
  <text x="92" y="218" text-anchor="middle" class="td-title">~/.ax/tunnels</text>
  <text x="92" y="236" text-anchor="middle" class="td-sub">auto port-forward</text>
  <text x="92" y="252" text-anchor="middle" class="td-sub">router-tls/ (30m)</text>
  <text x="92" y="268" text-anchor="middle" class="td-sub">PodCertRequest v1</text>
  <text x="92" y="284" text-anchor="middle" class="td-sub">ClusterTrustBundle</text>

  <!-- Zone 2: ax-system -->
  <rect x="206" y="54" width="200" height="122" rx="8" class="td-box td-accent"/>
  <text x="306" y="76" text-anchor="middle" class="td-title">ax-server</text>
  <text x="306" y="94" text-anchor="middle" class="td-sub">:8080 h2c gRPC + /healthz</text>
  <text x="306" y="110" text-anchor="middle" class="td-sub">:9090 /metrics (Prom)</text>
  <text x="306" y="126" text-anchor="middle" class="td-sub">apivalidation (k8s gen)</text>
  <text x="306" y="142" text-anchor="middle" class="td-sub">TaskManager + Workspace</text>
  <text x="306" y="158" text-anchor="middle" class="td-sub">Direct execution (no CRDs)</text>

  <rect x="206" y="202" width="200" height="104" rx="8" class="td-box"/>
  <text x="306" y="224" text-anchor="middle" class="td-title">PostgreSQL (pgx)</text>
  <text x="306" y="242" text-anchor="middle" class="td-sub">tasks · workspaces (jsonb)</text>
  <text x="306" y="258" text-anchor="middle" class="td-sub">gateways · models (jsonb)</text>
  <text x="306" y="274" text-anchor="middle" class="td-sub">locks (key, token, S / X)</text>
  <text x="306" y="290" text-anchor="middle" class="td-sub">pg_advisory_xact_lock</text>

  <!-- Zone 3: ate-system -->
  <rect x="452" y="54" width="202" height="74" rx="8" class="td-box"/>
  <text x="553" y="76" text-anchor="middle" class="td-title">ate-api-server</text>
  <text x="553" y="94" text-anchor="middle" class="td-sub">Actors · Templates · Tags</text>
  <text x="553" y="110" text-anchor="middle" class="td-sub">EgressPolicy · GCS Snaps</text>

  <rect x="452" y="142" width="202" height="74" rx="8" class="td-box"/>
  <text x="553" y="164" text-anchor="middle" class="td-title">atenet-router :443</text>
  <text x="553" y="182" text-anchor="middle" class="td-sub">mTLS SPIFFE allowlist</text>
  <text x="553" y="198" text-anchor="middle" class="td-sub">ate-target-actor + wake</text>

  <rect x="452" y="230" width="202" height="76" rx="8" class="td-box"/>
  <text x="553" y="252" text-anchor="middle" class="td-title">atenet-egress</text>
  <text x="553" y="270" text-anchor="middle" class="td-sub">Default-deny allowlist</text>
  <text x="553" y="286" text-anchor="middle" class="td-sub">ate-secret:// header swap</text>

  <!-- Zone 4: gVisor Sandbox -->
  <rect x="700" y="54" width="196" height="106" rx="8" class="td-box"/>
  <text x="798" y="76" text-anchor="middle" class="td-title">/opt/ax/ax-runner</text>
  <text x="798" y="94" text-anchor="middle" class="td-sub">PID 1 RO image volume</text>
  <text x="798" y="110" text-anchor="middle" class="td-sub">:80 push + debug gRPC</text>
  <text x="798" y="126" text-anchor="middle" class="td-sub">127.0.0.1:8099 metadata</text>
  <text x="798" y="142" text-anchor="middle" class="td-sub">Drops to UID/GID 1000</text>

  <rect x="700" y="176" width="196" height="64" rx="8" class="td-box"/>
  <text x="798" y="198" text-anchor="middle" class="td-title">Agent + /workspace</text>
  <text x="798" y="216" text-anchor="middle" class="td-sub">/run/ax/{goal,config,mcp}</text>
  <text x="798" y="230" text-anchor="middle" class="td-sub">Zero real secrets inside</text>

  <rect x="700" y="254" width="196" height="52" rx="8" class="td-box td-warn"/>
  <text x="798" y="275" text-anchor="middle" class="td-title td-amber">Trust Boundary #688</text>
  <text x="798" y="293" text-anchor="middle" class="td-sub">NetworkPolicy DENY → ax</text>

  <!-- Data Flows -->
  <line x1="162" y1="98" x2="203" y2="98" class="td-edge td-edge-hi" marker-end="url(#sys-arr)"/>
  <text x="183" y="88" text-anchor="middle" class="td-lbl">gRPC</text>
  <line x1="306" y1="176" x2="306" y2="199" class="td-edge" marker-end="url(#sys-arr)" marker-start="url(#sys-arr)"/>
  <line x1="406" y1="90" x2="449" y2="90" class="td-edge td-edge-hi" marker-end="url(#sys-arr)"/>
  <text x="428" y="80" text-anchor="middle" class="td-lbl">API</text>
  <line x1="406" y1="150" x2="449" y2="176" class="td-edge td-edge-hi" marker-end="url(#sys-arr)"/>
  <text x="429" y="148" text-anchor="middle" class="td-lbl">mTLS</text>
  <line x1="654" y1="166" x2="697" y2="112" class="td-edge td-edge-hi" marker-end="url(#sys-arr)"/>
  <text x="677" y="143" text-anchor="middle" class="td-lbl">:80</text>
  <line x1="700" y1="220" x2="657" y2="262" class="td-edge td-edge-dash" marker-end="url(#sys-arr)"/>
  <text x="678" y="236" text-anchor="middle" class="td-lbl">TLS</text>
</svg>"""

TELEMETRY_ARCH_SVG = """<svg viewBox="0 0 920 330" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="AX + Agent Substrate End-to-End Telemetry Architecture">
  <defs>
    <marker id="td-arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M0 0L10 5L0 10z" class="td-ah"/>
    </marker>
  </defs>
  <!-- Zones -->
  <rect x="10" y="14" width="168" height="298" rx="12" class="td-zone"/>
  <text x="24" y="34" class="td-zlabel">DEVELOPER CLI</text>
  <rect x="196" y="14" width="230" height="298" rx="12" class="td-zone td-z-pink"/>
  <text x="210" y="34" class="td-zlabel td-pink">AX-SYSTEM (CONTROL PLANE)</text>
  <rect x="444" y="14" width="224" height="298" rx="12" class="td-zone td-z-green"/>
  <text x="458" y="34" class="td-zlabel td-green">ATE-SYSTEM + WORKERS</text>
  <rect x="686" y="14" width="224" height="298" rx="12" class="td-zone td-z-blue"/>
  <text x="700" y="34" class="td-zlabel td-blue">GKE OBSERVABILITY</text>

  <!-- CLI Box -->
  <rect x="24" y="64" width="140" height="92" rx="8" class="td-box"/>
  <text x="94" y="88" text-anchor="middle" class="td-title">ax --trace</text>
  <text x="94" y="106" text-anchor="middle" class="td-sub">service.name=ax</text>
  <text x="94" y="122" text-anchor="middle" class="td-sub">AlwaysSample root</text>
  <text x="94" y="138" text-anchor="middle" class="td-sub">2s single-shot flush</text>

  <!-- Untrusted Sandbox Note -->
  <rect x="24" y="198" width="140" height="96" rx="8" class="td-box td-warn"/>
  <text x="94" y="220" text-anchor="middle" class="td-title td-amber">Trust Invariant</text>
  <text x="94" y="238" text-anchor="middle" class="td-sub">Sandboxes untrusted</text>
  <text x="94" y="254" text-anchor="middle" class="td-sub">Zero control creds</text>
  <text x="94" y="270" text-anchor="middle" class="td-sub">NetworkPolicy deny</text>
  <text x="94" y="284" text-anchor="middle" class="td-sub">Outside-in only #688</text>

  <!-- ax-server Box -->
  <rect x="212" y="54" width="198" height="122" rx="8" class="td-box"/>
  <text x="311" y="76" text-anchor="middle" class="td-title">ax-server</text>
  <text x="311" y="94" text-anchor="middle" class="td-sub">:8080 h2c gRPC (otelgrpc)</text>
  <text x="311" y="110" text-anchor="middle" class="td-sub">:9090 /metrics (Prom + Go)</text>
  <text x="311" y="126" text-anchor="middle" class="td-sub">ParentBased(10%) traces</text>
  <text x="311" y="142" text-anchor="middle" class="td-sub">JSON slog + trace_id</text>
  <text x="311" y="158" text-anchor="middle" class="td-sub">telemetry.Emit() events</text>

  <!-- Cardinality Firewall -->
  <rect x="212" y="200" width="198" height="94" rx="8" class="td-box td-accent"/>
  <text x="311" y="222" text-anchor="middle" class="td-title">internal/axattr</text>
  <text x="311" y="240" text-anchor="middle" class="td-sub">Join: ate.atespace</text>
  <text x="311" y="256" text-anchor="middle" class="td-sub">Join: ate.actor.uid</text>
  <text x="311" y="274" text-anchor="middle" class="td-sub td-amber">OFF metrics · 2000 cap</text>

  <!-- Substrate boxes -->
  <rect x="460" y="54" width="192" height="96" rx="8" class="td-box"/>
  <text x="556" y="76" text-anchor="middle" class="td-title">ate-api-server</text>
  <text x="556" y="94" text-anchor="middle" class="td-sub">ParentBased traceparent</text>
  <text x="556" y="110" text-anchor="middle" class="td-sub">ate.actor.lifecycle.*</text>
  <text x="556" y="126" text-anchor="middle" class="td-sub">ate.workerpool.workers</text>
  <text x="556" y="140" text-anchor="middle" class="td-sub">ate.actor.state_changed</text>

  <rect x="460" y="182" width="192" height="112" rx="8" class="td-box"/>
  <text x="556" y="204" text-anchor="middle" class="td-title">ateworker + atelet</text>
  <text x="556" y="222" text-anchor="middle" class="td-sub">atelet-otlp.sock relay</text>
  <text x="556" y="238" text-anchor="middle" class="td-sub">ate.actor.restore.dur</text>
  <text x="556" y="254" text-anchor="middle" class="td-sub">atenet.router.route.dur</text>
  <text x="556" y="270" text-anchor="middle" class="td-sub">pods/log (ate.actor.uid)</text>
  <text x="556" y="284" text-anchor="middle" class="td-sub td-pink">StreamTaskLogs #614</text>

  <!-- Backends -->
  <rect x="702" y="54" width="192" height="68" rx="8" class="td-box"/>
  <text x="798" y="76" text-anchor="middle" class="td-title">GKE Managed OTel</text>
  <text x="798" y="94" text-anchor="middle" class="td-sub">OTLP/gRPC :4317</text>
  <text x="798" y="110" text-anchor="middle" class="td-sub">Cloud Trace + Events</text>

  <rect x="702" y="140" width="192" height="68" rx="8" class="td-box"/>
  <text x="798" y="162" text-anchor="middle" class="td-title">GMP / Monitoring</text>
  <text x="798" y="180" text-anchor="middle" class="td-sub">PodMonitoring :9090</text>
  <text x="798" y="196" text-anchor="middle" class="td-sub">PromQL &amp; SLO Alerts</text>

  <rect x="702" y="226" width="192" height="68" rx="8" class="td-box"/>
  <text x="798" y="248" text-anchor="middle" class="td-title">Cloud Logging</text>
  <text x="798" y="266" text-anchor="middle" class="td-sub">stdout JSON + trace_id</text>
  <text x="798" y="282" text-anchor="middle" class="td-sub">Join on ate.actor.uid</text>

  <!-- Arrows -->
  <line x1="164" y1="100" x2="209" y2="100" class="td-edge td-edge-hi" marker-end="url(#td-arr)"/>
  <text x="186" y="92" text-anchor="middle" class="td-lbl">W3C</text>
  <line x1="410" y1="95" x2="457" y2="95" class="td-edge td-edge-hi" marker-end="url(#td-arr)"/>
  <text x="434" y="87" text-anchor="middle" class="td-lbl">gRPC</text>
  <line x1="556" y1="150" x2="556" y2="179" class="td-edge" marker-end="url(#td-arr)"/>
  <line x1="652" y1="88" x2="699" y2="88" class="td-edge td-edge-hi" marker-end="url(#td-arr)"/>
  <line x1="652" y1="218" x2="699" y2="176" class="td-edge" marker-end="url(#td-arr)"/>
  <line x1="652" y1="260" x2="699" y2="260" class="td-edge" marker-end="url(#td-arr)"/>
  <path d="M 410 128 C 435 128, 430 166, 460 166 L 699 166" class="td-edge td-edge-dash" fill="none" marker-end="url(#td-arr)"/>
</svg>"""


SECTIONS = [
    # ──────────────────────────────────────────────────────────────────────────
    # SECTION 1: CONTROL PLANE, VALIDATION & POSTGRES LEASES
    # ──────────────────────────────────────────────────────────────────────────
    {
        "id": "control-plane",
        "navTitle": "Control Plane & Leases",
        "kicker": "Section 1 · Architecture & Storage",
        "title": "Control Plane, Declarative Validation & S/X Postgres Leases",
        "lead": (
            "AX intentionally avoids Kubernetes Custom Resource Definitions (CRDs) and background controller "
            "loops. Instead, ax-server is a direct-execution h2c gRPC server backed by PostgreSQL protojson "
            "tables, generated Kubernetes declarative validation, and reader-writer distributed leases."
        ),
        "wireLesson": "locking",
        "wireLabel": "Wire Studio: Shared RLock & Leases",
        "labStep": "step-3",
        "labLabel": "GKE Lab: Deploy AX on GKE",
        "blocks": [
            {
                "type": "svg",
                "title": "AX End-to-End System Architecture: 4 Trust Zones & Wire Boundaries",
                "caption": "ax-server executes directly against PostgreSQL and Agent Substrate v1.0 with zero CRDs, while sandboxes remain untrusted and unreachable from control-plane APIs (#688).",
                "svg": SYSTEM_ARCH_SVG,
            },
            {
                "type": "table",
                "title": "Codebase & Binary Map (github.com/google/ax @ ff9cf28)",
                "headers": ["Directory / Package", "Role", "Key Entry Points"],
                "rows": [
                    ["cmd/ax", "Developer CLI binary", "apply, get, describe, resume, suspend, ssh, promote, install, local, --trace"],
                    ["cmd/ax-server", "Control-plane gRPC server", ":8080 h2c gRPC + /healthz, :9090 Prometheus /metrics, flag validation"],
                    ["cmd/ax-runner + runner/", "In-sandbox PID 1 binary", "Mounted RO at /opt/ax; AwaitPush, UID 1000 drop, /run/ax/* launcher contract"],
                    ["pkg/apis/v1alpha1", "Protobuf API contract", "ax.proto (19 RPCs), task.proto, workspace.proto, gateway.proto, model.proto"],
                    ["internal/server + apivalidation", "gRPC handlers & validation", "Create-before-store, lockBound[T], split-state overlay, k8s generated validators"],
                    ["internal/controller + substrate", "Substrate orchestration", "TaskManager, WorkspaceManager, profile hashing, actorhttp.go router mTLS push"],
                    ["internal/store/postgres + lock", "Persistence & leases", "Protojson jsonb tables, S/X leases via pg_advisory_xact_lock + 10s renewal"],
                    ["internal/metadata", "Sandbox HTTP/h2c server", "Port 80 multiplexer (assignmentCh race guard) + 127.0.0.1:8099 loopback"],
                    ["internal/tunnel + install", "CLI tunnels & installer", "Auto port-forward, router_tls.go PodCertificateRequest, ax install & ax local"],
                    ["internal/telemetry + axattr", "OpenTelemetry plumbing", "4-signal OTel providers, cardinality firewall, slog traceHandler, Emit()"],
                ],
            },
            {
                "type": "callout",
                "tone": "info",
                "title": "Single Binary, Dual Listeners, Zero Sidecars",
                "body": (
                    "`cmd/ax-server/main.go` boots a single Go binary with two HTTP servers: `:8080` multiplexes "
                    "unencrypted HTTP/2 (`h2c`) gRPC traffic (`ax.v1alpha1.AX`) with `/healthz`, while `:9090` "
                    "(`--metrics-addr`) serves Prometheus `/metrics` independently so liveness probes and API traffic "
                    "never compete with metric scrapes. Startup fails fast if `--runner-volume-image` is not pinned "
                    "by `@sha256` digest or `--router-url` lacks `http://`/`https://`."
                ),
            },
            {
                "type": "text",
                "heading": "1. Server Bootstrap & Dependency Wiring",
                "body": (
                    "Rather than reconciling asynchronous Kubernetes Custom Resources, `ax-server` wires the "
                    "PostgreSQL store/locker, Substrate gRPC client, `WorkspaceManager`, `TaskManager`, and gRPC "
                    "service directly inside `main()`. Requests run synchronously under scoped leases and return "
                    "immediate, typed admission or Substrate errors."
                ),
            },
            {
                "type": "code",
                "title": "Server Bootstrap & Wiring (h2c gRPC + Prometheus :9090 + Substrate OTel Client)",
                "file": "cmd/ax-server/main.go",
                "url": BLOB + "cmd/ax-server/main.go#L82-L185",
                "lang": "go",
                "code": r"""logger := slog.New(telemetry.NewLogHandler(
	slog.NewJSONHandler(os.Stdout, &slog.HandlerOptions{Level: slog.LevelInfo}),
))
slog.SetDefault(logger)

if err := validateRunnerVolumeImage(runnerVolumeImage); err != nil {
	slog.Error("invalid runner volume image", "error", err)
	os.Exit(1)
}
if err := validateRouterURL(routerURL); err != nil {
	slog.Error("invalid router URL", "error", err)
	os.Exit(1)
}

tel, err := telemetry.Init(context.Background(), "ax-server")
// ...
subClient, err := substrate.NewClientWithOptions(substrate.ClientOptions{
	Target:      substrateEndpoint,
	Authority:   substrateAuthority,
	TokenFile:   substrateTokenFile,
	CAFile:      substrateCAFile,
}, grpc.WithStatsHandler(telemetry.ClientStatsHandler()))

manager := controller.NewTaskManager(subClient)
manager.RunnerVolumeImage = runnerVolumeImage
manager.RouterURL = routerURL
manager.GatewayStore = backend
workspaces := controller.NewWorkspaceManager(subClient, controller.WorkspaceManagerOptions{
	Locker:      backend,
	Store:       backend,
	SetupRunner: controller.NewHTTPSetupRunner(routerURL),
	RunnerImage: runnerVolumeImage,
})
manager.WorkspaceManager = workspaces
srv := server.NewServer(backend, manager, server.Options{
	Locker:           backend,
	WorkspaceManager: workspaces,
})

httpServer := &http.Server{Addr: listenAddr, Handler: srv.Handler()}
httpServer.Protocols = new(http.Protocols)
httpServer.Protocols.SetHTTP1(true)
httpServer.Protocols.SetUnencryptedHTTP2(true)

// Separate listener for Prometheus /metrics (:9090)
if metricsAddr != "" {
	mux := http.NewServeMux()
	mux.Handle("GET /metrics", tel.MetricsHandler())
	metricsServer = &http.Server{Addr: metricsAddr, Handler: mux, ReadHeaderTimeout: 10 * time.Second}
}""",
            },
            {
                "type": "text",
                "heading": "2. Schema-Free Protojson Storage & S/X Leases",
                "body": (
                    "Each of the four resource kinds (`tasks`, `workspaces`, `gateways`, `models`) is stored as a "
                    "`jsonb` column keyed by `(atespace, name)` with a `saved_at` index for deterministic pagination. "
                    "In PR #617, `locks` evolved from an exclusive-only `PRIMARY KEY (key)` table to a reader-writer "
                    "lease table `PRIMARY KEY (key, token)` with `mode IN ('S', 'X')`. Multiple shared `'S'` locks "
                    "coexist (e.g., concurrent `CreateTask` calls binding the same Workspace/Gateway), while an "
                    "exclusive `'X'` lock (e.g., `DeleteWorkspace`) waits until every `'S'` and `'X'` lease releases or expires."
                ),
            },
            {
                "type": "code",
                "title": "PostgreSQL Schema — Protojson Resources & Composite-PK S/X Leases",
                "file": "internal/store/postgres/schema.sql",
                "url": BLOB + "internal/store/postgres/schema.sql#L7-L55",
                "lang": "sql",
                "code": r"""CREATE TABLE IF NOT EXISTS tasks (
    atespace text        NOT NULL,
    name     text        NOT NULL,
    data     jsonb       NOT NULL,
    saved_at timestamptz NOT NULL,
    PRIMARY KEY (atespace, name)
);
CREATE INDEX IF NOT EXISTS tasks_atespace_saved_at_idx
    ON tasks (atespace, saved_at DESC, name);

-- Same shape for workspaces, gateways, and models.

-- Reader-writer leases: multiple 'S' rows coexist; 'X' excludes all rows.
CREATE TABLE IF NOT EXISTS locks (
    key        text        NOT NULL,
    token      text        NOT NULL,
    mode       text        NOT NULL DEFAULT 'X' CHECK (mode IN ('S', 'X')),
    expires_at timestamptz NOT NULL,
    PRIMARY KEY (key, token)
);""",
            },
            {
                "type": "text",
                "heading": "3. Advisory Transaction Locks & Background Renewal",
                "body": (
                    "Holding session-level `pg_advisory_lock` across a 45-second Substrate snapshot restore would pin "
                    "pooled `pgx` connections. Instead, `tryAcquire()` holds `pg_advisory_xact_lock` only for the "
                    "sub-millisecond conflict check + insert, while a background goroutine renews the row every "
                    "`LockTTL/3` (10s) using Postgres `clock_timestamp()`."
                ),
            },
            {
                "type": "code",
                "title": "Sub-Millisecond Advisory Xact Lock + Background Lease Renewal",
                "file": "internal/store/postgres/lock.go",
                "url": BLOB + "internal/store/postgres/lock.go#L135-L246",
                "lang": "go",
                "code": r"""// tryAcquire atomically purges expired leases and inserts a new S/X lease row.
// Session-level pg_advisory_lock is NOT held across slow Substrate RPCs (which
// would pin pooled connections); pg_advisory_xact_lock serializes only this
// sub-millisecond READ COMMITTED transaction.
func (s *Store) tryAcquire(ctx context.Context, key, token string, mode lockMode) (bool, error) {
	var acquired bool
	err := pgx.BeginFunc(ctx, s.pool, func(tx pgx.Tx) error {
		if _, err := tx.Exec(ctx,
			`SELECT pg_advisory_xact_lock(hashtext('ax:lock'), hashtext($1))`, key); err != nil {
			return err
		}
		if _, err := tx.Exec(ctx,
			`DELETE FROM locks WHERE key = $1 AND expires_at <= clock_timestamp()`, key); err != nil {
			return err
		}
		conflictSQL := `SELECT EXISTS (SELECT 1 FROM locks WHERE key = $1)`
		if mode == lockModeShared {
			conflictSQL = `SELECT EXISTS (SELECT 1 FROM locks WHERE key = $1 AND mode = 'X')`
		}
		var blocked bool
		if err := tx.QueryRow(ctx, conflictSQL, key).Scan(&blocked); err != nil {
			return err
		}
		if blocked {
			return nil
		}
		_, err := tx.Exec(ctx, `
			INSERT INTO locks (key, token, mode, expires_at)
			VALUES ($1, $2, $3, clock_timestamp() + $4 * interval '1 millisecond')`,
			key, token, string(mode), s.ttlMillis())
		acquired = (err == nil)
		return err
	})
	return acquired, err
}

// renew extends expires_at every LockTTL/3 (10s) using Postgres clock_timestamp().
// On unlock, DELETE FROM locks WHERE key = $1 AND token = $2 ensures an expired
// holder can never delete a newer holder's lease.
func (s *Store) renew(ctx context.Context, key, token string) {
	interval := max(s.opts.LockTTL/3, time.Millisecond)
	ticker := time.NewTicker(interval)
	defer ticker.Stop()
	for {
		select {
		case <-ctx.Done():
			return
		case <-ticker.C:
		}
		renewCtx, cancel := context.WithTimeout(ctx, interval)
		tag, err := s.pool.Exec(renewCtx, `
			UPDATE locks SET expires_at = clock_timestamp() + $3 * interval '1 millisecond'
			WHERE key = $1 AND token = $2`, key, token, s.ttlMillis())
		cancel()
		if err == nil && tag.RowsAffected() == 0 {
			slog.Error("lock lease lost before release", "key", key)
			return
		}
	}
}""",
            },
        ],
    },

    # ──────────────────────────────────────────────────────────────────────────
    # SECTION 2: TASK API IMPLEMENTATION
    # ──────────────────────────────────────────────────────────────────────────
    {
        "id": "task-api",
        "navTitle": "Task API Implementation",
        "kicker": "Section 2 · Core Resource",
        "title": "Task API: Create-Before-Store, Split-State & Outside-In Push",
        "lead": (
            "The Task API (`GetTask`, `ListTasks`, `CreateTask`, `ResumeTask`, `SuspendTask`, `DeleteTask`) "
            "bridges PostgreSQL and Agent Substrate with four subtle invariants: 1:1 `TaskState`/`ActorState` "
            "split-state overlay, create-before-store with rollback, content-addressed shared profile templates, "
            "and outside-in YAML push exclusively through `atenet-router:443` mTLS."
        ),
        "wireLesson": "create",
        "wireLabel": "Wire Studio: CreateTask & ResumeTask",
        "labStep": "step-4",
        "labLabel": "GKE Lab: Run Task Examples",
        "blocks": [
            {
                "type": "table",
                "title": "Task RPC Matrix (ax.v1alpha1.AX — Locks, Substrate & Postgres)",
                "headers": ["RPC", "Lock Held", "Substrate Calls", "Postgres Write"],
                "rows": [
                    ["GetTask", "None", "GetActor (overlays actor, actorUid, state, Ready)", "Read-only"],
                    ["ListTasks", "None", "1× ListActors per atespace in page (O(1) batch)", "Read-only (size+1 pagination)"],
                    ["CreateTask", "Lock(task) + RLock(ws, gw)", "EnsureActorTemplate, EnsureActorFromTag, SuspendActor, EgressPolicy", "INSERT via storedStatus() AFTER Substrate succeeds (#761)"],
                    ["ResumeTask", "Lock(task)", "GetActor, optional RevertActor, ResumeActor + router POST /task & /readyz", "Clears deleteTime if set; sets WorkspaceReady"],
                    ["SuspendTask", "Lock(task)", "SuspendActor (SIGTERM → 10s → SIGKILL, ROOTFS checkpoint)", "Clears deleteTime if set"],
                    ["DeleteTask", "Lock(task)", "DeleteActor (preserves shared ax-* profile templates)", "Stamps metadata.deleteTime, then DELETE row"],
                ],
            },
            {
                "type": "text",
                "heading": "1. Task Proto Contract & 1:1 TaskState",
                "body": (
                    "`TaskState` mirrors Substrate's `ActorState` enum numbers 1..7 identically (`8..199` reserved for "
                    "future Substrate states) and is intentionally stripped before every PostgreSQL write so stored "
                    "rows never drift from live runtime state."
                ),
            },
            {
                "type": "code",
                "title": "Task Proto Contract — 1:1 TaskState & Live actor_uid",
                "file": "pkg/apis/v1alpha1/task.proto",
                "url": BLOB + "pkg/apis/v1alpha1/task.proto#L39-L143",
                "lang": "proto",
                "code": r"""message TaskSpec {
  Profile profile = 1;               // whole-profile precedence (never field-merged w/ Workspace)
  repeated string commands = 2;      // empty + goal.text => invokes /usr/local/bin/ax-launcher
  repeated EnvVar env = 3;
  WorkspaceRef workspace = 4;        // optional mount path (default /workspace)
  bool debug = 5;                    // opt-in Guest ProcessService for `ax ssh`
  google.protobuf.Struct config = 6; // opaque runner config (<= 16 KiB JSON, plaintext!)
  Goal goal = 7;
  GatewayRef gateway = 8;            // absent => zero external network access
  string session_id = 9;             // defaults to metadata.uid on CreateTask
}

// Aligned 1:1 with Substrate's ActorState names & numbers; never stored in Postgres.
enum TaskState {
  reserved 8 to 199;
  TASK_STATE_UNSPECIFIED = 0;
  TASK_STATE_RESUMING    = 1;
  TASK_STATE_RUNNING     = 2;
  TASK_STATE_SUSPENDING  = 3;
  TASK_STATE_SUSPENDED   = 4;
  TASK_STATE_CRASHED     = 5;
  TASK_STATE_DELETING    = 6;
  TASK_STATE_REVERTING   = 7;
}

message TaskStatus {
  string actor = 1;
  string actor_uid = 2;              // live Substrate UID (ate.actor.uid in telemetry)
  ObjectRef ate_template = 3;        // stored: e.g. ax-5c9e71a20b4f8810
  repeated Condition conditions = 4; // WorkspaceReady stored; Ready computed live
  TaskState state = 5;               // live from Substrate
  repeated string resolved_argv = 6;
}""",
            },
            {
                "type": "text",
                "heading": "2. Create-Before-Store & Generic RLock Guards (`lockBound`)",
                "body": (
                    "Earlier AX versions saved a `Pending` row before calling Substrate, which risked leaving "
                    "broken tasks behind on Substrate admission errors. In PR #761, `CreateTask` provisions, "
                    "suspends, and binds the Gateway on Substrate FIRST. Only once the Actor exists does "
                    "`saveNewTask` take shared `RLock` leases on the bound Workspace and Gateway via the generic "
                    "`lockBound[T]` helper, verifying neither was deleted concurrently (`live.Uid == bound.Uid`), "
                    "and rolling back via `deleteFailedCreate` (with `context.WithoutCancel`) on any failure."
                ),
            },
            {
                "type": "code",
                "title": "CreateTask, saveNewTask & Generic lockBound RLock Guard",
                "file": "internal/server/server.go",
                "url": BLOB + "internal/server/server.go#L247-L324",
                "lang": "go",
                "code": r"""// 1. Provision ActorTemplate, Actor (from warm Tag), Suspend, and bind Gateway FIRST.
if err := s.taskManager.Create(ctx, task, workspace, gateway); err != nil {
	s.deleteFailedCreate(ctx, task)
	return nil, substrateError(err, "provisioning task on substrate")
}
// 2. Assign server-owned UID, timestamps, and default sessionId, then persist.
now := timestamppb.Now()
task.Metadata.CreateTime, task.Metadata.UpdateTime = now, now
task.Metadata.Uid = uuid.NewString()
if task.Spec.SessionId == "" {
	task.Spec.SessionId = task.Metadata.Uid
}
if err := s.saveNewTask(ctx, task, workspace, gateway); err != nil {
	s.deleteFailedCreate(ctx, task)
	return nil, err
}
s.applyActor(ctx, task)
return task, nil

// lockBound takes a shared 'S' lock on the bound Workspace or Gateway and verifies
// its UID matches so DeleteWorkspace/DeleteGateway cannot race with saveNewTask.
func lockBound[T interface{ GetMetadata() *v1alpha1.ObjectMeta }](
	ctx context.Context, s *Server, kind, atespace string, bound T,
	get func(ctx context.Context, atespace, name string) (T, error),
) (func(), error) {
	name := bound.GetMetadata().GetName()
	if name == "" {
		return func() {}, nil
	}
	unlock, err := s.locker.RLock(ctx, kind, atespace, name)
	if err != nil {
		return nil, status.Errorf(codes.Aborted, "locking %s %s/%s: %v", kind, atespace, name, err)
	}
	live, err := get(ctx, atespace, name)
	if err == nil && live.GetMetadata().GetUid() == bound.GetMetadata().GetUid() {
		return unlock, nil
	}
	unlock()
	return nil, status.Errorf(codes.FailedPrecondition,
		"%s %q in atespace %q was deleted while the task was created", kind, name, atespace)
}""",
            },
            {
                "type": "text",
                "heading": "3. Split-State Projection & O(1) ListTasks Overlay",
                "body": (
                    "Every write passes through `storedStatus()` to strip live Substrate fields, while reads overlay "
                    "live state via `applyActor()` or `listTasks()` (grouping page rows by `atespace` so listing "
                    "50 tasks costs a single `ListActors` RPC instead of 50)."
                ),
            },
            {
                "type": "code",
                "title": "Split-State Projection: storedStatus(), setActorStatus() & O(1) listTasks()",
                "file": "internal/server/server.go",
                "url": BLOB + "internal/server/server.go#L495-L662",
                "lang": "go",
                "code": r"""// storedStatus strips all Substrate-owned runtime fields before every Postgres write.
func storedStatus(st *v1alpha1.TaskStatus) *v1alpha1.TaskStatus {
	out := &v1alpha1.TaskStatus{}
	if st != nil {
		out = proto.Clone(st).(*v1alpha1.TaskStatus)
	}
	out.Actor = ""
	out.ActorUid = ""
	out.State = v1alpha1.TaskState_TASK_STATE_UNSPECIFIED
	conds := out.Conditions[:0]
	for _, c := range out.Conditions {
		if c.GetType() != v1alpha1.ConditionReady {
			conds = append(conds, c)
		}
	}
	out.Conditions = conds
	return out
}

// listTasks avoids N+1 Substrate RPCs by making exactly ONE ListActors call per atespace.
func (s *Server) listTasks(ctx context.Context, atespace string, limit, offset int64) ([]*v1alpha1.Task, error) {
	tasks, err := s.store.ListTasks(ctx, atespace, limit, offset)
	if err != nil {
		return tasks, err
	}
	byAtespace := make(map[string][]*v1alpha1.Task)
	for _, t := range tasks {
		ns := t.GetMetadata().GetAtespace()
		byAtespace[ns] = append(byAtespace[ns], t)
	}
	for ns, group := range byAtespace {
		actors, err := s.substrate.ListActors(ctx, ns)
		byName := make(map[string]*ateapipb.Actor, len(actors))
		for _, a := range actors {
			byName[a.GetMetadata().GetName()] = a
		}
		for _, t := range group {
			setActorStatus(t, byName[t.GetMetadata().GetName()], err)
		}
	}
	return tasks, nil
}""",
            },
            {
                "type": "text",
                "heading": "4. Shared Profile Templates & Outside-In Router Push",
                "body": (
                    "Instead of creating one `ActorTemplate` per Task, `profile.templateName()` hashes `(image, "
                    "runnerImage, cpu, memory, fidelity)` into a shared `ax-<16hex>` template mounting "
                    "`ax-runner-volume` read-only at `/opt/ax`. Because templates hold zero per-task env vars, "
                    "`TaskManager.Resume()` pushes Task + Workspace YAML outside-in over `atenet-router:443` mTLS."
                ),
            },
            {
                "type": "code",
                "title": "Shared Profile Template Hashing + Read-Only Runner Volume & Trust Bundle",
                "file": "internal/controller/profile.go & internal/substrate/client.go",
                "url": BLOB + "internal/substrate/client.go#L333-L392",
                "lang": "go",
                "code": r"""// internal/controller/profile.go — content-addressed shared ActorTemplate name:
func (p profile) templateName(runnerImage string) string {
	h := sha256.New()
	_, _ = fmt.Fprintf(h, "%s\x00%s\x00%d\x00%d\x00%s",
		p.image, runnerImage, p.cpuMillicores, p.memoryBytes, p.snapshotFidelity.String())
	return "ax-" + hex.EncodeToString(h.Sum(nil)[:8]) // e.g. "ax-5c9e71a20b4f8810"
}

// internal/substrate/client.go — BuildActorTemplate runs /opt/ax/ax-runner from
// a read-only OCI image volume so ANY plain image works with zero AX binaries baked in.
Containers: []*ateapipb.Container{{
	Name:    "guest",
	Image:   image,
	Command: []string{path.Join(v1alpha1.RunnerMountPath, "ax-runner")}, // /opt/ax/ax-runner
	WakeupProbe: &ateapipb.WakeupProbe{
		HttpGet: &ateapipb.HttpGetAction{Path: "/readyz", Port: 80},
	},
	SecurityContext: &ateapipb.SecurityContext{
		Capabilities: &ateapipb.Capabilities{Add: []string{"SETUID", "SETGID", "CHOWN"}},
	},
	VolumeMounts: []*ateapipb.VolumeMount{
		{Name: "workspace", MountPath: "/workspace"},
		{Name: "egress-trust-bundle", MountPath: "/run/ate/egress-trust-bundle"},
		{Name: RunnerVolumeName, MountPath: "/opt/ax"},
	},
}},
Volumes: []*ateapipb.Volume{
	{Name: "workspace", DurableDir: &ateapipb.DurableDirVolumeSource{}},
	{Name: "egress-trust-bundle", SystemInfo: &ateapipb.SystemInfoVolumeSource{
		DataSources: []*ateapipb.SystemInfoDataSource{{
			TrustBundle: &ateapipb.TrustBundleDataSource{
				Names: []string{"egress-mitm.ate.dev", "system-roots.ate.dev"},
				Path:  "trust-bundle.pem",
			},
		}},
	}},
	{Name: RunnerVolumeName, Image: &ateapipb.ImageVolumeSource{Reference: runnerVolumeImage}},
}""",
            },
            {
                "type": "code",
                "title": "Outside-In Push via atenet-router mTLS (actorhttp.go)",
                "file": "internal/controller/actorhttp.go",
                "url": BLOB + "internal/controller/actorhttp.go#L51-L122",
                "lang": "go",
                "code": r"""// actorRequest is the ONLY way ax-server reaches a sandbox: port 80 via atenet-router.
func actorRequest(ctx context.Context, client *http.Client, routerURL, atespace, actor, method, path string, body []byte) (int, string, error) {
	if routerURL == "" {
		return 0, "", errNoRouter
	}
	req, err := http.NewRequestWithContext(ctx, method, routerURL+path, bytes.NewReader(body))
	if err != nil {
		return 0, "", err
	}
	if len(body) > 0 {
		req.Header.Set("Content-Type", "application/yaml")
	}
	req.Header.Set("ate-target-actor", atespace+"/"+actor)
	resp, err := client.Do(req) // mTLS client cert from /run/podidentity.podcert.ate.dev/
	if err != nil {
		return 0, "", err
	}
	reply, _ := io.ReadAll(io.LimitReader(resp.Body, maxRunnerReplyBytes))
	_ = resp.Body.Close()
	return resp.StatusCode, strings.TrimSpace(string(reply)), nil
}

// pushToRunner retries 5xx/network errors until pollCtx (15s), but stops immediately on 4xx.
func pushToRunner(ctx context.Context, client *http.Client, routerURL, atespace, actor, path string, body []byte, interval time.Duration) error {
	for {
		code, reply, err := actorRequest(ctx, client, routerURL, atespace, actor, http.MethodPost, path, body)
		switch {
		case err == nil && code >= 200 && code < 300:
			return nil
		case err == nil && code >= 400 && code < 500:
			return fmt.Errorf("runner rejected %s: HTTP %d: %s", path, code, reply)
		case errors.Is(err, errNoRouter):
			return err
		}
		select {
		case <-ctx.Done():
			return fmt.Errorf("pushing %s to actor %s/%s: %w", path, atespace, actor, ctx.Err())
		case <-time.After(interval):
		}
	}
}""",
            },
        ],
    },

    # ──────────────────────────────────────────────────────────────────────────
    # SECTION 3: WORKSPACE API IMPLEMENTATION
    # ──────────────────────────────────────────────────────────────────────────
    {
        "id": "workspace-api",
        "navTitle": "Workspace API & Pre-Warming",
        "kicker": "Section 3 · Immutable Snapshots",
        "title": "Workspace API: Immutability, Setup Actors & Double-Checked Snapshot Tags",
        "lead": (
            "Workspaces shifted from mutable `UpdateWorkspace` to immutable `CreateWorkspace` backed by "
            "pre-warmed Agent Substrate snapshot Tags. When a Workspace declares `spec.setup` or `spec.profile`, "
            "`WorkspaceManager.Prepare` materializes it once inside a least-privilege ephemeral setup actor "
            "so hundreds of tasks can boot warm in seconds."
        ),
        "wireLesson": "prewarm",
        "wireLabel": "Wire Studio: Workspace Pre-Warming",
        "labStep": "step-4",
        "labLabel": "GKE Lab: Pre-Warm Workspace",
        "blocks": [
            {
                "type": "table",
                "title": "Workspace Lock Order & Snapshot Tag Resolution Paths",
                "headers": ["Operation", "Lock Acquisition Order", "Substrate Interaction", "Concurrency Behavior"],
                "rows": [
                    ["CreateWorkspace (new)", "Lock('workspace') → Lock('workspace-tag')", "Setup actor + Suspend(SYNC) + CreateTag + DeleteActor", "Serializes setup per workspace; transitions Preparing → Ready"],
                    ["CreateWorkspace (same spec)", "Lock('workspace')", "None if Phase == Ready", "Idempotent no-op without needing setup.gateway to still exist"],
                    ["CreateTask (warm Tag hit)", "None during GetTag check", "GetTag sees SNAPSHOT_STORAGE_STATE_COMPLETED", "Fast-path hit — skips setup actor & workspace locks"],
                    ["CreateTask (custom profile miss)", "RLock('workspace') → Lock('workspace-tag')", "verifyLiveWorkspace(), double-check Tag, run setup actor once", "Distinct custom profiles build in parallel; identical profiles coalesce"],
                    ["DeleteWorkspace", "Lock('workspace') (exclusive 'X')", "Deletes ws-<16hex(uid)>-* Tags after verifying 0 bound tasks", "Waits for all RLock('workspace') holders; fails if any Task binds it"],
                ],
            },
            {
                "type": "text",
                "heading": "1. Immutable CreateWorkspace & Spec Equality",
                "body": (
                    "`saveOrLoadWorkspace()` compares incoming manifests against existing Postgres rows via "
                    "`workspaceSpecEqual()`. Re-applying an identical Ready Workspace returns unchanged; modifying "
                    "any field returns `FailedPrecondition`, preserving snapshot immutability."
                ),
            },
            {
                "type": "code",
                "title": "Immutable CreateWorkspace & Idempotent Spec Comparison",
                "file": "internal/server/workspace.go",
                "url": BLOB + "internal/server/workspace.go#L115-L147",
                "lang": "go",
                "code": r"""func (s *Server) saveOrLoadWorkspace(ctx context.Context, ws *v1alpha1.Workspace, prewarmEnabled bool) (*v1alpha1.Workspace, *v1alpha1.Gateway, error) {
	atespace, wsName := ws.Metadata.Atespace, ws.Metadata.Name
	existing, err := s.store.GetWorkspace(ctx, atespace, wsName)
	if err == nil {
		if !workspaceSpecEqual(existing.GetSpec(), ws.GetSpec()) {
			return nil, nil, status.Errorf(codes.FailedPrecondition,
				"workspace %s/%s already exists and is immutable", atespace, wsName)
		}
		if existing.GetStatus().GetPhase() == v1alpha1.WorkspacePhaseFailed {
			return nil, nil, status.Errorf(codes.FailedPrecondition,
				"workspace %s/%s failed setup (%s); delete and recreate it",
				atespace, wsName, existing.GetStatus().GetLastSetupError())
		}
		// Already Ready => idempotent no-op without needing setup.gateway to still exist.
		if existing.GetStatus().GetPhase() != v1alpha1.WorkspacePhasePreparing {
			return existing, nil, nil
		}
	}
	setupGateway, err := s.lookupSetupGateway(ctx, atespace, ws.GetSpec())
	// ...
	if prewarmEnabled {
		ws.Status = &v1alpha1.WorkspaceStatus{Phase: v1alpha1.WorkspacePhasePreparing}
	}
	return ws, setupGateway, s.store.SaveWorkspace(ctx, ws)
}""",
            },
            {
                "type": "text",
                "heading": "2. Two-Level Lock Hierarchy & Lazy Profile-Override Coalescing",
                "body": (
                    "What happens if 10 tasks bind the same Workspace but override `spec.profile` with a different "
                    "custom image at the exact same moment? `EnsureSnapshotTag` checks for a completed Tag fast-path "
                    "first (`isTagCompleted` requires `SNAPSHOT_STORAGE_STATE_COMPLETED`), then acquires two locks "
                    "in strict order: (1) shared `RLock(\"workspace\")` (allowing distinct custom profiles to build "
                    "in parallel while blocking `DeleteWorkspace`), verifying existence/UID/Ready via "
                    "`verifyLiveWorkspace()`; then (2) exclusive `Lock(\"workspace-tag\")` so only 1 of the 10 tasks "
                    "runs a setup actor while the other 9 wait and reuse the completed Tag."
                ),
            },
            {
                "type": "code",
                "title": "EnsureSnapshotTag — Fast Path, Double-Checked Locks & Setup Actor Lifecycle",
                "file": "internal/controller/workspace.go",
                "url": BLOB + "internal/controller/workspace.go#L79-L505",
                "lang": "go",
                "code": r"""// Deterministic RFC 1123 Tag name (<= 58 chars): "ws-<16hex(uid)>-<16hex(tpl)>-r1"
func WorkspaceTagName(workspaceUID, templateName string, revision uint64) string {
	tplSum := sha256.Sum256([]byte(templateName))
	return fmt.Sprintf("%s%x-r%d", WorkspaceTagPrefix(workspaceUID), tplSum[:8], revision)
}

func (m *WorkspaceManager) ensureSnapshotTag(ctx context.Context, ws *v1alpha1.Workspace, prof *v1alpha1.Profile, setupGateway *v1alpha1.Gateway, holdWorkspaceRLock bool) (string, error) {
	// Fast path (warm hit): return immediately if COMPLETED Tag already exists.
	tagName := WorkspaceTagName(wsUID, templateName, initialSnapshotRevision)
	if tag, err := m.client.GetTag(ctx, atespace, tagName); err == nil && isTagCompleted(tag) {
		return tagName, nil
	}
	// Cold miss: coordinate with DeleteWorkspace via shared RLock, then coalesce builders.
	if holdWorkspaceRLock {
		wsUnlock, err := m.locker.RLock(ctx, "workspace", atespace, wsName)
		if err != nil {
			return "", err
		}
		defer wsUnlock()
		if err := m.verifyLiveWorkspace(ctx, atespace, wsName, wsUID); err != nil {
			return "", err
		}
	}
	unlock, err := m.locker.Lock(ctx, "workspace-tag", atespace, tagName)
	if err != nil {
		return "", err
	}
	defer unlock()
	// Double-check after lock: reuse completed Tag or purge stranded PENDING Tag...
	return tagName, m.buildSnapshotWithSetupActor(ctx, ws, atespace, templateName, tagName, setupGateway)
}

func (m *WorkspaceManager) buildSnapshotWithSetupActor(ctx context.Context, ws *v1alpha1.Workspace, atespace, templateName, tagName string, setupGateway *v1alpha1.Gateway) error {
	actorName, _ := newSetupActorName(ws.GetMetadata().GetUid()) // "ax-ws-setup-<16hex>-<nonce>"
	defer func() {
		cleanupCtx, cancel := context.WithTimeout(context.Background(), 15*time.Second)
		defer cancel()
		_ = m.client.DeleteActor(cleanupCtx, atespace, actorName)
	}()
	_, _ = m.client.EnsureActor(ctx, atespace, actorName, atespace, templateName)
	if setupGateway != nil {
		// Scoped strictly to this ephemeral setup actor — never inherited by task actors.
		_ = m.client.EnsureActorEgressPolicy(ctx, atespace, actorName, setupGateway.GetSpec().GetEgress())
	}
	_, _, _ = m.client.ResumeActor(ctx, atespace, actorName)
	_ = m.setup.RunSetup(ctx, atespace, actorName, ws)                 // POST /runner/v1alpha1/setup
	_ = m.client.SuspendActorAndWaitForSnapshot(ctx, atespace, actorName) // DURABILITY_MODE_SYNCHRONOUS
	_, err := m.client.CreateTag(ctx, atespace, tagName, actorName)
	return err
}""",
            },
        ],
    },

    # ──────────────────────────────────────────────────────────────────────────
    # SECTION 4: GATEWAY & MODEL API IMPLEMENTATION
    # ──────────────────────────────────────────────────────────────────────────
    {
        "id": "gateway-model-api",
        "navTitle": "Gateway & Model APIs",
        "kicker": "Section 4 · Egress Security & LLM Bindings",
        "title": "Gateway & Model APIs: Zero-Secret Egress & Validation",
        "lead": (
            "`Gateway` directly imports Agent Substrate's `substrate.ateapi.v1.EgressRule` into `ax.v1alpha1` "
            "while layering AX-level SSRF/wildcard guardrails on top. Rules are snapshotted onto each Task's "
            "Actor at creation time, while `Model` stays a lightweight lock-free Postgres binding."
        ),
        "wireLesson": "gateway",
        "wireLabel": "Wire Studio: Gateway & Secrets",
        "labStep": "step-4",
        "labLabel": "GKE Lab: Zero-Secret Gateway",
        "blocks": [
            {
                "type": "table",
                "title": "All 4 AX Primitives Compared (Implementation Contract)",
                "headers": ["Primitive", "Mutability", "Lock Scope", "Substrate Side Effects", "Delete Guard"],
                "rows": [
                    ["Workspace", "Immutable (Create only)", "Lock(ws), RLock(ws) + Lock(ws-tag)", "Ephemeral setup actor + snapshot Tags (ws-<uid>-<tpl>-r1)", "Refused if any Task binds it (#801)"],
                    ["Gateway", "Mutable (Create + Update)", "Lock(gateway), RLock(gateway)", "Copied onto Actor EgressPolicy at CreateTask (snapshot-at-create)", "Refused if any Task binds it (#801)"],
                    ["Model", "Mutable (Update upsert)", "None (lock-free Postgres)", "None — pure metadata + SecretKeyRef in PostgreSQL", "Immediate DELETE row"],
                    ["Task", "Immutable spec (Suspend/Resume)", "Lock(task) + RLock(ws, gw)", "Shared ax-* ActorTemplate, Actor, EgressPolicy, router YAML push", "Stamps deleteTime → DeleteActor → DELETE"],
                ],
            },
            {
                "type": "text",
                "heading": "1. Proto Definitions & Direct Substrate EgressRule Reuse",
                "body": (
                    "Rather than maintaining a parallel egress schema, `gateway.proto` directly imports "
                    "`substrate.ateapi.v1.EgressRule` (`http`, `https` + `replace_headers`, `tls_passthrough`) and "
                    "attaches custom Kubernetes declarative validation on top."
                ),
            },
            {
                "type": "code",
                "title": "Gateway & Model Protos — Direct Substrate EgressRule Reuse",
                "file": "pkg/apis/v1alpha1/gateway.proto & model.proto",
                "url": BLOB + "pkg/apis/v1alpha1/gateway.proto#L37-L62",
                "lang": "proto",
                "code": r"""// gateway.proto
import "api/ateapi/v1/ateapi.proto";

message GatewaySpec {
  // Imported directly from go.ate.dev/substrate (http, https + replace_headers, tls_passthrough).
  // Copied onto the bound Task actor's EgressPolicy at CreateTask time.
  // +k8s:optional
  // +k8s:eachVal=+k8s:opaqueType
  // +k8s:customValidation # one kind per rule, no denied hostname, ports on passthrough
  repeated substrate.ateapi.v1.EgressRule egress = 1;
}

// model.proto
message ModelSpec {
  string provider = 1;                     // currently "google"
  string model = 2;                        // e.g. "gemini-3.8-flash"
  SecretKeyRef secret_key = 3;             // { name, key } referencing a K8s Secret
  google.protobuf.Struct parameters = 4;   // provider generation params
}""",
            },
            {
                "type": "text",
                "heading": "2. Egress Hostname Guardrails (SSRF, Wildcard & Localhost)",
                "body": (
                    "`ValidateCustom_GatewaySpec_Egress` blocks wildcard `*`, raw IP literals (preventing link-local "
                    "metadata SSRF like `169.254.169.254`), `localhost`/`*.localhost` (which would target the egress "
                    "proxy's own loopback), and `tls_passthrough` rules missing explicit port bounds."
                ),
            },
            {
                "type": "code",
                "title": "Gateway Egress Guardrails (SSRF, Wildcard & Localhost Defense)",
                "file": "internal/apivalidation/gateway.go",
                "url": BLOB + "internal/apivalidation/gateway.go#L54-L114",
                "lang": "go",
                "code": r"""func ValidateCustom_GatewaySpec_Egress(_ context.Context, _ operation.Operation, fldPath *field.Path, value, _ []*ateapipb.EgressRule) field.ErrorList {
	var errs field.ErrorList
	for i, rule := range value {
		kind, hostnames, ports := egressRuleFields(rule)
		if kind == "" {
			errs = append(errs, field.Invalid(fldPath.Index(i), field.OmitValueType{},
				"must specify exactly one of: http, https, tls_passthrough"))
			continue
		}
		rulePath := fldPath.Index(i).Child(kind)
		for j, name := range hostnames {
			if reason := deniedEgressHostname(name); reason != "" {
				errs = append(errs, field.Invalid(rulePath.Child("hostnames").Index(j), name, reason))
			}
		}
		if kind == "tls_passthrough" && ports.GetAll() == nil && len(ports.GetNumbers()) == 0 {
			errs = append(errs, field.Required(rulePath.Child("ports"), "set numbers or all"))
		}
	}
	return errs
}

func deniedEgressHostname(name string) string {
	switch {
	case name == "*":
		return "it matches every host, including hosts inside the cluster"
	case isIPAddress(name):
		return "IP addresses cannot be used, name the host instead"
	case name == "localhost" || strings.HasSuffix(name, ".localhost"):
		return "it would be the egress gateway's localhost; a task reaches its own without a rule"
	}
	return ""
}""",
            },
            {
                "type": "callout",
                "tone": "warn",
                "title": "Snapshot-at-Create Semantics & Bound-Task Delete Protection",
                "body": (
                    "`TaskManager.bindGateway()` copies `Gateway.spec.egress` onto the Actor's Substrate "
                    "`EgressPolicy` once during `CreateTask` (after suspending the actor). Subsequent `UpdateGateway` "
                    "calls affect only newly created tasks, never mutating live sandboxes mid-flight. Meanwhile, "
                    "`DeleteGateway` takes exclusive `Lock(\"gateway\")` and scans `findTask()` — returning "
                    "`FailedPrecondition` if any Task still binds it. By contrast, `UpdateModel` has zero Substrate "
                    "side effects and writes directly to PostgreSQL without taking a distributed lock."
                ),
            },
        ],
    },

    # ──────────────────────────────────────────────────────────────────────────
    # SECTION 5: SANDBOX RUNNER, LAUNCHER & EPHEMERAL MTLS ACCESS
    # ──────────────────────────────────────────────────────────────────────────
    {
        "id": "runner-internals",
        "navTitle": "Runner, Sandbox & Access",
        "kicker": "Section 5 · Sandbox Runtime & CLI Access",
        "title": "Sandbox Runner, Launcher Contract & Ephemeral mTLS Access",
        "lead": (
            "Inside the gVisor container, `/opt/ax/ax-runner` runs as PID 1 from a read-only OCI image volume — "
            "managing `AwaitPush`, dropping privileges to UID/GID 1000, writing `/run/ax/*` launcher files, "
            "and guarding `ax ssh` races with `assignmentCh`. On the developer laptop, `internal/tunnel/router_tls.go` "
            "mints short-lived Kubernetes `PodCertificateRequest` SVIDs to stream Guest `ProcessService` over mTLS."
        ),
        "wireLesson": "runner",
        "wireLabel": "Wire Studio: Runner Volume & Push",
        "labStep": "step-4",
        "labLabel": "GKE Lab: Try ax ssh & Plain Python",
        "blocks": [
            {
                "type": "table",
                "title": "Sandbox Runtime & Developer Access Interface Contract",
                "headers": ["Interface / Path", "Owner", "Scope", "Purpose"],
                "rows": [
                    ["0.0.0.0:80 (HTTP/1.1 + h2c)", "ax-runner", "atenet-router only", "Probes (/healthz, /readyz), POST /runner/v1alpha1/{setup,task}, opt-in debug ProcessService"],
                    ["127.0.0.1:8099", "ax-runner", "Sandbox loopback only", "Read-only /metadata/v1alpha1/ax/{task,workspace,goal} (unreachable from port 80)"],
                    ["/opt/ax/ax-runner", "ax-runner-volume", "Read-only image mount", "Digest-pinned runner binary so unmodified images like python:3.12-slim run as PID 1"],
                    ["/run/ax/{goal.md,config.json,mcp.json}", "runner/launcher.go", "Ephemeral per boot", "Zero-SDK launcher files + AX_SESSION_ID, AX_WORKSPACE, AX_OUTPUT_FILE env vars"],
                    ["/workspace/.ax/{initialized,launcher-done,output}", "Durable volume", "Checkpointed to GCS", "Idempotency markers (written via os.OpenRoot + CAP_CHOWN) & agent output"],
                    ["/run/ate/egress-trust-bundle/trust-bundle.pem", "Substrate SystemInfo", "Read-only mount", "egress-mitm.ate.dev + system-roots.ate.dev wired to 5 TLS CA env vars"],
                    ["~/.ax/tunnels/router-tls/*.json (0600)", "internal/tunnel", "Developer laptop", "30m cluster-fingerprinted cache of PodCertificateRequest X.509 SVID for ax ssh"],
                ],
            },
            {
                "type": "text",
                "heading": "1. PID 1 AwaitPush Loop & UID/GID 1000 Privilege Drop",
                "body": (
                    "`runPushed()` answers `/readyz` with `200 OK` immediately for Substrate's `WakeupProbe` while "
                    "holding `/readyz?check=workspace` at `503` until `ax-server` pushes a Setup or Task payload. "
                    "Commands run in their own process group (`Setpgid: true`) as UID/GID 1000 so `SIGTERM` from "
                    "`ax suspend` cleanly stops all child subprocesses."
                ),
            },
            {
                "type": "code",
                "title": "runPushed(), UID/GID 1000 Privilege Drop & Process-Group Shutdown",
                "file": "runner/runner.go",
                "url": BLOB + "runner/runner.go#L175-L360",
                "lang": "go",
                "code": r"""// runPushed serves /readyz=200 for Substrate's WakeupProbe while holding
// /readyz?check=workspace at 503 until ax-server pushes setup or task YAML.
func runPushed(ctx context.Context, cfg Config, port, metadataPort int) error {
	metaServer := metadata.NewServer(port, nil, nil, metadata.ServerOptions{
		WorkspacePath: DefaultWorkspacePath,
		MetadataPort:  metadataPort,
		AcceptPushes:  true,
	})
	metaServer.SetWorkspaceCheckReady(false)
	metaServer.SetWorkspaceReady(true)
	// ...
	drop := (cfg.DropPrivileges == nil || *cfg.DropPrivileges) && os.Geteuid() == 0
	for {
		select {
		case <-ctx.Done():
			return nil
		case push := <-metaServer.Pushes():
			if push.Task == nil { // POST /runner/v1alpha1/setup
				_ = setupWorkspace(ctx, push.Workspace, DefaultWorkspacePath, drop)
				metaServer.SetWorkspaceCheckReady(true)
				continue
			}
			// POST /runner/v1alpha1/task
			metaServer.UpdateState(push.Task, push.Workspace) // closes assignmentCh!
			return runTask(ctx, pushed, metaServer, push.Task, push.Workspace, true)
		}
	}
}

// Inside runTask: run child in its own process group as unprivileged UID/GID 1000.
cmd.SysProcAttr = &syscall.SysProcAttr{Setpgid: true}
if drop {
	ensureWritableForUser(wsPath, 1000, 1000)
	cmd.SysProcAttr.Credential = &syscall.Credential{Uid: 1000, Gid: 1000}
}

// On SIGTERM from Substrate Suspend/Delete, signal the entire process group (-pid):
func stopCommand(cmd *exec.Cmd, exited <-chan error) error {
	pid := cmd.Process.Pid
	_ = syscall.Kill(-pid, syscall.SIGTERM)
	timer := time.NewTimer(10 * time.Second)
	defer timer.Stop()
	select {
	case err := <-exited:
		return err
	case <-timer.C:
		_ = syscall.Kill(-pid, syscall.SIGKILL)
		return <-exited
	}
}""",
            },
            {
                "type": "text",
                "heading": "2. Launcher File Contract & os.OpenRoot + CAP_CHOWN",
                "body": (
                    "`runner/env.go` self-symlinks `/ax/git-askpass` so Git HTTPS uses placeholder credentials swapped "
                    "by `atenet-egress`. After `ax-launcher` succeeds as UID 1000, `writeDoneMarker()` uses Go's "
                    "`os.OpenRoot` (blocking symlink escapes) plus temporary `Lchown` via `CAP_CHOWN` because gVisor "
                    "deliberately omits `CAP_DAC_OVERRIDE`."
                ),
            },
            {
                "type": "code",
                "title": "Launcher File Contract, os.OpenRoot & asDirOwner (CAP_CHOWN without CAP_DAC_OVERRIDE)",
                "file": "runner/launcher.go & runner/env.go",
                "url": BLOB + "runner/launcher.go#L210-L260",
                "lang": "go",
                "code": r"""// runner/env.go — self-symlinked git-askpass prints a placeholder so atenet-egress
// can swap real Git HTTPS credentials outside the sandbox without interactive prompts.
func init() {
	if len(os.Args) > 0 && filepath.Base(os.Args[0]) == "git-askpass" {
		fmt.Println("ax-placeholder")
		os.Exit(0)
	}
}

// runner/launcher.go — writes <ws>/.ax/launcher-done safely after UID 1000 drop.
// gVisor grants CAP_CHOWN (not CAP_DAC_OVERRIDE), so root temporarily Lchowns .ax
// through an os.Root handle (blocking symlink escapes) and hands it right back.
func writeDoneMarker(wsPath, digest string) error {
	ws, err := os.OpenRoot(wsPath)
	if err != nil {
		return err
	}
	defer ws.Close()
	marker := filepath.Join(".ax", "launcher-done")
	return asDirOwner(ws, ".ax", func() error {
		_ = ws.Remove(marker)
		return ws.WriteFile(marker, []byte(digest), 0o644)
	})
}

func asDirOwner(ws *os.Root, dir string, fn func() error) error {
	info, err := ws.Lstat(dir)
	if err != nil {
		return err
	}
	st, ok := info.Sys().(*syscall.Stat_t)
	if !ok || !info.IsDir() || int(st.Uid) == os.Geteuid() {
		return fn()
	}
	if err := ws.Lchown(dir, os.Geteuid(), int(st.Gid)); err != nil {
		return fn()
	}
	defer func() { _ = ws.Lchown(dir, int(st.Uid), int(st.Gid)) }()
	return fn()
}""",
            },
            {
                "type": "text",
                "heading": "3. Port 80 h2c Multiplexer & assignmentCh Race Guard",
                "body": (
                    "Port 80 multiplexes HTTP/1.1 probes and push handlers with h2c Guest gRPC (`ProcessService` for "
                    "`ax ssh`). If a developer runs `ax ssh` milliseconds after `ResumeActor` wakes a sandbox — before "
                    "`ax-server`'s push enables `spec.debug` — `assignmentCh` blocks the gRPC request up to 10s "
                    "instead of failing spuriously."
                ),
            },
            {
                "type": "code",
                "title": "h2c Port 80 Multiplexer with assignmentCh Race Guard (internal/metadata/server.go)",
                "file": "internal/metadata/server.go",
                "url": BLOB + "internal/metadata/server.go#L137-L161",
                "lang": "go",
                "code": r"""// Port 80 multiplexes HTTP/1.1 probes + push endpoints with h2c Guest gRPC services.
// If `ax ssh` arrives milliseconds before ax-server's task push enables spec.debug,
// wait up to 10s on assignmentCh instead of spuriously returning 404.
handler := http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
	isGRPC := r.ProtoMajor == 2 && strings.HasPrefix(r.Header.Get("Content-Type"), "application/grpc")
	s.mu.RLock()
	grpcSrv := s.grpcServer
	s.mu.RUnlock()
	if grpcSrv == nil && isGRPC && s.acceptPushes {
		timer := time.NewTimer(10 * time.Second)
		select {
		case <-s.assignmentCh:
		case <-r.Context().Done():
		case <-timer.C:
		}
		timer.Stop()
		s.mu.RLock()
		grpcSrv = s.grpcServer
		s.mu.RUnlock()
	}
	if grpcSrv != nil && isGRPC {
		grpcSrv.ServeHTTP(w, r)
		return
	}
	probeMux.ServeHTTP(w, r)
})""",
            },
            {
                "type": "text",
                "heading": "4. Ephemeral mTLS for `ax ssh` (`PodCertificateRequest` + 30m Cache)",
                "body": (
                    "`ax ssh` never installs `sshd` or static client keys. `RouterTLSConfig()` loads the router's "
                    "serving CA from the live `servicedns.podcert.ate.dev/identity` `ClusterTrustBundle`, submits a "
                    "Kubernetes 1.36+ `PodCertificateRequest` (`stubPKCS10Request`) for `ax-server`'s SPIFFE identity, "
                    "deletes the CSR immediately upon issuance, and caches the keypair on disk (`0600`, max 30m, "
                    "cluster-fingerprinted) under `~/.ax/tunnels/router-tls/`."
                ),
            },
            {
                "type": "code",
                "title": "RouterTLSConfig & Ephemeral PodCertificateRequest (internal/tunnel/router_tls.go)",
                "file": "internal/tunnel/router_tls.go",
                "url": BLOB + "internal/tunnel/router_tls.go#L62-L109",
                "lang": "go",
                "code": r"""func RouterTLSConfig(ctx context.Context, kubectl KubectlResolver, kubeContext, namespace, serviceAccount string) (*tls.Config, error) {
	ctxName, err := CurrentContext(kubeContext)
	if err != nil {
		ctxName = kubeContext
	}
	if cfg, err := loadCachedRouterTLS(ctxName, namespace, serviceAccount); err == nil && cfg != nil {
		return cfg, nil
	}
	trustPEM, roots, err := serviceDNSTrustPool(ctx, kubectl, ctxName)
	if err != nil {
		return nil, fmt.Errorf("loading servicedns trust bundle: %w", err)
	}
	cert, chainPEM, keyPEM, err := requestPodIdentityCert(ctx, kubectl, ctxName, namespace, serviceAccount)
	if err != nil {
		return nil, fmt.Errorf("requesting podidentity client certificate: %w", err)
	}
	// Cache for at most 30 minutes, and never past NotAfter - 1m margin.
	expiresAt := time.Now().Add(30 * time.Minute)
	if certExpiry := notAfter.Add(-routerCertExpiry); certExpiry.Before(expiresAt) {
		expiresAt = certExpiry
	}
	_ = saveCachedRouterTLS(ctxName, namespace, serviceAccount, &cachedRouterTLS{
		ClusterFingerprint: clusterFingerprint(ctxName),
		TrustBundlePEM:     trustPEM,
		CertChainPEM:       chainPEM,
		KeyPEM:             keyPEM,
		ExpiresAt:          expiresAt,
	})
	return &tls.Config{
		MinVersion:   tls.VersionTLS12,
		RootCAs:      roots,
		Certificates: []tls.Certificate{cert},
		ServerName:   routerServerName, // "atenet-router.ate-system.svc"
	}, nil
}

// requestPodIdentityCert tries certificates.k8s.io/v1 then v1beta1 with stubPKCS10Request,
// polls every 200ms until status.certificateChain is populated, and defers deleting the CSR.
for _, apiVersion := range []string{"certificates.k8s.io/v1", "certificates.k8s.io/v1beta1"} {
	manifest := map[string]any{
		"apiVersion": apiVersion,
		"kind":       "PodCertificateRequest",
		"metadata":   map[string]any{"name": name, "namespace": namespace},
		"spec": map[string]any{
			"signerName":           podIdentitySignerName, // podidentity.podcert.ate.dev/identity
			"serviceAccountName":   serviceAccount,
			"maxExpirationSeconds": 3600,
			"stubPKCS10Request":    base64.StdEncoding.EncodeToString(csr),
		},
	}
	// kubectl create -f - -> poll status.certificateChain -> defer kubectl delete
}""",
            },
        ],
    },

    # ──────────────────────────────────────────────────────────────────────────
    # SECTION 6: TELEMETRY & OBSERVABILITY
    # ──────────────────────────────────────────────────────────────────────────
    {
        "id": "telemetry-observability",
        "navTitle": "Telemetry & Observability",
        "kicker": "Section 6 · OpenTelemetry & Substrate Correlation",
        "title": "Telemetry & Observability Deep Dive",
        "lead": (
            "AX ships production-grade OpenTelemetry directly inside `ax-server` and `cmd/ax` with zero "
            "sidecars, strict cardinality defenses, outside-in trust boundaries, and shared correlation keys "
            "(`ate.atespace`, `ate.actor.uid`) that stitch CLI commands, AX control-plane RPCs, and Agent "
            "Substrate worker lifecycles into one unified trace and log fabric."
        ),
        "wireLesson": "telemetry",
        "wireLabel": "Wire Studio: OTel & ax --trace",
        "labStep": "step-5",
        "labLabel": "GKE Lab: Observe & Troubleshoot",
        "blocks": [
            {
                "type": "svg",
                "title": "End-to-End Telemetry Pipeline: CLI → ax-server → Agent Substrate → GKE Observability",
                "caption": "All platform telemetry operates outside the untrusted gVisor sandbox (#688), joining AX and Substrate via W3C traceparent and ate.actor.uid.",
                "svg": TELEMETRY_ARCH_SVG,
            },
            {
                "type": "callout",
                "tone": "warn",
                "title": "Core Trust Invariant (#688): Outside-In Observability Only",
                "body": (
                    "PR #688 removed the old sandbox-to-control-plane callback protocol (`:8081`, Actor JWTs, "
                    "in-sandbox buffers). Everything inside the gVisor container — including `ax-runner` — is "
                    "treated as **completely untrusted**. `deploy/ax-server.yaml` deploys a `NetworkPolicy` blocking "
                    "ingress from `ate.dev/worker-pool` pods and `app=atenet-egress`. Therefore, platform telemetry "
                    "(metrics, traces, lifecycle events, and live log streaming) NEVER trusts guest-reported clocks, "
                    "identity headers, or callbacks — it trusts only `ax-server`, `ate-api-server`, `atelet`, and "
                    "host-stamped `ateworker` metadata."
                ),
            },
            {
                "type": "table",
                "title": "The Four OpenTelemetry Signals in ax-server (Shipped on main @ ff9cf28)",
                "headers": ["Signal", "Destination", "Code Default", "deploy/ax-server.yaml Default", "Env Override"],
                "rows": [
                    ["Logs", "stdout JSON (slog + traceHandler)", "Always on (with trace_id, span_id, trace_flags)", "Always on", "Collected via pod stdout (never OTLP)"],
                    ["Metrics", "Prometheus :9090/metrics + OTLP push", "Both on (2000-series overflow cap)", "/metrics only (OTLP push off)", "OTEL_METRICS_EXPORTER=otlp|prometheus|none"],
                    ["Traces", "OTLP/gRPC push (W3C traceparent, no baggage)", "On · ParentBased(TraceIDRatioBased(0.1))", "Off (OTEL_TRACES_EXPORTER: none)", "OTEL_TRACES_EXPORTER=otlp, OTEL_TRACES_SAMPLER"],
                    ["Events", "OTLP LogRecord or stdout JSON fallback", "stdout JSON (event=<name>)", "stdout JSON", "OTEL_LOGS_EXPORTER=none|otlp|otlp,console"],
                ],
            },
            {
                "type": "text",
                "heading": "1. Shared Join Vocabulary & The Cardinality Firewall (`internal/axattr`)",
                "body": (
                    "Every span, JSON log line, and structured event draws its attribute keys from `internal/axattr`. "
                    "Crucially, AX reuses Agent Substrate's exact attribute names (`ate.atespace` and `ate.actor.uid`) "
                    "so operators can correlate an `ax-server` log or trace directly with `ate-api-server`, `atelet`, "
                    "and `ateworker` logs across worker reschedules. Equally crucial: **identity attributes are "
                    "strictly banned from metrics**, backed by Go OTel SDK's 2000-series `otel_metric_overflow=\"true\"` "
                    "ceiling (`OTEL_GO_X_CARDINALITY_LIMIT`)."
                ),
            },
            {
                "type": "code",
                "title": "Attribute Catalog & No-Identity-On-Metrics Rule",
                "file": "internal/axattr/axattr.go",
                "url": BLOB + "internal/axattr/axattr.go#L20-L59",
                "lang": "go",
                "code": r"""// Keep these attributes OFF metrics:
//   - Identity attributes (task ID/name, atespace, actor UID) are unbounded.
//     Agent Substrate's no-actor-identity rule also keeps ate.atespace and
//     ate.actor.uid off its metrics.
package axattr

import "go.opentelemetry.io/otel/attribute"

const (
	TaskID            = attribute.Key("ax.task.id")
	TaskName          = attribute.Key("ax.task.name")
	TaskPhase         = attribute.Key("ax.task.phase")
	TaskResidency     = attribute.Key("ax.task.residency")
	TaskOutcome       = attribute.Key("ax.task.outcome")
	TaskOutcomeSource = attribute.Key("ax.task.outcome_source")
	TaskExitCode      = attribute.Key("ax.task.exit_code")
	TaskSignal        = attribute.Key("ax.task.signal")

	// Reused verbatim from Agent Substrate so AX & Substrate records join on them:
	Atespace = attribute.Key("ate.atespace")
	ActorUID = attribute.Key("ate.actor.uid")
)""",
            },
            {
                "type": "text",
                "heading": "2. Provider Bootstrap, Dual Metric Readers & Baggage Stripping",
                "body": (
                    "`telemetry.Init()` installs the global TracerProvider, MeterProvider, and LoggerProvider, routes "
                    "OTel SDK internal errors into JSON `slog` (instead of raw stderr), and sets the propagator to "
                    "`propagation.TraceContext{}` ONLY — deliberately dropping W3C `baggage` because callers are not "
                    "yet authenticated. On the metrics side, `newMeterProvider()` registers Go runtime and process "
                    "collectors strictly on the local Prometheus `:9090/metrics` registry so they are scraped by GMP "
                    "without bloating OTLP push traffic."
                ),
            },
            {
                "type": "code",
                "title": "telemetry.Init() & Dual-Reader newMeterProvider()",
                "file": "internal/telemetry/telemetry.go",
                "url": BLOB + "internal/telemetry/telemetry.go#L80-L210",
                "lang": "go",
                "code": r"""func Init(ctx context.Context, serviceName string) (*Providers, error) {
	// Route OTel SDK errors into structured JSON slog instead of plain stderr.
	otel.SetErrorHandler(otel.ErrorHandlerFunc(func(err error) {
		slog.Warn("OpenTelemetry SDK error", "error", err)
	}))
	res, err := newResource(ctx, serviceName)
	// ... build Tracer, Meter, Logger providers ...
	otel.SetTracerProvider(p.Tracer)
	otel.SetMeterProvider(p.Meter)
	if p.Logger != nil {
		otel.SetLoggerProvider(p.Logger)
	} else {
		// Emit checks the global provider; a no-op provider sends events to stdout.
		otel.SetLoggerProvider(lognoop.NewLoggerProvider())
	}
	// Only traceparent crosses process boundaries. Untrusted caller baggage is dropped.
	otel.SetTextMapPropagator(propagation.TraceContext{})
	return p, nil
}

func newMeterProvider(ctx context.Context, res *resource.Resource) (*sdkmetric.MeterProvider, *prometheus.Registry, error) {
	reg := prometheus.NewRegistry()
	_ = reg.Register(collectors.NewGoCollector())
	_ = reg.Register(collectors.NewProcessCollector(collectors.ProcessCollectorOpts{}))
	promReader, err := promexporter.New(promexporter.WithRegisterer(reg))
	opts := []sdkmetric.Option{
		sdkmetric.WithResource(res),
		sdkmetric.WithReader(promReader),          // always serves :9090/metrics
		sdkmetric.WithView(rpcDurationViews()...), // 60s buckets + peer-IP strip
	}
	// OTEL_METRICS_EXPORTER controls ONLY the OTLP periodic push:
	selected := resolveExportersEnv(ctx, metricsExporterEnv,
		[]string{otelenv.ExporterOTLP, otelenv.ExporterPrometheus},
		otelenv.Exporters{otelenv.ExporterOTLP: true, otelenv.ExporterPrometheus: true})
	if selected.Has(otelenv.ExporterOTLP) {
		exp, _ := otlpmetricgrpc.New(ctx)
		opts = append(opts, sdkmetric.WithReader(sdkmetric.NewPeriodicReader(exp)))
	}
	return sdkmetric.NewMeterProvider(opts...), reg, nil
}""",
            },
            {
                "type": "text",
                "heading": "3. Defensive Sampler Parsing & gRPC Cardinality DoS Guard",
                "body": (
                    "Two subtle production hazards are prevented in `config.go` and `grpc.go`: "
                    "(1) The upstream OTel Go SDK silently falls back to `AlwaysSample` (100%) if "
                    "`OTEL_TRACES_SAMPLER` is misspelled or `OTEL_TRACES_SAMPLER_ARG` is missing — multiplying trace "
                    "volume by 10×! `resolveSampler()` parses those env vars itself and keeps `ParentBased(0.1)` on "
                    "invalid input. (2) `otelgrpc` copies the client-supplied method string straight into `rpc.method` "
                    "and span names. `ServerStatsHandler()` wraps `srv.GetServiceInfo()` in a `sync.OnceValue` map so "
                    "unknown/probed gRPC methods create zero spans and zero metric series. Meanwhile, `rpcDurationViews()` "
                    "extends histogram buckets to 60s (bracketing the 15s workspace readiness timeout) and strips "
                    "`server.address` and `server.port` from client metrics so rolling Substrate pods don't explode cardinality."
                ),
            },
            {
                "type": "code",
                "title": "gRPC 60s Buckets, Peer-IP Denial & sync.OnceValue Method Allowlist",
                "file": "internal/telemetry/grpc.go & config.go",
                "url": BLOB + "internal/telemetry/grpc.go#L28-L89",
                "lang": "go",
                "code": r"""// Buckets bracket the 15s workspace readiness timeout (otelgrpc default stops at 10s).
var rpcDurationBuckets = []float64{0.005, 0.01, 0.05, 0.1, 0.5, 1, 5, 10, 15, 20, 30, 60}

func rpcDurationViews() []sdkmetric.View {
	buckets := sdkmetric.AggregationExplicitBucketHistogram{Boundaries: rpcDurationBuckets}
	return []sdkmetric.View{
		sdkmetric.NewView(
			sdkmetric.Instrument{Name: "rpc.server.call.duration"},
			sdkmetric.Stream{Aggregation: buckets},
		),
		sdkmetric.NewView(
			sdkmetric.Instrument{Name: "rpc.client.call.duration"},
			sdkmetric.Stream{
				Aggregation:     buckets,
				// Strip peer IPs added by otelgrpc (one series per Substrate pod).
				AttributeFilter: attribute.NewDenyKeysFilter("server.address", "server.port"),
			},
		),
	}
}

// Allowlist only registered gRPC methods so clients cannot invent rpc.method values.
func ServerStatsHandler(services func() map[string]grpc.ServiceInfo) stats.Handler {
	known := sync.OnceValue(func() map[string]bool {
		methods := make(map[string]bool)
		for name, info := range services() {
			for _, m := range info.Methods {
				methods["/"+name+"/"+m.Name] = true
			}
		}
		return methods
	})
	return otelgrpc.NewServerHandler(
		otelgrpc.WithPropagators(propagation.TraceContext{}),
		otelgrpc.WithFilter(func(info *stats.RPCTagInfo) bool {
			return known()[info.FullMethodName]
		}),
	)
}""",
            },
            {
                "type": "text",
                "heading": "4. Zero-Config Log-Trace Correlation & Dual-Sink Events",
                "body": (
                    "`traceHandler` wraps `slog.NewJSONHandler(os.Stdout)` and automatically injects `trace_id`, "
                    "`span_id`, and `trace_flags` whenever `ctx` carries a valid SpanContext — following the OTel spec "
                    "for non-OTLP logs. For structured domain events, `telemetry.Emit()` sends an OTLP LogRecord when "
                    "`OTEL_LOGS_EXPORTER` includes `otlp`, and automatically falls back to stdout JSON (`event=<name>`) "
                    "when OTLP is off (or writes to BOTH when `OTEL_LOGS_EXPORTER=otlp,console`), guaranteeing events "
                    "are never silently dropped."
                ),
            },
            {
                "type": "code",
                "title": "slog traceHandler & Dual-Sink telemetry.Emit()",
                "file": "internal/telemetry/log.go & event.go",
                "url": BLOB + "internal/telemetry/event.go#L67-L102",
                "lang": "go",
                "code": r"""// internal/telemetry/log.go — stamps every ctx-aware slog line with trace context.
func (h traceHandler) Handle(ctx context.Context, r slog.Record) error {
	if sc := trace.SpanContextFromContext(ctx); sc.IsValid() {
		r = r.Clone()
		r.AddAttrs(
			slog.String("trace_id", sc.TraceID().String()),
			slog.String("span_id", sc.SpanID().String()),
			slog.String("trace_flags", sc.TraceFlags().String()),
		)
	}
	return h.Handler.Handle(ctx, r)
}

// internal/telemetry/event.go — batched OTLP LogRecord + lossless stdout JSON fallback.
func Emit(ctx context.Context, ev Event, attrs ...slog.Attr) {
	t := time.Now()
	if emitOTLP(ctx, ev, t, attrs) && !console.Load() {
		return
	}
	h := slog.Default().Handler()
	if !h.Enabled(ctx, ev.level()) {
		return
	}
	rec := slog.NewRecord(t, ev.level(), ev.Body, 0)
	rec.AddAttrs(slog.String("event", ev.Name))
	rec.AddAttrs(attrs...)
	_ = h.Handle(ctx, rec)
}""",
            },
            {
                "type": "text",
                "heading": "5. Single-Shot CLI Tracing (`ax --trace`)",
                "body": (
                    "CLI tools have opposite constraints from servers: they exit in milliseconds and must never hang "
                    "waiting for a 5-second OTLP retry backoff. `cmd/ax/trace.go` collects ended spans in a tiny "
                    "`endedSpans` processor, disables exporter retries (`RetryConfig{Enabled: false}`), chains "
                    "unary/stream interceptors so `context.Background()` RPCs still inherit the command root span, "
                    "and flushes once on exit with a 2-second cap (`200ms` on double Ctrl-C during `ax ssh`). Even "
                    "without `OTEL_EXPORTER_OTLP_ENDPOINT` set locally, `--trace` still prints the `Trace ID` and "
                    "sends a sampled `traceparent` so `ax-server` and Substrate record the full backend waterfall."
                ),
            },
            {
                "type": "code",
                "title": "ax --trace — endedSpans, Parent Interceptors & 2s No-Retry Flush",
                "file": "cmd/ax/trace.go",
                "url": BLOB + "cmd/ax/trace.go#L150-L259",
                "lang": "go",
                "code": r"""// Disable retries: the SDK's first retry waits 5s (> 2s CLI cap) and hides real errors.
exporter, err := otlptracegrpc.New(context.Background(),
	otlptracegrpc.WithRetry(otlptracegrpc.RetryConfig{Enabled: false}))

// Attach the command root span to every RPC (even handlers using context.Background).
func (t *commandTrace) dialOptions() []grpc.DialOption {
	return []grpc.DialOption{
		grpc.WithStatsHandler(otelgrpc.NewClientHandler(
			otelgrpc.WithTracerProvider(t.tp),
			otelgrpc.WithMeterProvider(metricnoop.NewMeterProvider()),
			otelgrpc.WithPropagators(propagation.TraceContext{}),
		)),
		grpc.WithChainUnaryInterceptor(func(ctx context.Context, method string, req, reply any, cc *grpc.ClientConn, invoker grpc.UnaryInvoker, opts ...grpc.CallOption) error {
			return invoker(t.parent(ctx), method, req, reply, cc, opts...)
		}),
		grpc.WithChainStreamInterceptor(func(ctx context.Context, desc *grpc.StreamDesc, cc *grpc.ClientConn, method string, streamer grpc.Streamer, opts ...grpc.CallOption) (grpc.ClientStream, error) {
			return streamer(t.parent(ctx), desc, cc, method, opts...)
		}),
	}
}

// Export once on exit (2s normal cap; 200ms on double Ctrl-C interrupt).
func (t *commandTrace) endWithin(err error, limit time.Duration) {
	t.once.Do(func() {
		recordError(t.span, err)
		t.span.End()
		ctx, cancel := context.WithTimeout(context.Background(), limit)
		defer cancel()
		if t.exporter != nil {
			if err := t.exporter.ExportSpans(ctx, t.spans.take()); err != nil {
				t.warnExport(err)
			}
			_ = t.exporter.Shutdown(ctx)
		}
		_ = t.tp.Shutdown(ctx)
	})
}""",
            },
            {
                "type": "table",
                "title": "Correlating AX with Agent Substrate Metrics & Events (Weaver Registry)",
                "headers": ["Layer", "Metric / Event Name", "Key Attributes", "What It Tells You"],
                "rows": [
                    ["AX Server", "rpc.server.call.duration", "rpc.method, rpc.response.status_code", "End-to-end AX API latency (buckets up to 60s around 15s readiness timeout)"],
                    ["AX → Substrate", "rpc.client.call.duration", "rpc.method, rpc.response.status_code (peer IPs denied)", "Control-plane latency talking to ate-api-server (isolate AX vs Substrate slowness)"],
                    ["Substrate Pool", "ate.workerpool.workers", "ate.workerpool.namespace, ate.workerpool.name, ate.worker.state, ate.sandbox.class", "Worker capacity by state (idle, partial, at_capacity, unschedulable); avg across ateapi replicas first, then sum"],
                    ["Substrate Actor", "ate.actor.lifecycle.operation.duration", "ate.actor.operation.name, ate.workerpool.*, ate.sandbox.class, error.type", "Create/Resume/Suspend/Revert/Delete latency inside Substrate (error.type present iff failed)"],
                    ["Substrate Restore", "ate.actor.restore.duration", "ate.snapshot.phase, ate.snapshot.kind, ate.snapshot.fidelity, ate.sandbox.class", "Per-phase cold-start latency (download, oci_unpack, worker_restore, total) on atelet"],
                    ["Substrate Router", "atenet.router.route.duration", "ate.router.resume, ate.router.outcome, ate.template.*", "atenet-router proxying latency, outcome (ok/no_capacity/denied), & singleflight resume (none/triggered/joined)"],
                    ["Substrate Events", "ate.actor.{state_changed,crashed,usage_sampled}", "ate.atespace, ate.actor.uid", "Join with AX Task status.actorUid to trace OOMs, crashes, and CPU/RAM usage"],
                ],
            },
            {
                "type": "callout",
                "tone": "inflight",
                "title": "IN-FLIGHT OBSERVABILITY WORK (PRs #614, #615 & #665 — Not Yet Merged to main)",
                "body": (
                    "Two major observability features are actively in review and clearly separated from shipped `main`:\n"
                    "• **Live Task Log Streaming Without Waking Suspended Actors (`google/ax#612`, PRs #614 & #615)**: "
                    "Adds `AX/StreamTaskLogs` and `ax logs <task> -f [-c guest]` behind an opt-in `--enable-task-logs` "
                    "flag (`--max-task-log-streams=64`) and `internal/tasklogs.Source`. Phase 1 reads Kubernetes worker "
                    "`pods/log?timestamps=true` (trusting host timestamps over untrusted guest JSON `\"time\"`), enforces "
                    "`ResponseHeaderTimeout=0` for quiet workers, skips `>1 MiB` lines (`substrate#3534`), strictly filters "
                    "on `ate.actor.uid` (`substrate#4112`), excludes gVisor `_sandbox` container noise by default, follows "
                    "worker migrations, and returns clean `EOF` on Suspend without waking the actor. Phase 2 swaps the "
                    "adapter to Substrate's native streaming log API (`substrate#2043`).\n"
                    "• **Committed-Write State Events (PR #665)**: Calls `telemetry.Emit(ctx, ax.task.state_changed, ...)` "
                    "strictly after Postgres writes commit, with `ate.atespace`, `ate.actor.uid`, `ax.task.id`, and residency transitions."
                ),
            },
        ],
    },
]


def build_deep_dive_payload():
    return {
        "spec": "ff9cf28",
        "repo": REPO,
        "blob": BLOB,
        "substrateBlob": SUBSTRATE_BLOB,
        "sections": SECTIONS,
    }
