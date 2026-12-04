#!/usr/bin/env python3
"""Builds the self-contained AX Explained interactive web app (index.html + favicon.svg + vercel.json CSP)."""

import base64
import hashlib
import json
import pathlib
import re
import sys

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

from app_js import APP_JS
from deep_dive_data import build_deep_dive_payload
from gke_lab_data import build_gke_lab_payload
from styles import CSS
from wire_data import BLOB_URL, REPO_URL, SPEC, SUBSTRATE_URL, build_wire_payload


def extract_axel_svg() -> str:
    axel_raw = (REPO_ROOT / "assets/axel.svg").read_text(encoding="utf-8")
    match = re.search(r'(<g[^>]*id="layer1"[^>]*>.*</g>)\s*<metadata', axel_raw, re.DOTALL)
    inner = match.group(1) if match else ""
    return re.sub(r'\s+(?:inkscape|sodipodi):[a-zA-Z-]+="[^"]*"', "", inner)


def safe_json_for_script(obj) -> str:
    raw = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return raw.replace("</", "<\\/").replace("<!--", "<\\!--").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def build() -> None:
    fonts_css = (REPO_ROOT / "assets/fonts.css").read_text(encoding="utf-8").strip()
    axel_inner = extract_axel_svg()

    wire_payload = build_wire_payload()
    deep_dive_payload = build_deep_dive_payload()
    gke_lab_payload = build_gke_lab_payload()
    lesson_count = len(wire_payload["lessons"])
    deep_dive_count = len(deep_dive_payload["sections"])
    lab_step_count = len(gke_lab_payload["steps"])

    bundle_data = {
        "wire": wire_payload,
        "deepDive": deep_dive_payload,
        "gkeLab": gke_lab_payload,
    }
    script_body = f"window.__AX_DATA__={safe_json_for_script(bundle_data)};\n{APP_JS}"
    script_sha256 = base64.b64encode(hashlib.sha256(script_body.encode("utf-8")).digest()).decode("ascii")

    html = f"""<!doctype html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>AX Explained · Architecture, Code Deep Dive &amp; GKE Lab for Google AX</title>
<meta name="description" content="An interactive 3D wire-protocol visualizer, Go/Protobuf/SQL code deep dive, and hands-on GKE 1.37+ deployment lab for Google AX (github.com/google/ax @ {SPEC}) and Agent Substrate v1.0.">
<meta property="og:title" content="AX Explained · Architecture, Code Deep Dive &amp; GKE Lab for Google AX">
<meta property="og:description" content="Interactive 3D wire-protocol studio, Go/Protobuf/SQL code deep dive, and step-by-step GKE tutorial for github.com/google/ax @ {SPEC}.">
<meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#191615">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<style>
{fonts_css}
{CSS}
</style>
</head>
<body class="mode-wire">
<div class="app">
<header>
  <div class="brand">
    <a class="brand-link" href="#" aria-label="AX Explained Home">
      <svg class="axel-logo" viewBox="0 0 550 600" role="img" aria-label="Axel the AX axolotl">{axel_inner}</svg>
      <h1>AX Explained</h1>
    </a>
    <button type="button" id="btn-intro">Overview</button>
    <a class="by" href="{REPO_URL}" target="_blank" rel="noopener noreferrer" aria-label="google/ax on GitHub">
      <svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>
      <span>google/ax</span>
      <span class="spec-pill">{SPEC}</span>
    </a>
  </div>

  <nav class="mode-nav" aria-label="Learning stages">
    <button type="button" data-mode="wire" aria-pressed="true"><span class="m-num b" aria-hidden="true">01</span>Wire Studio</button>
    <button type="button" data-mode="deep-dive" aria-pressed="false"><span class="m-num p" aria-hidden="true">02</span>Code Deep Dive</button>
    <button type="button" data-mode="gke-lab" aria-pressed="false"><span class="m-num g" aria-hidden="true">03</span>GKE Lab</button>
  </nav>

  <div class="header-right">
    <div class="hver" id="hver"></div>
    <div class="theme">
      <button type="button" id="btn-light" title="Light mode" aria-label="Light mode"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button>
      <button type="button" id="btn-dark" title="Dark mode" aria-label="Dark mode"><svg viewBox="0 0 24 24"><path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/></svg></button>
    </div>
  </div>
</header>

<!-- ── MODE 1: WIRE STUDIO ── -->
<main id="wire-view" class="mode-pane">
  <section id="intro" aria-label="What is AX?">
    <div class="intro-inner">
      <p class="intro-kicker"><span>ax.io/v1alpha1 · google/ax @ {SPEC} · Agent Substrate v1.0</span></p>
      <h2>What is AX?</h2>
      <p class="intro-lead">AX (<a href="{REPO_URL}" target="_blank" rel="noopener noreferrer" style="color:var(--fg)">github.com/google/ax</a>) is a declarative orchestrator built to run millions of sandboxed autonomous agent workloads per Kubernetes cluster on top of <a href="{SUBSTRATE_URL}" target="_blank" rel="noopener noreferrer" style="color:var(--fg)">Agent Substrate</a>.</p>
      <dl class="intro-facts">
        <dt>4 Primitives</dt><dd><code>Workspace</code> (pre-warmed snapshot), <code>Gateway</code> (egress allowlist + secret swap), <code>Model</code> (LLM ref), and <code>Task</code> (gVisor sandbox)</dd>
        <dt>Runner Volume</dt><dd><code>ax-runner-volume</code> mounts read-only at <code>/opt/ax</code> — any plain OCI image works with zero AX binaries baked in</dd>
        <dt>Outside-In Trust</dt><dd>Sandboxes are untrusted (<code>#688</code>); <code>ax-server</code> pushes specs via <code>atenet-router</code> mTLS and blocks workers with <code>NetworkPolicy</code></dd>
        <dt>Zero-Compute Idle</dt><dd>Tasks start <code>Suspended</code>; <code>ax suspend</code> checkpoints rootfs + <code>/workspace</code> to GCS and frees 100% of worker CPU/RAM</dd>
      </dl>
      <div class="intro-path" role="navigation" aria-label="3-Stage Learning Path">
        <button type="button" id="intro-start" class="path-card primary">
          <span class="path-num b">01</span>
          <span class="path-body">
            <strong>Wire Studio <small>{lesson_count} interactive flows</small></strong>
            <em>Trace RPCs, S/X leases, sandboxes, networking &amp; eras in 3D</em>
          </span>
          <span class="path-arr" aria-hidden="true">→</span>
        </button>
        <a class="path-card" href="#deep-dive/control-plane">
          <span class="path-num p">02</span>
          <span class="path-body">
            <strong>Code Deep Dive <small>{deep_dive_count} walkthroughs</small></strong>
            <em>Read Go, Protobuf &amp; SQL implementations across every subsystem</em>
          </span>
          <span class="path-arr" aria-hidden="true">→</span>
        </a>
        <a class="path-card" href="#gke-lab/step-0">
          <span class="path-num g">03</span>
          <span class="path-body">
            <strong>GKE Lab <small>{lab_step_count} hands-on steps</small></strong>
            <em>Deploy Substrate v1.0 + AX on GKE 1.37+, run workloads &amp; observe</em>
          </span>
          <span class="path-arr" aria-hidden="true">→</span>
        </a>
      </div>
      <p class="intro-jump">Jump directly: <a href="#primitives">4 Primitives</a> · <a href="#prewarm">Workspace Pre-Warming</a> · <a href="#gateway">Gateway &amp; Secrets</a> · <a href="#runner">Runner Internals</a> · <a href="#telemetry">OTel &amp; --trace</a> · <a href="#guardrails">Security Guardrails</a> · <a href="#create@241bc4d">Time Machine</a></p>
    </div>
  </section>

  <section id="left" class="panel" aria-label="Lessons">
    <div class="ph"><h2>01 · Wire Studio</h2><span class="subtag">{lesson_count} flows · 5 acts</span><div class="mpick"><button type="button" id="btn-lessons" aria-expanded="false" aria-controls="list"><span id="bl-name">Lessons</span></button><button type="button" id="btn-ver" aria-expanded="false" aria-controls="tm-line"><span id="bv-name">Era</span></button></div></div>
    <div class="tm" id="tm" role="group" aria-label="Architecture version"><div class="tmh"><span>Architecture Era</span><b id="tm-cur"></b></div><div class="tml" id="tm-line"></div></div>
    <div id="list"></div>
  </section>

  <section id="center">
    <div class="stage">
      <div class="stagebar"><div id="caption" aria-live="polite"></div><div class="sbr"><div class="views" id="variants" role="group" aria-label="Mode" hidden></div><div class="views"><button type="button" data-view="network" aria-pressed="true">Network</button><button type="button" data-view="sequence" aria-pressed="false">Sequence</button></div></div></div>
      <div class="stagebody"><div id="viewnet"><svg id="net" viewBox="0 0 1000 560" preserveAspectRatio="xMidYMid meet" aria-label="Isometric architecture diagram"></svg></div>
      <div id="seqwrap" hidden><svg id="seq" viewBox="0 0 1000 520" preserveAspectRatio="xMidYMin meet" aria-label="Wire sequence diagram"></svg></div></div>
    </div>
    <div class="flow">
      <div class="fh">
        <h2>Wire flow <span id="flowcount"></span></h2>
        <div id="legend">
          <span><i class="dot k-req"></i>CLI / gRPC req</span>
          <span><i class="dot k-res"></i>gRPC res</span>
          <span><i class="dot k-sql"></i>Postgres SQL</span>
          <span><i class="dot k-sub"></i>Substrate RPC</span>
          <span><i class="dot k-http"></i>HTTP / mTLS</span>
          <span><i class="dot k-err"></i>Error / Guardrail</span>
        </div>
        <div class="ctrl">
          <button type="button" id="btn-play" title="Play / pause (space)"></button>
          <button type="button" id="btn-prev" title="Previous message (←)" aria-label="Previous message"><svg viewBox="0 0 24 24"><path d="M15 5l-8 7 8 7z"/></svg></button>
          <button type="button" id="btn-step" title="Next message (→)">Step<svg viewBox="0 0 24 24"><path d="M9 5l8 7-8 7z"/></svg></button>
          <button type="button" id="btn-reset" title="Back to the start">Reset</button>
          <button type="button" id="btn-speed" title="Playback speed">1x</button>
        </div>
      </div>
      <div id="tablewrap"><table id="flowt"><colgroup><col style="width:50px"><col style="width:15%"><col style="width:15%"><col style="width:28%"><col></colgroup><thead><tr><th>#</th><th>From</th><th>To</th><th>Wire / Method</th><th>Detail</th></tr></thead><tbody id="tbody"></tbody></table></div>
    </div>
  </section>

  <aside id="right" class="panel" aria-label="Overview">
    <div class="ovw">
      <div class="ovh"><h3 id="ov-title"></h3></div>
      <div id="ov-name"></div>
      <div id="ov-ns" class="nsbox" hidden><span class="nstag">Inside the gVisor Sandbox</span><p>Runs as PID 1 from read-only <code>/opt/ax/ax-runner</code>. Drops commands to UID 1000, materializes <code>/run/ax/*</code>, and serves <code>127.0.0.1:8099</code> over loopback.</p></div>
      <p id="ov-sum"></p>
      <div id="ov-deep"></div>
      <div id="ov-facts"></div>
      <div id="ov-more"></div>
    </div>
    <div class="insp-h"><h2>Wire Payload</h2><button type="button" class="copy-btn" id="btn-copy">Copy JSON</button></div>
    <div id="insp"></div>
    <div id="wire-pager" class="wire-pager"></div>
    <div class="foot">AX <code>ax.io/v1alpha1</code> (<a href="{REPO_URL}" target="_blank" rel="noopener noreferrer">github.com/google/ax</a> @ <code>{SPEC}</code>) + <a href="{SUBSTRATE_URL}" target="_blank" rel="noopener noreferrer">Agent Substrate v1.0</a>.<br>Shortcuts: <kbd>Space</kbd> play/pause · <kbd>←</kbd> <kbd>→</kbd> step · Click any row or node to inspect.</div>
  </aside>
</main>

<!-- ── MODE 2: CODE DEEP DIVE ── -->
<div id="deep-dive-view" class="mode-pane reader-layout">
  <aside class="reader-rail" aria-label="Deep Dive Table of Contents">
    <div class="rail-head">
      <h2>02 · Code Deep Dive</h2>
      <p>Go, Protobuf &amp; SQL internals from <code>google/ax @ {SPEC}</code></p>
    </div>
    <nav class="rail-list" id="dd-rail"></nav>
  </aside>
  <main class="reader-canvas" id="dd-canvas" aria-label="Code Deep Dive"></main>
</div>

<!-- ── MODE 3: GKE LAB ── -->
<div id="gke-lab-view" class="mode-pane reader-layout">
  <aside class="reader-rail" aria-label="GKE Lab Steps">
    <div class="rail-head">
      <h2>03 · GKE Lab</h2>
      <p>Deploy Substrate v1.0 + AX on GKE 1.37+, run workloads &amp; troubleshoot</p>
      <div class="lab-progress">
        <div class="lab-prog-meta"><span id="lab-prog-text">0 / {lab_step_count} completed</span><span id="lab-prog-pct">0%</span></div>
        <div class="lab-prog-track"><div class="lab-prog-bar" id="lab-prog-bar" style="width:0%"></div></div>
      </div>
    </div>
    <nav class="rail-list" id="lab-rail"></nav>
  </aside>
  <main class="reader-canvas" id="lab-canvas" aria-label="GKE Hands-On Lab"></main>
</div>

<div id="riskpop" role="dialog" aria-live="polite" hidden></div>
<nav id="mbar" aria-label="Playback">
  <button type="button" id="mb-prev" aria-label="Previous message"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button>
  <button type="button" id="mb-play" aria-label="Play"></button>
  <button type="button" id="mb-next" aria-label="Next message"><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg></button>
  <button type="button" id="mb-log" aria-expanded="false" aria-controls="tablewrap"><span>Log</span><span id="mb-count"></span></button>
  <button type="button" id="mb-lesson"><span id="mb-lname"></span><svg viewBox="0 0 24 24"><path d="M5 12h13M13 6l6 6-6 6"/></svg></button>
</nav>
</div>
<script>{script_body}</script>
</body>
</html>
"""

    out_path = REPO_ROOT / "index.html"
    out_path.write_text(html, encoding="utf-8")

    favicon_svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 112 72">{axel_inner}</svg>\n'
    (REPO_ROOT / "favicon.svg").write_text(favicon_svg, encoding="utf-8")

    csp = (
        "default-src 'self'; "
        f"script-src 'sha256-{script_sha256}'; "
        "style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data:; "
        "font-src 'self' data:; "
        "object-src 'none'; "
        "base-uri 'none'; "
        "frame-ancestors 'self'"
    )
    vercel_cfg = {
        "$schema": "https://openapi.vercel.sh/vercel.json",
        "version": 2,
        "buildCommand": None,
        "outputDirectory": ".",
        "cleanUrls": True,
        "trailingSlash": False,
        "rewrites": [{"source": "/ax-explained.html", "destination": "/index.html"}],
        "headers": [
            {
                "source": "/favicon.svg",
                "headers": [{"key": "Cache-Control", "value": "public, max-age=86400, stale-while-revalidate=604800"}],
            },
            {
                "source": "/(.*)",
                "headers": [
                    {"key": "Content-Security-Policy", "value": csp},
                    {"key": "X-Content-Type-Options", "value": "nosniff"},
                    {"key": "X-Frame-Options", "value": "SAMEORIGIN"},
                    {"key": "Referrer-Policy", "value": "strict-origin-when-cross-origin"},
                    {"key": "Permissions-Policy", "value": "camera=(), microphone=(), geolocation=()"},
                ],
            },
        ],
    }
    (REPO_ROOT / "vercel.json").write_text(json.dumps(vercel_cfg, indent=2) + "\n", encoding="utf-8")

    print(
        f"Built {out_path} ({len(html.encode('utf-8')):,} bytes) · "
        f"{lesson_count} wire lessons · {len(deep_dive_payload['sections'])} deep-dive sections · "
        f"{len(gke_lab_payload['steps'])} GKE lab steps · CSP sha256-{script_sha256}"
    )


if __name__ == "__main__":
    build()
