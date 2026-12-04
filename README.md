# AX Explained

An interactive 3D wire-protocol visualizer, Go/Protobuf/SQL code deep dive, and step-by-step GKE deployment lab for **[Google AX](https://github.com/google/ax)** (`ax.io/v1alpha1` @ `ff9cf28`) and **[Agent Substrate](https://github.com/agent-substrate/substrate)** (`v1.0.0`), inspired by [mcp-explained.com](https://mcp-explained.com/).

## Three-Stage Learning Path

1. **01 · Wire Studio** — 19 interactive 3D isometric + sequence + wire-flow lessons organized into 5 acts (*Foundations*, *Resource lifecycle*, *Inside the sandbox*, *Networking & access*, and *Operations, safety & roadmap*), paired with a 4-era Architecture Time Machine (`v0.3.1` → `241bc4d` → `ff9cf28` → `2027`).
2. **02 · Code Deep Dive** — 6 balanced technical walkthroughs with architecture diagrams, quick-reference contract tables, and syntax-highlighted Go, Protobuf, and SQL snippets linked directly to `google/ax @ ff9cf28`: *Control Plane & Leases*, *Task API Implementation*, *Workspace API & Pre-Warming*, *Gateway & Model APIs*, *Runner, Sandbox & Access*, and *Telemetry & Observability*.
3. **03 · GKE Lab** — 7 chronological hands-on steps with a persistent progress checklist covering GKE 1.37+ provisioning (Dataplane V2, Managed OTel, GMP), Agent Substrate `v1.0.0`, `ax install`, three progressive examples (`simple.yaml`, pre-warmed Workspace + plain `python:3.12-slim`, zero-secret Gemini `Gateway`), observability & troubleshooting, and teardown.

## Repository Structure

```text
ax-explained/
├── index.html               # Self-contained production HTML bundle (zero runtime dependencies)
├── ax-explained.html        # Symlink to index.html for backward-compatible deep links
├── favicon.svg              # Official Axel axolotl SVG favicon
├── vercel.json              # Vercel static deployment, rewrites & SHA-256 CSP headers
├── package.json             # Build & local dev scripts
├── assets/
│   ├── axel.svg             # Official AX mascot source SVG
│   └── fonts.css            # Embedded Geist, Geist Mono & Fragment Mono woff2 fonts
└── scripts/
    ├── build.py             # Deterministic bundler (generates index.html, favicon.svg, vercel.json CSP)
    ├── wire_data.py         # Stage 01: Wire Studio lessons (5 acts), actors, eras & guardrails
    ├── deep_dive_data.py    # Stage 02: 6 balanced Go/Proto/SQL subsystem walkthroughs
    ├── gke_lab_data.py      # Stage 03: 7-step GKE 1.37+ hands-on lab & troubleshooting
    ├── styles.py            # Light & dark theme CSS for all 3 modes
    └── app_js.py            # Zero-innerHTML interactive DOM & SVG engine
```

## Local Development & Rebuilding

```bash
# Rebuild index.html, favicon.svg, and vercel.json CSP hash
python3 scripts/build.py
# or: npm run build

# Preview locally
python3 -m http.server 3000 --bind 127.0.0.1
```

## Deploy to Vercel

This repository deploys directly to Vercel with zero external build dependencies (`index.html` is pre-built at the root):

```bash
npx vercel          # Deploy preview URL
npx vercel --prod   # Deploy production URL
```
