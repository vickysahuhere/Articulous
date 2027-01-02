"""Articulous v2.0 — Precision Warm Studio Desktop UI."""

HTML_UI = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Articulous</title>
<style>
  :root {
    /* Refined Warm Studio Palette — Neutral Architectural Surfaces + Saffron Focus */
    --bg: #F6F3EF;
    --bg-warm: #F2ECE4;
    --surface: #FFFFFF;
    --surface-glass: rgba(255, 255, 255, 0.84);
    --surface-subtle: #FAF8F5;
    --surface-inset: #F3EFEA;
    --surface-dark: #161412;

    --border: rgba(22, 20, 18, 0.08);
    --border-strong: rgba(22, 20, 18, 0.14);
    --border-accent: rgba(255, 92, 0, 0.28);

    --ink: #161412;
    --ink-2: #524D47;
    --ink-3: #8A8279;

    --accent: #FF5C00;
    --accent-hi: #FF7526;
    --accent-deep: #DC4C00;
    --accent-soft: #FFF1E8;
    --accent-glow: rgba(255, 92, 0, 0.26);

    --ok: #10B981;
    --ok-ink: #047857;
    --ok-soft: #ECFDF5;
    --ok-border: rgba(16, 185, 129, 0.24);

    --warn: #D97706;
    --warn-ink: #B45309;
    --warn-soft: #FFFBEB;
    --warn-border: rgba(217, 119, 6, 0.26);

    --err: #E11D48;
    --err-ink: #BE123C;
    --err-soft: #FFF1F2;
    --err-border: rgba(225, 29, 72, 0.24);

    --shadow-card:
      0 1px 2px rgba(22, 20, 18, 0.04),
      0 6px 20px rgba(22, 20, 18, 0.045),
      inset 0 1px 0 rgba(255, 255, 255, 0.9);
    --shadow-elevated:
      0 2px 6px rgba(22, 20, 18, 0.06),
      0 16px 36px rgba(22, 20, 18, 0.09),
      inset 0 1px 0 rgba(255, 255, 255, 0.95);
    --shadow-accent:
      0 1px 2px rgba(220, 76, 0, 0.25),
      0 8px 20px rgba(255, 92, 0, 0.28),
      inset 0 1px 0 rgba(255, 255, 255, 0.34);

    --r-xl: 20px;
    --r-lg: 15px;
    --r-md: 11px;
    --r-sm: 8px;

    --font-sans: "Segoe UI Variable Text", "Segoe UI Variable Display", -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", system-ui, sans-serif;
    --font-display: "Segoe UI Variable Display", -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", system-ui, sans-serif;
    --font-mono: "Cascadia Code", "SF Mono", "JetBrains Mono", ui-monospace, Consolas, monospace;
  }

  * {
    box-sizing: border-box;
    user-select: none;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
  }

  input, .selectable, pre { user-select: text; }

  html, body {
    margin: 0;
    padding: 0;
    width: 100%;
    min-height: 100%;
    background: var(--bg);
    color: var(--ink);
    font-family: var(--font-sans);
    font-size: 13px;
    line-height: 1.4;
  }

  /* Slim refined scrollbars */
  ::-webkit-scrollbar { width: 5px; height: 5px; }
  ::-webkit-scrollbar-track { background: transparent; }
  ::-webkit-scrollbar-thumb {
    background: rgba(22, 20, 18, 0.16);
    border-radius: 999px;
  }
  ::-webkit-scrollbar-thumb:hover { background: rgba(22, 20, 18, 0.30); }

  /* Subtle warm studio backdrop with whisper micro-grid texture */
  .backdrop {
    position: fixed;
    inset: 0;
    z-index: 0;
    pointer-events: none;
    background:
      radial-gradient(620px 320px at 90% -8%, rgba(255, 92, 0, 0.095) 0%, transparent 62%),
      radial-gradient(520px 340px at 6% 104%, rgba(255, 145, 77, 0.08) 0%, transparent 60%),
      linear-gradient(180deg, #FAF8F5 0%, #F4F0EA 100%);
  }

  .app-shell {
    position: relative;
    z-index: 1;
    min-height: 100vh;
    width: 100%;
    display: flex;
    flex-direction: column;
    overflow-x: clip;
  }

  /* ── Header ───────────────────────────────────────── */
  .header {
    position: sticky;
    top: 0;
    z-index: 25;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    height: 54px;
    padding: 0 16px;
    background: rgba(250, 248, 245, 0.80);
    backdrop-filter: blur(20px) saturate(160%);
    -webkit-backdrop-filter: blur(20px) saturate(160%);
    border-bottom: 1px solid var(--border);
  }

  .brand {
    display: flex;
    align-items: center;
    gap: 9px;
    flex-shrink: 0;
  }

  .logo-mark {
    width: 30px;
    height: 30px;
    border-radius: 9px;
    background: linear-gradient(155deg, #FF7B2B 0%, #FF5C00 58%, #DC4C00 100%);
    box-shadow:
      0 2px 8px rgba(255, 92, 0, 0.30),
      inset 0 1px 0 rgba(255, 255, 255, 0.42);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  .brand-stack {
    display: flex;
    align-items: baseline;
    gap: 5px;
  }

  .brand-title {
    font-family: var(--font-display);
    font-size: 15px;
    font-weight: 700;
    letter-spacing: -0.025em;
    color: var(--ink);
  }

  .brand-ver {
    font-family: var(--font-mono);
    font-size: 9.5px;
    font-weight: 600;
    color: var(--ink-3);
    letter-spacing: 0.01em;
  }

  .header-right {
    display: flex;
    align-items: center;
    gap: 6px;
    min-width: 0;
  }

  .blend-chip {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    max-width: 196px;
    height: 28px;
    padding: 0 10px 0 9px;
    border-radius: 999px;
    background: var(--surface);
    border: 1px solid var(--border);
    box-shadow: 0 1px 2px rgba(22, 20, 18, 0.04);
    font-size: 11px;
    font-weight: 600;
    color: var(--ink-2);
    white-space: nowrap;
    overflow: hidden;
    min-width: 0;
  }

  .blend-chip.connected {
    color: var(--ink);
    border-color: var(--ok-border);
  }

  .blend-name {
    display: inline-flex;
    min-width: 0;
    overflow: hidden;
    white-space: nowrap;
  }
  .blend-stem {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .blend-ext {
    flex-shrink: 0;
    color: var(--ink-3);
  }

  .status-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #C9C3BB;
    flex-shrink: 0;
    transition: background 0.25s ease, box-shadow 0.25s ease;
  }
  .status-dot.ok {
    background: var(--ok);
    box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.18);
  }
  .status-dot.warn {
    background: #F59E0B;
    box-shadow: 0 0 0 3px rgba(245, 158, 11, 0.18);
  }
  .status-dot.err {
    background: var(--err);
    box-shadow: 0 0 0 3px rgba(225, 29, 72, 0.18);
  }
  .status-dot.live-pulse {
    background: var(--ok);
    animation: dotPulse 2s ease-in-out infinite;
  }
  @keyframes dotPulse {
    0%, 100% { box-shadow: 0 0 0 2.5px rgba(16, 185, 129, 0.22); }
    50% { box-shadow: 0 0 0 5.5px rgba(16, 185, 129, 0.04); }
  }

  .icon-btn {
    width: 28px;
    height: 28px;
    padding: 0;
    border-radius: 999px;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--ink-2);
    box-shadow: 0 1px 2px rgba(22, 20, 18, 0.04);
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    transition: transform 0.14s ease, border-color 0.16s ease, color 0.16s ease, background 0.16s ease;
  }
  .icon-btn:hover {
    border-color: var(--border-accent);
    background: var(--accent-soft);
    color: var(--accent-deep);
    transform: translateY(-0.5px);
  }
  .icon-btn:active { transform: scale(0.95); }

  /* ── Main Scroll Container ────────────────────────── */
  .main {
    flex: 1;
    width: 100%;
    max-width: 560px;
    margin: 0 auto;
    padding: 12px 15px 92px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .view-stack {
    display: flex;
    flex-direction: column;
    gap: 10px;
    animation: fadeUp 0.22s ease-out;
  }
  @keyframes fadeUp {
    from { opacity: 0; transform: translateY(4px); }
    to { opacity: 1; transform: translateY(0); }
  }

  .hidden { display: none !important; }

  /* ── Surface Cards ────────────────────────────────── */
  .card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--r-xl);
    box-shadow: var(--shadow-card);
  }

  /* ── Hero Status & Signal Flow Card (Deck) ────────── */
  .hero-card {
    padding: 14px 15px 13px;
    position: relative;
    overflow: hidden;
  }

  .hero-card::before {
    content: "";
    position: absolute;
    left: 20px;
    right: 20px;
    top: 0;
    height: 2.5px;
    border-radius: 0 0 999px 999px;
    background: transparent;
    transition: background 0.3s ease, opacity 0.3s ease;
    opacity: 0;
  }

  .hero-card.live::before {
    background: linear-gradient(90deg, #10B981 0%, #34D399 52%, rgba(255, 92, 0, 0.85) 100%);
    opacity: 1;
  }

  .hero-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }

  .hero-meta {
    display: flex;
    flex-direction: column;
    gap: 3px;
    min-width: 0;
  }

  .hero-eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-family: var(--font-mono);
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--ink-3);
  }
  .hero-card.live .hero-eyebrow { color: var(--ok-ink); }

  .hero-headline {
    font-family: var(--font-display);
    font-size: 20px;
    font-weight: 700;
    letter-spacing: -0.03em;
    line-height: 1.15;
    color: var(--ink);
  }

  .hero-sub {
    font-size: 11.5px;
    color: var(--ink-2);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  /* Tactile Power Button */
  .power-btn {
    height: 40px;
    padding: 0 16px 0 13px;
    border-radius: 999px;
    border: 1px solid rgba(220, 76, 0, 0.15);
    background: linear-gradient(180deg, var(--accent-hi) 0%, var(--accent) 55%, var(--accent-deep) 100%);
    color: #FFFFFF;
    font-family: var(--font-sans);
    font-size: 12.5px;
    font-weight: 650;
    letter-spacing: -0.01em;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 7px;
    flex-shrink: 0;
    box-shadow: var(--shadow-accent);
    transition: transform 0.14s ease, box-shadow 0.2s ease, background 0.2s ease, color 0.2s ease, border-color 0.2s ease;
  }
  .power-btn:hover {
    transform: translateY(-1px);
    box-shadow:
      0 2px 4px rgba(220, 76, 0, 0.24),
      0 12px 26px rgba(255, 92, 0, 0.34),
      inset 0 1px 0 rgba(255, 255, 255, 0.42);
  }
  .power-btn:active { transform: scale(0.96); }
  .power-btn:disabled { opacity: 0.65; cursor: wait; transform: none; }

  .power-btn.live {
    background: var(--surface-dark);
    border-color: rgba(22, 20, 18, 0.9);
    color: #FFFFFF;
    box-shadow: 0 6px 16px rgba(22, 20, 18, 0.18), inset 0 1px 0 rgba(255, 255, 255, 0.12);
  }
  .power-btn.live:hover {
    background: #27221E;
    box-shadow: 0 8px 20px rgba(22, 20, 18, 0.24), inset 0 1px 0 rgba(255, 255, 255, 0.16);
  }

  /* Integrated Signal Pipeline */
  .pipe-divider {
    height: 1px;
    background: var(--border);
    margin: 14px 0 13px;
  }

  .pipeline {
    display: grid;
    grid-template-columns: auto 1fr auto 1fr auto;
    align-items: center;
    gap: 8px;
    padding: 0 2px;
  }

  .pipe-station {
    display: flex;
    align-items: center;
    gap: 8px;
    min-width: 0;
  }

  .pipe-icon {
    width: 30px;
    height: 30px;
    border-radius: 10px;
    background: var(--surface-inset);
    border: 1px solid var(--border);
    color: var(--ink-3);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    transition: all 0.25s ease;
  }
  .pipe-station.on .pipe-icon {
    background: var(--ok-soft);
    border-color: var(--ok-border);
    color: var(--ok-ink);
  }
  .pipe-station.warn .pipe-icon {
    background: var(--warn-soft);
    border-color: var(--warn-border);
    color: var(--warn-ink);
  }

  .pipe-info {
    display: flex;
    flex-direction: column;
    gap: 1px;
    min-width: 0;
  }
  .pipe-name {
    font-size: 11px;
    font-weight: 650;
    letter-spacing: -0.01em;
    color: var(--ink);
    line-height: 1.15;
    white-space: nowrap;
  }
  .pipe-state {
    font-size: 10px;
    font-weight: 500;
    color: var(--ink-3);
    line-height: 1.15;
    white-space: nowrap;
  }
  .pipe-station.on .pipe-state { color: var(--ok-ink); font-weight: 600; }
  .pipe-station.warn .pipe-state { color: var(--warn-ink); font-weight: 600; }

  .pipe-rail {
    position: relative;
    height: 2px;
    min-width: 14px;
    border-radius: 999px;
    background: rgba(22, 20, 18, 0.09);
    overflow: hidden;
  }
  .pipe-rail.active {
    background: rgba(16, 185, 129, 0.24);
  }
  .pipe-rail.active::after {
    content: "";
    position: absolute;
    inset: 0;
    width: 45%;
    background: linear-gradient(90deg, transparent, #10B981, transparent);
    animation: flowPulse 1.6s linear infinite;
  }
  @keyframes flowPulse {
    from { transform: translateX(-100%); }
    to { transform: translateX(260%); }
  }

  /* ── Metrics Strip ────────────────────────────────── */
  .metrics-card {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    overflow: hidden;
  }

  .metric-cell {
    padding: 12px 13px;
    display: flex;
    flex-direction: column;
    gap: 3px;
    min-width: 0;
    position: relative;
  }
  .metric-cell + .metric-cell::before {
    content: "";
    position: absolute;
    left: 0;
    top: 12px;
    bottom: 12px;
    width: 1px;
    background: var(--border);
  }

  .metric-lbl {
    font-size: 10.5px;
    font-weight: 500;
    color: var(--ink-3);
    display: flex;
    align-items: center;
    gap: 5px;
    white-space: nowrap;
  }

  .metric-val {
    font-family: var(--font-display);
    font-size: 16px;
    font-weight: 700;
    letter-spacing: -0.025em;
    color: var(--ink);
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .metric-val.accent { color: var(--accent-deep); }

  /* ── MCP Endpoint Card ────────────────────────────── */
  .endpoint-card {
    padding: 13px 14px 14px;
    display: flex;
    flex-direction: column;
    gap: 9px;
  }

  .card-eyebrow-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }

  .eyebrow {
    font-family: var(--font-mono);
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--ink-3);
  }

  .pill-badge {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    height: 19px;
    padding: 0 7px;
    border-radius: 999px;
    font-family: var(--font-mono);
    font-size: 9.5px;
    font-weight: 600;
    background: var(--surface-inset);
    color: var(--ink-2);
    border: 1px solid var(--border);
  }
  .pill-badge.ok {
    background: var(--ok-soft);
    color: var(--ok-ink);
    border-color: var(--ok-border);
  }
  .pill-badge.warn {
    background: var(--warn-soft);
    color: var(--warn-ink);
    border-color: var(--warn-border);
  }
  .pill-badge.err {
    background: var(--err-soft);
    color: var(--err-ink);
    border-color: var(--err-border);
  }
  .pill-badge.accent {
    background: var(--accent-soft);
    color: var(--accent-deep);
    border-color: var(--border-accent);
  }

  .url-box {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 8px 10px;
    border-radius: var(--r-md);
    background: var(--surface-subtle);
    border: 1px solid var(--border);
    cursor: pointer;
    transition: border-color 0.16s ease, background 0.16s ease;
  }
  .url-box:hover {
    border-color: var(--border-strong);
    background: #FFFFFF;
  }

  .url-display {
    flex: 1;
    min-width: 0;
    font-family: var(--font-mono);
    font-size: 10.6px;
    font-weight: 500;
    color: var(--ink-2);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .url-scheme { color: var(--ink-3); }
  .url-host { color: var(--ink); font-weight: 600; }
  .url-path { color: var(--accent-deep); font-weight: 700; }

  .url-actions {
    display: grid;
    grid-template-columns: 1fr auto;
    gap: 7px;
  }

  /* ── Quick Connect Grid ───────────────────────────── */
  .connect-card {
    padding: 13px 14px;
    display: flex;
    flex-direction: column;
    gap: 9px;
  }

  .client-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 7px;
  }

  .client-tile {
    height: 60px;
    border-radius: var(--r-md);
    border: 1px solid var(--border);
    background: var(--surface-subtle);
    color: var(--ink);
    cursor: pointer;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 5px;
    font-family: var(--font-sans);
    font-size: 11px;
    font-weight: 600;
    transition: all 0.15s ease;
  }
  .client-tile:hover {
    background: var(--surface);
    border-color: var(--border-accent);
    color: var(--accent-deep);
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(22, 20, 18, 0.06);
  }
  .client-tile:active { transform: scale(0.96); }
  .client-tile.copied {
    background: var(--ok-soft);
    border-color: var(--ok-border);
    color: var(--ok-ink);
  }

  .client-glyph {
    width: 22px;
    height: 22px;
    border-radius: 7px;
    background: var(--surface);
    border: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--ink-2);
    transition: color 0.15s ease, border-color 0.15s ease;
  }
  .client-tile:hover .client-glyph {
    color: var(--accent);
    border-color: var(--border-accent);
  }
  .client-tile.copied .client-glyph {
    color: var(--ok-ink);
    border-color: var(--ok-border);
  }

  /* ── Buttons ──────────────────────────────────────── */
  .btn {
    height: 33px;
    padding: 0 12px;
    border-radius: var(--r-md);
    border: 1px solid var(--border-strong);
    background: var(--surface);
    color: var(--ink);
    font-family: var(--font-sans);
    font-size: 11.5px;
    font-weight: 600;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    flex-shrink: 0;
    white-space: nowrap;
    box-shadow: 0 1px 2px rgba(22, 20, 18, 0.04);
    transition: all 0.14s ease;
  }
  .btn:hover {
    background: var(--surface-subtle);
    border-color: rgba(22, 20, 18, 0.22);
  }
  .btn:active { transform: scale(0.97); }
  .btn:disabled { opacity: 0.55; cursor: wait; }

  .btn.sm {
    height: 27px;
    padding: 0 10px;
    border-radius: var(--r-sm);
    font-size: 11px;
  }

  .btn.primary {
    background: var(--ink);
    border-color: var(--ink);
    color: #FFFFFF;
    box-shadow: 0 2px 6px rgba(22, 20, 18, 0.14);
  }
  .btn.primary:hover {
    background: #2C2723;
    border-color: #2C2723;
  }

  .btn.accent {
    background: linear-gradient(180deg, var(--accent-hi) 0%, var(--accent) 100%);
    border-color: rgba(220, 76, 0, 0.45);
    color: #FFFFFF;
    box-shadow: var(--shadow-accent);
  }
  .btn.accent:hover { filter: brightness(1.03); }

  .btn.danger {
    color: var(--err-ink);
    border-color: var(--err-border);
    background: var(--err-soft);
  }
  .btn.danger:hover {
    background: #FFE4E6;
    border-color: rgba(225, 29, 72, 0.4);
  }

  /* ── Dev Mode Console Panel ───────────────────────── */
  .dev-console {
    overflow: hidden;
    background: var(--surface-dark);
    border-color: #2A2521;
    color: #EAE3DC;
  }

  .console-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 9px 12px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    background: rgba(255, 255, 255, 0.025);
  }

  .console-title {
    display: flex;
    align-items: center;
    gap: 8px;
    font-family: var(--font-mono);
    font-size: 10.5px;
    color: #B8AEA3;
  }

  .win-dots {
    display: inline-flex;
    gap: 5px;
  }
  .win-dots span {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.18);
  }
  .win-dots span:nth-child(1) { background: #FF5F56; }
  .win-dots span:nth-child(2) { background: #FFBD2E; }
  .win-dots span:nth-child(3) { background: #27C93F; }

  .console-copy {
    height: 22px;
    padding: 0 8px;
    border-radius: 6px;
    border: 1px solid rgba(255, 255, 255, 0.14);
    background: rgba(255, 255, 255, 0.06);
    color: #E7DFD7;
    font-family: var(--font-mono);
    font-size: 9.5px;
    cursor: pointer;
    transition: background 0.14s ease;
  }
  .console-copy:hover { background: rgba(255, 255, 255, 0.14); }

  .log-box {
    margin: 0;
    max-height: 156px;
    overflow-y: auto;
    padding: 10px 12px;
    font-family: var(--font-mono);
    font-size: 10.2px;
    line-height: 1.55;
    white-space: pre-wrap;
    word-break: break-word;
    color: #D6CEC5;
  }
  .log-line-ts { color: #7C736A; }
  .log-line-ok { color: #6EE7B7; }
  .log-line-warn { color: #FCD34D; }
  .log-line-err { color: #FDA4AF; }
  .log-line-accent { color: #FDBA74; }

  /* ── Doctor Tab ───────────────────────────────────── */
  .doc-hero {
    padding: 14px 15px;
    display: flex;
    align-items: center;
    gap: 13px;
  }

  .health-ring {
    position: relative;
    width: 48px;
    height: 48px;
    flex-shrink: 0;
  }
  .health-ring svg {
    width: 48px;
    height: 48px;
    transform: rotate(-90deg);
  }
  .health-ring-num {
    position: absolute;
    inset: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: var(--font-mono);
    font-size: 11.5px;
    font-weight: 700;
    color: var(--ink);
  }

  .doc-hero-body {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .doc-verdict {
    font-family: var(--font-display);
    font-size: 14.5px;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--ink);
  }

  .doc-badges {
    display: flex;
    align-items: center;
    gap: 5px;
    flex-wrap: wrap;
  }

  .doc-stack {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .doc-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--r-lg);
    padding: 11px 13px 11px 13px;
    box-shadow: var(--shadow-card);
    position: relative;
    overflow: hidden;
    transition: border-color 0.15s ease;
  }
  .doc-card::before {
    content: "";
    position: absolute;
    left: 0;
    top: 10px;
    bottom: 10px;
    width: 3px;
    border-radius: 0 3px 3px 0;
    background: var(--ok);
    opacity: 0.65;
  }
  .doc-card.warn { border-color: var(--warn-border); background: #FFFEFA; }
  .doc-card.warn::before { background: #F59E0B; opacity: 1; }
  .doc-card.error { border-color: var(--err-border); background: #FFFCFD; }
  .doc-card.error::before { background: var(--err); opacity: 1; }

  .doc-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    cursor: pointer;
  }

  .doc-title-wrap {
    display: flex;
    align-items: center;
    gap: 9px;
    min-width: 0;
  }

  .doc-ico {
    width: 22px;
    height: 22px;
    border-radius: 7px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    background: var(--ok-soft);
    color: var(--ok-ink);
  }
  .doc-card.warn .doc-ico { background: #FEF3C7; color: #B45309; }
  .doc-card.error .doc-ico { background: #FFE4E6; color: var(--err-ink); }

  .doc-name {
    font-size: 12.5px;
    font-weight: 650;
    color: var(--ink);
    letter-spacing: -0.01em;
  }

  .doc-detail {
    margin-top: 7px;
    padding-top: 7px;
    border-top: 1px solid var(--border);
    font-size: 11.5px;
    line-height: 1.45;
    color: var(--ink-2);
    word-break: break-word;
  }

  /* ── Hub / Connectors Tab ────────────────────────── */
  .seg-control {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 4px;
    padding: 4px;
    border-radius: 13px;
    background: var(--surface-inset);
    border: 1px solid var(--border);
  }
  .seg-btn {
    height: 31px;
    border: none;
    border-radius: 9.5px;
    background: transparent;
    color: var(--ink-2);
    font-family: var(--font-sans);
    font-size: 11.5px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.16s ease;
  }
  .seg-btn:hover { color: var(--ink); }
  .seg-btn.active {
    background: var(--surface);
    color: var(--ink);
    box-shadow: 0 1px 4px rgba(22, 20, 18, 0.08);
  }

  .hub-sec-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 2px 2px 0;
  }

  .mod-card {
    overflow: hidden;
  }
  .mod-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 12px 14px;
  }
  .mod-row + .mod-row { border-top: 1px solid var(--border); }
  .mod-left {
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
  }
  .mod-ico {
    width: 32px;
    height: 32px;
    border-radius: 10px;
    background: var(--surface-inset);
    border: 1px solid var(--border);
    color: var(--ink-2);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    transition: all 0.18s ease;
  }
  .mod-ico.on {
    background: var(--accent-soft);
    border-color: var(--border-accent);
    color: var(--accent-deep);
  }
  .mod-meta {
    display: flex;
    flex-direction: column;
    gap: 1.5px;
    min-width: 0;
  }
  .mod-name-row {
    display: flex;
    align-items: center;
    gap: 6px;
  }
  .mod-name {
    font-size: 12.5px;
    font-weight: 650;
    color: var(--ink);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .mod-sub {
    font-size: 10.8px;
    color: var(--ink-3);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .folder-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .folder-card {
    padding: 11px 13px;
    display: flex;
    flex-direction: column;
    gap: 9px;
    transition: opacity 0.18s ease, border-color 0.18s ease;
  }
  .folder-card.disabled { opacity: 0.66; }
  .folder-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }
  .folder-title-wrap {
    display: flex;
    align-items: center;
    gap: 9px;
    min-width: 0;
  }
  .folder-alias {
    font-size: 12.5px;
    font-weight: 650;
    color: var(--ink);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .folder-path {
    font-family: var(--font-mono);
    font-size: 10px;
    color: var(--ink-3);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    max-width: 250px;
  }
  .folder-perms {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    padding-top: 8px;
    border-top: 1px solid var(--border);
  }
  .perm-chips {
    display: flex;
    align-items: center;
    gap: 5px;
  }
  .perm-chip {
    height: 23px;
    padding: 0 8.5px;
    border-radius: 999px;
    border: 1px solid var(--border);
    background: var(--surface-subtle);
    color: var(--ink-3);
    font-size: 10.2px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.14s ease;
  }
  .perm-chip.readonly {
    cursor: default;
    background: var(--ok-soft);
    border-color: var(--ok-border);
    color: var(--ok-ink);
  }
  .perm-chip.write-on {
    background: var(--warn-soft);
    border-color: var(--warn-border);
    color: var(--warn-ink);
  }
  .perm-chip.delete-on {
    background: var(--err-soft);
    border-color: var(--err-border);
    color: var(--err-ink);
  }
  .folder-remove {
    height: 23px;
    padding: 0 7px;
    border-radius: 7px;
    border: 1px solid transparent;
    background: transparent;
    color: var(--ink-3);
    font-size: 10.5px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.14s ease;
  }
  .folder-remove:hover {
    background: var(--err-soft);
    color: var(--err-ink);
    border-color: var(--err-border);
  }

  .empty-hub {
    padding: 18px 14px;
    text-align: center;
    color: var(--ink-2);
    font-size: 11.5px;
    line-height: 1.45;
  }

  .tool-tag.t-folders { background: #EEF2FF; color: #3730A3; border-color: rgba(55, 48, 163, 0.18); }
  .tool-tag.t-davinci { background: #FDF2F8; color: #9D174D; border-color: rgba(157, 23, 77, 0.18); }
  .tool-tag.t-obs { background: #F0F9FF; color: #075985; border-color: rgba(7, 89, 133, 0.18); }
  .tool-tag.t-adobe { background: #F5F3FF; color: #5B21B6; border-color: rgba(91, 33, 182, 0.18); }
  .tool-row.mod-off { opacity: 0.56; }

  /* ── Download Progress & PowerShell Checks ───────── */
  .dl-box {
    margin: 0 0 14px;
    padding: 10px 12px;
    border-radius: var(--r-md);
    background: var(--surface-subtle);
    border: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    gap: 7px;
  }
  .dl-meta {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    font-size: 11px;
  }
  .dl-phase { font-weight: 600; color: var(--ink); }
  .dl-stats {
    font-family: var(--font-mono);
    font-size: 10.2px;
    font-weight: 600;
    color: var(--accent-deep);
    font-variant-numeric: tabular-nums;
  }
  .dl-track {
    width: 100%;
    height: 7px;
    border-radius: 999px;
    background: rgba(22, 20, 18, 0.08);
    overflow: hidden;
  }
  .dl-fill {
    height: 100%;
    width: 0%;
    border-radius: 999px;
    background: linear-gradient(90deg, var(--accent-hi) 0%, var(--accent) 100%);
    transition: width 0.2s ease;
  }
  .dl-fill.ok { background: linear-gradient(90deg, #34D399 0%, #10B981 100%); }
  .dl-fill.err { background: var(--err); }
  .dl-err {
    font-size: 10.8px;
    color: var(--err-ink);
    line-height: 1.4;
  }

  .ps-section {
    display: flex;
    flex-direction: column;
    gap: 8px;
    margin-top: 4px;
  }
  .ps-card {
    background: var(--surface-dark);
    border: 1px solid #2A2521;
    border-radius: var(--r-lg);
    overflow: hidden;
    color: #EAE3DC;
  }
  .ps-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 8px 11px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    background: rgba(255, 255, 255, 0.03);
    font-size: 11px;
    font-weight: 600;
    color: #D6CEC5;
  }
  .ps-cmd {
    margin: 0;
    padding: 9px 11px;
    font-family: var(--font-mono);
    font-size: 10px;
    line-height: 1.5;
    color: #FDBA74;
    white-space: pre-wrap;
    word-break: break-all;
    user-select: text;
  }

  /* ── Tools Tab ────────────────────────────────────── */
  .tools-head-card {
    padding: 11px 12px;
    display: flex;
    flex-direction: column;
    gap: 9px;
  }

  .search-wrap {
    position: relative;
    display: flex;
    align-items: center;
  }
  .search-wrap svg {
    position: absolute;
    left: 10px;
    color: var(--ink-3);
    pointer-events: none;
  }
  .search-input {
    width: 100%;
    height: 34px;
    padding: 0 11px 0 32px;
    border-radius: var(--r-md);
    border: 1px solid var(--border);
    background: var(--surface-subtle);
    color: var(--ink);
    font-family: var(--font-sans);
    font-size: 12px;
    outline: none;
    transition: border-color 0.16s ease, box-shadow 0.16s ease, background 0.16s ease;
  }
  .search-input:focus {
    background: #FFFFFF;
    border-color: var(--accent);
    box-shadow: 0 0 0 3px rgba(255, 92, 0, 0.12);
  }

  .filter-row {
    display: flex;
    align-items: center;
    gap: 5px;
    overflow-x: auto;
    padding-bottom: 1px;
  }
  .filter-row::-webkit-scrollbar { display: none; }

  .filter-chip {
    height: 25px;
    padding: 0 10px;
    border-radius: 999px;
    border: 1px solid var(--border);
    background: var(--surface-subtle);
    color: var(--ink-2);
    font-size: 11px;
    font-weight: 600;
    cursor: pointer;
    white-space: nowrap;
    flex-shrink: 0;
    transition: all 0.14s ease;
  }
  .filter-chip:hover {
    border-color: var(--border-strong);
    color: var(--ink);
  }
  .filter-chip.active {
    background: var(--ink);
    border-color: var(--ink);
    color: #FFFFFF;
  }

  .tools-list-card {
    overflow: hidden;
  }

  .tool-row {
    padding: 11px 13px;
    transition: background 0.13s ease;
  }
  .tool-row + .tool-row {
    border-top: 1px solid var(--border);
  }
  .tool-row:hover { background: var(--surface-subtle); }

  .tool-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .tool-left {
    display: flex;
    align-items: center;
    gap: 7px;
    min-width: 0;
  }
  .tool-name {
    font-family: var(--font-mono);
    font-size: 11.8px;
    font-weight: 650;
    color: var(--ink);
    cursor: pointer;
  }
  .tool-name:hover { color: var(--accent-deep); }

  .tool-tag {
    font-family: var(--font-mono);
    font-size: 9px;
    font-weight: 650;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    padding: 2px 6.5px;
    border-radius: 999px;
    flex-shrink: 0;
    background: var(--surface-inset);
    color: var(--ink-2);
    border: 1px solid var(--border);
  }
  .tool-tag.t-vision { background: var(--accent-soft); color: var(--accent-deep); border-color: var(--border-accent); }
  .tool-tag.t-inspect { background: #F1F5F9; color: #334155; border-color: rgba(51, 65, 85, 0.16); }
  .tool-tag.t-assets { background: var(--ok-soft); color: var(--ok-ink); border-color: var(--ok-border); }
  .tool-tag.t-core { background: var(--warn-soft); color: var(--warn-ink); border-color: var(--warn-border); }

  .tool-desc {
    margin-top: 3px;
    font-size: 11.5px;
    color: var(--ink-2);
    line-height: 1.38;
  }

  .tool-schema {
    margin-top: 6px;
    padding: 5px 8px;
    border-radius: 7px;
    background: var(--surface-inset);
    border: 1px solid var(--border);
    font-family: var(--font-mono);
    font-size: 9.8px;
    color: var(--ink-2);
    word-break: break-word;
  }

  /* ── Settings Tab ─────────────────────────────────── */
  .settings-card {
    padding: 15px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .settings-sec-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }

  .settings-title {
    font-family: var(--font-display);
    font-size: 13.5px;
    font-weight: 700;
    letter-spacing: -0.015em;
    color: var(--ink);
  }

  .settings-link {
    background: none;
    border: none;
    padding: 0;
    color: var(--accent-deep);
    font-size: 11px;
    font-weight: 600;
    cursor: pointer;
  }
  .settings-link:hover { text-decoration: underline; }

  .field {
    display: flex;
    flex-direction: column;
    gap: 5px;
  }
  .field label {
    font-size: 11px;
    font-weight: 600;
    color: var(--ink-2);
  }
  .field input {
    width: 100%;
    height: 36px;
    padding: 0 11px;
    border-radius: var(--r-md);
    border: 1px solid var(--border-strong);
    background: var(--surface-subtle);
    color: var(--ink);
    font-family: var(--font-mono);
    font-size: 11.5px;
    outline: none;
    transition: border-color 0.16s ease, box-shadow 0.16s ease, background 0.16s ease;
  }
  .field input:focus {
    background: #FFFFFF;
    border-color: var(--accent);
    box-shadow: 0 0 0 3px rgba(255, 92, 0, 0.12);
  }

  .input-group {
    position: relative;
    display: flex;
    align-items: center;
  }
  .input-group input { padding-right: 36px; }
  .input-eye {
    position: absolute;
    right: 6px;
    width: 26px;
    height: 26px;
    border: none;
    border-radius: 7px;
    background: transparent;
    color: var(--ink-3);
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .input-eye:hover { background: var(--surface-inset); color: var(--ink); }

  .grid-2 {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 9px;
  }

  .setting-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }
  .setting-row + .setting-row {
    padding-top: 11px;
    border-top: 1px solid var(--border);
  }
  .setting-row-copy {
    display: flex;
    flex-direction: column;
    gap: 1.5px;
    min-width: 0;
  }
  .setting-row-title {
    font-size: 12.5px;
    font-weight: 650;
    color: var(--ink);
  }
  .setting-row-sub {
    font-size: 11px;
    color: var(--ink-3);
  }

  /* Tactile iOS/macOS Switch */
  .switch {
    position: relative;
    width: 40px;
    height: 23px;
    border: none;
    border-radius: 999px;
    padding: 2px;
    background: #DCD6CF;
    cursor: pointer;
    flex-shrink: 0;
    transition: background 0.2s ease;
  }
  .switch::after {
    content: "";
    display: block;
    width: 19px;
    height: 19px;
    border-radius: 50%;
    background: #FFFFFF;
    box-shadow: 0 1px 3px rgba(22, 20, 18, 0.22);
    transition: transform 0.2s cubic-bezier(0.32, 0.72, 0, 1);
  }
  .switch.on { background: var(--accent); }
  .switch.on::after { transform: translateX(17px); }

  .action-row {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }

  /* ── Setup Wizard ─────────────────────────────────── */
  .wiz-card {
    padding: 18px 17px;
  }

  .wiz-hero {
    text-align: center;
    margin-bottom: 14px;
  }
  .wiz-hero h2 {
    font-family: var(--font-display);
    font-size: 18px;
    font-weight: 700;
    letter-spacing: -0.025em;
    margin: 0 0 4px;
  }
  .wiz-hero p {
    font-size: 12px;
    color: var(--ink-2);
    margin: 0;
  }

  .stepper {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 7px;
    margin-bottom: 18px;
  }
  .step-seg {
    display: flex;
    flex-direction: column;
    gap: 5px;
  }
  .step-bar {
    height: 4px;
    border-radius: 999px;
    background: rgba(22, 20, 18, 0.10);
    transition: background 0.22s ease;
  }
  .step-lbl {
    font-family: var(--font-mono);
    font-size: 9.5px;
    font-weight: 600;
    color: var(--ink-3);
    text-align: center;
  }
  .step-seg.active .step-bar { background: var(--accent); }
  .step-seg.active .step-lbl { color: var(--accent-deep); }
  .step-seg.done .step-bar { background: var(--ok); }
  .step-seg.done .step-lbl { color: var(--ok-ink); }

  .wiz-title {
    font-family: var(--font-display);
    font-size: 15px;
    font-weight: 700;
    letter-spacing: -0.02em;
    margin: 0 0 5px;
    color: var(--ink);
  }
  .wiz-sub {
    font-size: 12px;
    line-height: 1.48;
    color: var(--ink-2);
    margin: 0 0 14px;
  }

  /* ── Floating Bottom Dock with Soft Fade Mask ─────── */
  .dock-scrim {
    position: fixed;
    left: 0;
    right: 0;
    bottom: 0;
    height: 86px;
    z-index: 28;
    pointer-events: none;
    background: linear-gradient(180deg, rgba(244, 240, 234, 0) 0%, rgba(244, 240, 234, 0.86) 58%, rgba(244, 240, 234, 0.98) 100%);
  }

  .dock-wrap {
    position: fixed;
    left: 0;
    right: 0;
    bottom: 13px;
    z-index: 30;
    display: flex;
    justify-content: center;
    padding: 0 16px;
    pointer-events: none;
  }

  .dock {
    pointer-events: auto;
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 3px;
    width: 100%;
    max-width: 388px;
    padding: 5px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.90);
    backdrop-filter: blur(22px) saturate(180%);
    -webkit-backdrop-filter: blur(22px) saturate(180%);
    border: 1px solid rgba(22, 20, 18, 0.10);
    box-shadow: var(--shadow-elevated);
  }

  .dock-btn {
    height: 40px;
    border: none;
    border-radius: 999px;
    background: transparent;
    color: var(--ink-3);
    font-family: var(--font-sans);
    font-size: 10.8px;
    font-weight: 600;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 5px;
    transition: background 0.18s ease, color 0.18s ease, transform 0.12s ease;
  }
  .dock-btn:hover { color: var(--ink); }
  .dock-btn:active { transform: scale(0.95); }
  .dock-btn.active {
    background: var(--ink);
    color: #FFFFFF;
    box-shadow: 0 4px 12px rgba(22, 20, 18, 0.22);
  }
  .dock-btn svg { flex-shrink: 0; }

  /* ── Issue Report Modal ──────────────────────────── */
  .issue-textarea {
    width: 100%;
    min-height: 92px;
    max-height: 160px;
    resize: vertical;
    padding: 9px 11px;
    border-radius: var(--r-md);
    border: 1px solid var(--border-strong);
    background: var(--surface-subtle);
    color: var(--ink);
    font-family: var(--font-sans);
    font-size: 12px;
    line-height: 1.45;
    outline: none;
    user-select: text;
    transition: border-color 0.16s ease, box-shadow 0.16s ease, background 0.16s ease;
  }
  .issue-textarea:focus {
    background: #FFFFFF;
    border-color: var(--accent);
    box-shadow: 0 0 0 3px rgba(255, 92, 0, 0.12);
  }
  .issue-thumbs {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 7px;
  }
  .issue-thumb {
    position: relative;
    height: 62px;
    border-radius: 10px;
    overflow: hidden;
    border: 1px solid var(--border);
    background: var(--surface-inset);
  }
  .issue-thumb img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }
  .issue-thumb button {
    position: absolute;
    top: 3px;
    right: 3px;
    width: 18px;
    height: 18px;
    border: none;
    border-radius: 999px;
    background: rgba(22, 20, 18, 0.78);
    color: #FFFFFF;
    font-size: 12px;
    line-height: 1;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .issue-note {
    font-size: 10.6px;
    color: var(--ink-3);
    line-height: 1.4;
  }
  .issue-err {
    font-size: 11px;
    font-weight: 600;
    color: var(--err-ink);
    background: var(--err-soft);
    border: 1px solid var(--err-border);
    border-radius: 9px;
    padding: 6px 9px;
  }

  /* ── About Modal ──────────────────────────────────── */
  .modal-backdrop {
    position: fixed;
    inset: 0;
    z-index: 60;
    background: rgba(22, 20, 18, 0.34);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
    animation: fadeIn 0.16s ease-out;
  }
  @keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }

  .modal-card {
    width: 100%;
    max-width: 332px;
    border-radius: 24px;
    padding: 22px 20px 20px;
    background: var(--surface);
    border: 1px solid var(--border-strong);
    box-shadow: 0 28px 64px rgba(22, 20, 18, 0.26);
    text-align: center;
    position: relative;
  }

  .modal-close {
    position: absolute;
    top: 13px;
    right: 13px;
    width: 28px;
    height: 28px;
    border-radius: 999px;
    border: 1px solid var(--border);
    background: var(--surface-subtle);
    color: var(--ink-2);
    font-size: 16px;
    line-height: 1;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.14s ease;
  }
  .modal-close:hover { background: var(--surface-inset); color: var(--ink); }

  .mascot-stage {
    width: 108px;
    height: 108px;
    margin: 0 auto 12px;
    border-radius: 26px;
    background:
      radial-gradient(circle at 50% 42%, rgba(255, 92, 0, 0.14) 0%, transparent 72%),
      linear-gradient(180deg, #FFFBF7 0%, #FFF1E7 100%);
    border: 1px solid var(--border-accent);
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .modal-title {
    font-family: var(--font-display);
    font-size: 19px;
    font-weight: 700;
    letter-spacing: -0.03em;
    margin: 0;
  }
  .modal-sub {
    font-size: 11.5px;
    color: var(--ink-2);
    margin: 4px 0 10px;
  }

  .modal-links {
    margin-top: 14px;
    display: flex;
    flex-direction: column;
    gap: 7px;
  }
  .modal-link-btn {
    width: 100%;
    height: 40px;
    border-radius: 12px;
    border: 1px solid var(--border);
    background: var(--surface-subtle);
    color: var(--ink);
    font-size: 12.5px;
    font-weight: 600;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 13px;
    transition: all 0.15s ease;
  }
  .modal-link-btn:hover {
    background: var(--accent-soft);
    border-color: var(--border-accent);
  }
  .modal-link-sub {
    font-family: var(--font-mono);
    font-size: 10.5px;
    font-weight: 600;
    color: var(--accent-deep);
  }

  /* ── Toast ────────────────────────────────────────── */
  .toast {
    position: fixed;
    left: 50%;
    bottom: 66px;
    transform: translateX(-50%) translateY(8px);
    z-index: 70;
    padding: 8px 14px;
    border-radius: 999px;
    background: var(--surface-dark);
    color: #FFFFFF;
    font-size: 11.5px;
    font-weight: 600;
    box-shadow: 0 10px 26px rgba(22, 20, 18, 0.28);
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.18s ease, transform 0.18s ease;
    max-width: calc(100% - 32px);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .toast.show { opacity: 1; transform: translateX(-50%) translateY(0); }
  .toast.err { background: var(--err-ink); }

  /* Reduced Motion */
  @media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
      animation-duration: 0.01ms !important;
      animation-iteration-count: 1 !important;
      transition-duration: 0.01ms !important;
    }
  }
</style>
</head>
<body>
<div class="backdrop"></div>

<div class="app-shell">
  <!-- Header -->
  <header class="header">
    <div class="brand">
      <div class="logo-mark" aria-hidden="true">
        <svg width="24" height="24" viewBox="0 0 64 64" fill="none">
          <!-- Left & Right Ears -->
          <ellipse cx="22.5" cy="18.5" rx="6.2" ry="13.5" transform="rotate(-10 22.5 18.5)" fill="#FFFFFF"/>
          <ellipse cx="22.8" cy="19.5" rx="2.9" ry="7.8" transform="rotate(-10 22.8 19.5)" fill="#FFBD91"/>
          <ellipse cx="41.5" cy="18.5" rx="6.2" ry="13.5" transform="rotate(10 41.5 18.5)" fill="#FFFFFF"/>
          <ellipse cx="41.2" cy="19.5" rx="2.9" ry="7.8" transform="rotate(10 41.2 19.5)" fill="#FFBD91"/>
          <!-- Head -->
          <ellipse cx="32" cy="39.5" rx="18" ry="15" fill="#FFFFFF"/>
          <!-- Rosy Cheeks -->
          <ellipse cx="20.5" cy="43.5" rx="3.4" ry="2.1" fill="#FFC9A3" opacity="0.78"/>
          <ellipse cx="43.5" cy="43.5" rx="3.4" ry="2.1" fill="#FFC9A3" opacity="0.78"/>
          <!-- Eyes -->
          <circle cx="25.5" cy="38.2" r="2.7" fill="#161412"/>
          <circle cx="24.6" cy="37.2" r="0.9" fill="#FFFFFF"/>
          <circle cx="38.5" cy="38.2" r="2.7" fill="#161412"/>
          <circle cx="37.6" cy="37.2" r="0.9" fill="#FFFFFF"/>
          <!-- Nose & Smile -->
          <ellipse cx="32" cy="42.4" rx="2.3" ry="1.7" fill="#FF5C00"/>
          <path d="M29 45.6Q32 48.2 35 45.6" stroke="#161412" stroke-width="1.9" stroke-linecap="round"/>
          <!-- Signature Orange Scarf Accent -->
          <rect x="20" y="51" width="24" height="5.5" rx="2.75" fill="#DC4C00"/>
          <rect x="22" y="52" width="20" height="2.2" rx="1.1" fill="#FF8C42" opacity="0.65"/>
        </svg>
      </div>
      <div class="brand-stack">
        <span class="brand-title">Articulous</span>
        <span class="brand-ver" id="hdrVer">v2.0</span>
      </div>
    </div>

    <div class="header-right">
      <div class="blend-chip" id="hdrChip" title="Active Blender file">
        <span class="status-dot" id="hdrDot"></span>
        <span class="blend-name" id="hdrBlend"><span class="blend-stem">Offline</span></span>
      </div>
      <button class="icon-btn" onclick="openIssueModal()" title="Report an issue" aria-label="Report an issue">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
        </svg>
      </button>
      <button class="icon-btn" onclick="openAbout()" title="About Articulous" aria-label="About Articulous">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <circle cx="12" cy="12" r="9.2"/>
          <path d="M12 11.2v5"/>
          <circle cx="12" cy="7.6" r="0.9" fill="currentColor" stroke="none"/>
        </svg>
      </button>
    </div>
  </header>

  <main class="main">
    <!-- FIRST-RUN SETUP WIZARD -->
    <section id="viewSetup" class="hidden view-stack">
      <div class="card wiz-card">
        <div class="wiz-hero">
          <h2>Set up Articulous</h2>
          <p>Connect local Blender to any MCP AI client in under a minute.</p>
        </div>

        <div class="stepper">
          <div class="step-seg active" id="pill1"><div class="step-bar"></div><div class="step-lbl">Add-on</div></div>
          <div class="step-seg" id="pill2"><div class="step-bar"></div><div class="step-lbl">Tunnel</div></div>
          <div class="step-seg" id="pill3"><div class="step-bar"></div><div class="step-lbl">Keys</div></div>
          <div class="step-seg" id="pill4"><div class="step-bar"></div><div class="step-lbl">Ready</div></div>
        </div>

        <!-- Step 1 -->
        <div id="wizardStep1">
          <h3 class="wiz-title">1. Install Blender Add-on</h3>
          <p class="wiz-sub" id="wizBlenderSummary">Scanning Blender installations...</p>
          <div class="action-row" style="margin-bottom:14px;">
            <button class="btn accent" id="wizInstallAddonBtn" onclick="doInstallAddon(true)">Install Add-on</button>
            <button class="btn" onclick="refreshBlenderInstalls()">Rescan</button>
          </div>
          <div class="action-row" style="justify-content:flex-end; padding-top:10px; border-top:1px solid var(--border);">
            <button class="btn primary" onclick="goWizardStep(2)">Continue &rarr;</button>
          </div>
        </div>

        <!-- Step 2 -->
        <div id="wizardStep2" class="hidden">
          <h3 class="wiz-title">2. HTTPS Tunnel Agent</h3>
          <p class="wiz-sub">ngrok status: <strong id="setupNgrokState">Checking...</strong></p>
          <div class="action-row" style="margin-bottom:12px;">
            <button class="btn accent hidden" id="installNgrokBtn" onclick="doInstallNgrok()">Install ngrok</button>
            <button class="btn" onclick="refreshNgrok()">Recheck</button>
          </div>
          <div class="dl-box hidden" id="ngrokDlBox">
            <div class="dl-meta">
              <span class="dl-phase" id="ngrokDlPhase">Downloading ngrok...</span>
              <span class="dl-stats" id="ngrokDlStats">0%</span>
            </div>
            <div class="dl-track"><div class="dl-fill" id="ngrokDlFill"></div></div>
            <div class="dl-err hidden" id="ngrokDlErr"></div>
          </div>
          <div class="action-row" style="justify-content:space-between; padding-top:10px; border-top:1px solid var(--border);">
            <button class="btn" onclick="goWizardStep(1)">&larr; Back</button>
            <button class="btn primary" onclick="goWizardStep(3)">Continue &rarr;</button>
          </div>
        </div>

        <!-- Step 3 -->
        <div id="wizardStep3" class="hidden">
          <h3 class="wiz-title">3. ngrok Credentials</h3>
          <div class="field" style="margin-bottom:10px;">
            <label for="setupDomain">Static Domain</label>
            <input id="setupDomain" type="text" placeholder="your-name.ngrok-free.dev">
          </div>
          <div class="field" style="margin-bottom:12px;">
            <label for="setupToken">Authtoken</label>
            <div class="input-group">
              <input id="setupToken" type="password" placeholder="Paste ngrok authtoken">
              <button class="input-eye" type="button" onclick="togglePw('setupToken')" aria-label="Show token">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7Z"/><circle cx="12" cy="12" r="3"/></svg>
              </button>
            </div>
          </div>
          <div class="action-row" style="margin-bottom:14px;">
            <button class="btn sm" type="button" onclick="openNgrokDomains()">Get static domain &nearr;</button>
            <button class="btn sm" type="button" onclick="openNgrokDashboard()">Get authtoken &nearr;</button>
          </div>
          <div class="action-row" style="justify-content:space-between; padding-top:10px; border-top:1px solid var(--border);">
            <button class="btn" onclick="goWizardStep(2)">&larr; Back</button>
            <button class="btn accent" id="saveSetupBtn" onclick="saveSetup()">Save &amp; Continue</button>
          </div>
        </div>

        <!-- Step 4 -->
        <div id="wizardStep4" class="hidden">
          <h3 class="wiz-title">4. You're ready</h3>
          <p class="wiz-sub">Paste your permanent MCP URL into Claude, Gemini, ChatGPT, or Cursor.</p>
          <div class="url-box" style="margin-bottom:14px;" onclick="copyWizUrl()">
            <div class="url-display selectable" id="wizMcpUrl">https://.../mcp</div>
            <button class="btn sm primary" id="wizCopyBtn" type="button">Copy</button>
          </div>
          <div class="action-row" style="justify-content:flex-end; padding-top:10px; border-top:1px solid var(--border);">
            <button class="btn accent" onclick="finishWizard()">Open Deck</button>
          </div>
        </div>
      </div>
    </section>

    <!-- TAB 1: DECK -->
    <section id="tabDeck" class="hidden view-stack">
      <!-- Unified Hero Status + Signal Flow -->
      <div class="card hero-card" id="heroCard">
        <div class="hero-top">
          <div class="hero-meta">
            <div class="hero-eyebrow">
              <span class="status-dot" id="heroDot"></span>
              <span id="heroEyebrow">STANDBY · LOCAL</span>
            </div>
            <div class="hero-headline" id="heroHeadline">Bridge Offline</div>
            <div class="hero-sub" id="heroSub">Ready to expose Blender over HTTPS</div>
          </div>

          <button class="power-btn" id="toggleBtn" onclick="toggleConnection()">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round">
              <path d="M12 3v9"/>
              <path d="M6.4 6.6a8 8 0 1 0 11.2 0"/>
            </svg>
            <span id="toggleLabel">Connect</span>
          </button>
        </div>

        <div class="pipe-divider"></div>

        <!-- Seamless 3-Node Signal Pipeline -->
        <div class="pipeline" aria-label="Connection Pipeline">
          <div class="pipe-station" id="nodeBlender">
            <div class="pipe-icon" aria-hidden="true">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M12 3l8 4.5v9L12 21l-8-4.5v-9L12 3Z"/>
                <path d="M12 12l8-4.5M12 12v9M12 12L4 7.5"/>
              </svg>
            </div>
            <div class="pipe-info">
              <span class="pipe-name">Blender</span>
              <span class="pipe-state" id="stateBlender">Offline</span>
            </div>
          </div>

          <div class="pipe-rail" id="rail1"></div>

          <div class="pipe-station" id="nodeCore">
            <div class="pipe-icon" aria-hidden="true">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <rect x="7" y="7" width="10" height="10" rx="2"/>
                <path d="M12 2v3M12 19v3M2 12h3M19 12h3"/>
              </svg>
            </div>
            <div class="pipe-info">
              <span class="pipe-name">MCP Core</span>
              <span class="pipe-state" id="stateCore">Standby</span>
            </div>
          </div>

          <div class="pipe-rail" id="rail2"></div>

          <div class="pipe-station" id="nodeHttps">
            <div class="pipe-icon" aria-hidden="true">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <circle cx="12" cy="12" r="9"/>
                <path d="M3 12h18M12 3a13.5 13.5 0 0 1 0 18M12 3a13.5 13.5 0 0 0 0 18"/>
              </svg>
            </div>
            <div class="pipe-info">
              <span class="pipe-name">HTTPS</span>
              <span class="pipe-state" id="stateHttps">Offline</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Compact Telemetry Strip -->
      <div class="card metrics-card">
        <div class="metric-cell">
          <div class="metric-lbl">Active Scene</div>
          <div class="metric-val" id="metricScene">&mdash;</div>
        </div>
        <div class="metric-cell">
          <div class="metric-lbl">MCP Suite</div>
          <div class="metric-val accent" id="metricTools">13 Tools</div>
        </div>
        <div class="metric-cell">
          <div class="metric-lbl">API Calls</div>
          <div class="metric-val" id="metricCalls">0</div>
        </div>
      </div>

      <!-- Full Endpoint Card (never hides /mcp) -->
      <div class="card endpoint-card">
        <div class="card-eyebrow-row">
          <span class="eyebrow">MCP Endpoint</span>
          <span class="pill-badge" id="endpointBadge">HTTPS · Streamable</span>
        </div>

        <div class="url-box" onclick="copyMcpUrl()" title="Click to copy endpoint URL">
          <div class="url-display selectable" id="mcpUrlDisplay">
            <span class="url-scheme">https://</span><span class="url-host" id="mcpUrlHost">your-domain.ngrok-free.dev</span><span class="url-path">/mcp</span>
          </div>
        </div>

        <div class="url-actions">
          <button class="btn primary" id="copyBtn" onclick="copyMcpUrl()">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
            <span id="copyBtnLbl">Copy Endpoint</span>
          </button>
          <button class="btn" id="testBtn" onclick="testMcpUrl()">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg>
            <span id="testBtnLbl">Test</span>
          </button>
        </div>
      </div>

      <!-- Quick Connect Clients -->
      <div class="card connect-card">
        <div class="card-eyebrow-row">
          <span class="eyebrow">Quick Connect</span>
          <span class="pill-badge" style="font-family:var(--font-sans); font-weight:500;">Paste into Connectors</span>
        </div>
        <div class="client-grid">
          <button class="client-tile" id="cliClaude" onclick="copyClientConfig('claude')">
            <div class="client-glyph">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M12 3v18M4.2 7.5l15.6 9M19.8 7.5l-15.6 9"/></svg>
            </div>
            <span>Claude</span>
          </button>
          <button class="client-tile" id="cliGemini" onclick="copyClientConfig('gemini')">
            <div class="client-glyph">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round"><path d="M12 2c1 5.5 4.5 9 10 10-5.5 1-9 4.5-10 10-1-5.5-4.5-9-10-10 5.5-1 9-4.5 10-10Z"/></svg>
            </div>
            <span>Gemini</span>
          </button>
          <button class="client-tile" id="cliChatgpt" onclick="copyClientConfig('chatgpt')">
            <div class="client-glyph">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round"><circle cx="12" cy="12" r="8"/><path d="M8.5 12h7M12 8.5v7"/></svg>
            </div>
            <span>ChatGPT</span>
          </button>
          <button class="client-tile" id="cliCursor" onclick="copyClientConfig('cursor')">
            <div class="client-glyph">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round"><path d="M5 4l14 7-6 2-2 6-6-15Z"/></svg>
            </div>
            <span>Cursor</span>
          </button>
        </div>
      </div>

      <!-- Dev Mode Live Telemetry & Logs (hidden unless Dev Mode enabled) -->
      <div class="card dev-console dev-only hidden" id="devDeckPanel">
        <div class="console-head">
          <div class="console-title">
            <span class="win-dots" aria-hidden="true"><span></span><span></span><span></span></span>
            <span id="devPortsLabel">Blender :9876 · Core :8000</span>
          </div>
          <button class="console-copy" onclick="copyLogs()">Copy Logs</button>
        </div>
        <pre class="log-box" id="logBox"></pre>
      </div>
    </section>

    <!-- TAB 2: DOCTOR -->
    <section id="tabDoctor" class="hidden view-stack">
      <div class="card doc-hero">
        <div class="health-ring" aria-hidden="true">
          <svg viewBox="0 0 48 48">
            <circle cx="24" cy="24" r="19" fill="none" stroke="#ECE6DF" stroke-width="4.5"/>
            <circle cx="24" cy="24" r="19" fill="none" stroke="#10B981" stroke-width="4.5" stroke-linecap="round"
                    id="healthRingArc" stroke-dasharray="119.38" stroke-dashoffset="119.38"/>
          </svg>
          <div class="health-ring-num" id="healthRingNum">—</div>
        </div>
        <div class="doc-hero-body">
          <div class="doc-verdict" id="docVerdict">Smart Doctor</div>
          <div class="doc-badges" id="docBadges">
            <span class="pill-badge">Ready to scan</span>
          </div>
        </div>
        <button class="btn primary sm" id="rerunDocBtn" onclick="refreshDoctor()">Run Checks</button>
      </div>

      <div class="doc-stack" id="docList"></div>

      <div class="ps-section">
        <div class="hub-sec-head">
          <span class="eyebrow">PowerShell Checks</span>
          <span class="pill-badge">Includes cd</span>
        </div>
        <div id="psChecksList" style="display:flex; flex-direction:column; gap:8px;"></div>
      </div>
    </section>

    <!-- TAB 3: HUB (Connectors + Tools) -->
    <section id="tabHub" class="hidden view-stack">
      <div class="seg-control" role="tablist" aria-label="Hub View">
        <button class="seg-btn active" id="hubSegConnectors" onclick="setHubView('connectors')">Connectors</button>
        <button class="seg-btn" id="hubSegTools" onclick="setHubView('tools')">Tools (47)</button>
      </div>

      <!-- Connectors Sub-view -->
      <div id="hubConnectorsView" style="display:flex; flex-direction:column; gap:10px;">
        <div class="hub-sec-head">
          <span class="eyebrow">Active Modules</span>
          <span class="pill-badge accent" id="hubEnabledBadge">24 tools live</span>
        </div>
        <div class="card mod-card" id="hubModulesList"></div>

        <div class="hub-sec-head" style="margin-top:2px;">
          <span class="eyebrow">Connected Folders</span>
          <button class="btn sm accent" id="addFolderBtn" onclick="addFolderViaPicker()">+ Add Folder</button>
        </div>
        <div class="folder-list" id="hubFoldersList"></div>

        <div class="hub-sec-head hidden" id="hubPlannedHead" style="margin-top:2px;">
          <span class="eyebrow">Planned App Connectors</span>
          <span class="pill-badge">Roadmap</span>
        </div>
        <div class="card mod-card hidden" id="hubPlannedList"></div>
      </div>

      <!-- Tools Sub-view -->
      <div id="hubToolsView" class="hidden" style="display:flex; flex-direction:column; gap:10px;">
        <div class="card tools-head-card">
          <div class="search-wrap">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
            <input class="search-input" id="toolSearch" type="text" placeholder="Search 47 MCP tools..." oninput="renderTools()">
          </div>
          <div class="filter-row" role="tablist" aria-label="Filter tools">
            <button class="filter-chip active" data-cat="all" onclick="setToolFilter('all')">All (47)</button>
            <button class="filter-chip" data-cat="blender" onclick="setToolFilter('blender')">Blender</button>
            <button class="filter-chip" data-cat="folders" onclick="setToolFilter('folders')">Folders</button>
            <button class="filter-chip" data-cat="davinci" onclick="setToolFilter('davinci')">DaVinci</button>
            <button class="filter-chip" data-cat="obs" onclick="setToolFilter('obs')">OBS</button>
            <button class="filter-chip" data-cat="adobe" onclick="setToolFilter('adobe')">Adobe</button>
          </div>
        </div>

        <div class="card tools-list-card" id="toolsList"></div>
      </div>
    </section>

    <!-- TAB 4: SETTINGS -->
    <section id="tabSettings" class="hidden view-stack">
      <div class="card settings-card">
        <div class="settings-sec-head">
          <span class="settings-title">Tunnel Credentials</span>
          <button class="settings-link" type="button" onclick="openNgrokDashboard()">ngrok Dashboard &nearr;</button>
        </div>

        <div class="field">
          <div class="card-eyebrow-row">
            <label for="setDomain">Static Domain</label>
            <button class="settings-link" type="button" onclick="openNgrokDomains()">Get domain &nearr;</button>
          </div>
          <input id="setDomain" type="text" placeholder="your-name.ngrok-free.dev">
        </div>

        <div class="field">
          <div class="card-eyebrow-row">
            <label for="setToken">Authtoken</label>
            <button class="settings-link" type="button" onclick="openNgrokDashboard()">Get token &nearr;</button>
          </div>
          <div class="input-group">
            <input id="setToken" type="password" placeholder="Paste ngrok authtoken">
            <button class="input-eye" type="button" onclick="togglePw('setToken')" aria-label="Show token">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7Z"/><circle cx="12" cy="12" r="3"/></svg>
            </button>
          </div>
        </div>

        <div class="action-row" style="justify-content:space-between; padding-top:4px;">
          <button class="btn" type="button" onclick="doInstallAddon(false)">Install Add-on</button>
          <button class="btn accent" type="button" onclick="saveSettingsForm()">Save Changes</button>
        </div>
      </div>

      <div class="card settings-card" style="gap:11px;">
        <div class="setting-row">
          <div class="setting-row-copy">
            <span class="setting-row-title">Developer Mode</span>
            <span class="setting-row-sub">Show live logs, port overrides &amp; tool schemas</span>
          </div>
          <button class="switch" id="devModeSwitch" role="switch" aria-checked="false" onclick="toggleDevMode()" aria-label="Toggle Developer Mode"></button>
        </div>

        <div class="setting-row">
          <div class="setting-row-copy">
            <span class="setting-row-title">Setup Guide</span>
            <span class="setting-row-sub">Re-run the 4-step add-on &amp; tunnel wizard</span>
          </div>
          <button class="btn sm" type="button" onclick="openWizardFromSettings()">Open</button>
        </div>
      </div>

      <div class="card settings-card dev-only hidden" id="devSettingsFields">
        <div class="settings-sec-head">
          <span class="settings-title">Advanced Runtime</span>
          <span class="pill-badge accent">DEV</span>
        </div>
        <div class="grid-2">
          <div class="field">
            <label for="setBlenderPort">Blender Port</label>
            <input id="setBlenderPort" type="number" value="9876">
          </div>
          <div class="field">
            <label for="setBridgePort">Bridge Port</label>
            <input id="setBridgePort" type="number" value="8000">
          </div>
        </div>
        <div class="grid-2">
          <div class="field">
            <label for="setObsPort">OBS WS Port</label>
            <input id="setObsPort" type="number" value="4455">
          </div>
          <div class="field">
            <label for="setObsPassword">OBS WS Password</label>
            <input id="setObsPassword" type="password" placeholder="Optional">
          </div>
        </div>
        <div class="field">
          <label for="setNgrokPath">ngrok Binary Path</label>
          <input id="setNgrokPath" type="text" placeholder="Auto-detected">
        </div>
        <div class="field">
          <label for="setBlenderExe">Blender Executable</label>
          <input id="setBlenderExe" type="text" placeholder="Auto-detected">
        </div>
        <div class="action-row" style="justify-content:space-between; padding-top:4px;">
          <button class="btn" type="button" onclick="doUpdateNgrok()">Update ngrok</button>
          <button class="btn danger" type="button" onclick="doResetSetup()">Reset Config</button>
        </div>
      </div>
    </section>
  </main>

  <div class="dock-scrim hidden" id="dockScrim"></div>
  <!-- Floating 4-Tab Bottom Dock -->
  <div class="dock-wrap hidden" id="bottomDock">
    <nav class="dock" aria-label="Primary Navigation">
      <button class="dock-btn active" id="dockDeck" onclick="switchTab('Deck')">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1.8"/><rect x="14" y="3" width="7" height="7" rx="1.8"/><rect x="3" y="14" width="7" height="7" rx="1.8"/><rect x="14" y="14" width="7" height="7" rx="1.8"/></svg>
        <span>Deck</span>
      </button>
      <button class="dock-btn" id="dockDoctor" onclick="switchTab('Doctor')">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg>
        <span>Doctor</span>
      </button>
      <button class="dock-btn" id="dockHub" onclick="switchTab('Hub')">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2l3 6 6 .9-4.5 4.4 1 6.2L12 16.5 6.5 19.5l1-6.2L3 8.9 9 8l3-6Z"/></svg>
        <span>Hub</span>
      </button>
      <button class="dock-btn" id="dockSettings" onclick="switchTab('Settings')">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>
        <span>Settings</span>
      </button>
    </nav>
  </div>
</div>

<!-- Report Issue Modal -->
<div class="modal-backdrop hidden" id="issueModal" onclick="if(event.target===this) closeIssueModal()">
  <div class="modal-card" style="text-align:left; max-width:360px;">
    <button class="modal-close" onclick="closeIssueModal()" aria-label="Close">&times;</button>
    <h3 class="modal-title" style="font-size:16.5px; margin-bottom:2px;">Report an Issue</h3>
    <div class="modal-sub" style="margin:0 0 12px;">Sends to <strong style="color:var(--accent-deep);">vickyasadharan@gmail.com</strong> · Text &amp; up to 3 images · No links</div>

    <div class="field" style="margin-bottom:10px;">
      <label for="issueText">What went wrong?</label>
      <textarea class="issue-textarea" id="issueText" placeholder="Describe the issue (no links or URLs)..." oninput="clearIssueError()"></textarea>
    </div>

    <div class="action-row" style="justify-content:space-between; margin-bottom:9px;">
      <button class="btn sm" type="button" id="issueAddImgBtn" onclick="document.getElementById('issueFileInput').click()">+ Add Image (0/3)</button>
      <input type="file" id="issueFileInput" accept="image/png,image/jpeg,image/webp" multiple class="hidden" onchange="handleIssueFiles(event)">
      <span class="issue-note">Max 3 images</span>
    </div>

    <div class="issue-thumbs hidden" id="issueThumbs" style="margin-bottom:10px;"></div>
    <div class="issue-err hidden" id="issueErr" style="margin-bottom:10px;"></div>

    <div class="issue-note" style="margin-bottom:12px;">
      Clicking Send opens your email app with safe diagnostics attached. If you added images, the folder opens so you can drag them right in.
    </div>

    <div class="action-row" style="justify-content:flex-end;">
      <button class="btn sm" type="button" onclick="closeIssueModal()">Cancel</button>
      <button class="btn accent" type="button" id="issueSendBtn" onclick="submitIssue()">Send Issue</button>
    </div>
  </div>
</div>

<!-- About Us Modal -->
<div class="modal-backdrop hidden" id="aboutModal" onclick="if(event.target===this) closeAbout()">
  <div class="modal-card">
    <button class="modal-close" onclick="closeAbout()" aria-label="Close">&times;</button>
    <div class="mascot-stage" aria-hidden="true">
      <svg width="92" height="92" viewBox="0 0 120 120" fill="none">
        <defs>
          <radialGradient id="cubeGlow" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stop-color="#FF5C00" stop-opacity="0.48"/>
            <stop offset="100%" stop-color="#FF5C00" stop-opacity="0"/>
          </radialGradient>
        </defs>
        <ellipse cx="45" cy="28" rx="8.2" ry="19.5" transform="rotate(-10 45 28)" fill="#FFFFFF" stroke="#FF5C00" stroke-width="2.4"/>
        <ellipse cx="45" cy="29" rx="4" ry="11.5" transform="rotate(-10 45 29)" fill="#FFD6BA"/>
        <ellipse cx="71" cy="28" rx="8.2" ry="19.5" transform="rotate(10 71 28)" fill="#FFFFFF" stroke="#FF5C00" stroke-width="2.4"/>
        <ellipse cx="71" cy="29" rx="4" ry="11.5" transform="rotate(10 71 29)" fill="#FFD6BA"/>
        <ellipse cx="58" cy="88" rx="22" ry="17.5" fill="#FFFFFF" stroke="#FF5C00" stroke-width="2.4"/>
        <circle cx="58" cy="56" r="22" fill="#FFFFFF" stroke="#FF5C00" stroke-width="2.4"/>
        <ellipse cx="44" cy="60" rx="4" ry="2.4" fill="#FFB37B" opacity="0.65"/>
        <ellipse cx="72" cy="60" rx="4" ry="2.4" fill="#FFB37B" opacity="0.65"/>
        <circle cx="50" cy="54" r="2.7" fill="#161412"/>
        <circle cx="49" cy="53" r="0.9" fill="#FFFFFF"/>
        <circle cx="66" cy="54" r="2.7" fill="#161412"/>
        <circle cx="65" cy="53" r="0.9" fill="#FFFFFF"/>
        <ellipse cx="58" cy="59" rx="2.5" ry="1.8" fill="#FF5C00"/>
        <path d="M54.5 62.5Q58 65.5 61.5 62.5" stroke="#161412" stroke-width="1.8" stroke-linecap="round"/>
        <rect x="40" y="72" width="36" height="9.2" rx="4.6" fill="#FF5C00"/>
        <path d="M64 78L73 94L65 96L58 80Z" fill="#DC4C00"/>
        <circle cx="94" cy="76" r="19" fill="url(#cubeGlow)"/>
        <polygon points="94,63 105,69.5 94,76 83,69.5" fill="#FF9E54" stroke="#FFFFFF" stroke-width="1.1"/>
        <polygon points="83,69.5 94,76 94,89 83,82.5" fill="#FF5C00" stroke="#FFFFFF" stroke-width="1.1"/>
        <polygon points="105,69.5 94,76 94,89 105,82.5" fill="#DC4C00" stroke="#FFFFFF" stroke-width="1.1"/>
      </svg>
    </div>
    <h3 class="modal-title">Articulous</h3>
    <div class="modal-sub">Universal Blender MCP Bridge</div>
    <span class="pill-badge accent" id="aboutVersion">v2.0.0</span>
    <div class="modal-links">
      <button class="modal-link-btn" onclick="openMaithil()">
        <span>Maithil Studios</span>
        <span class="modal-link-sub">maithil.studio &nearr;</span>
      </button>
      <button class="modal-link-btn" onclick="openGithub()">
        <span>GitHub</span>
        <span class="modal-link-sub">@vickysahuhere &nearr;</span>
      </button>
    </div>
  </div>
</div>

<div class="toast" id="toast"></div>

<script>
  const MCP_TOOLS = [
    // Blender module (13)
    { name: 'look', mod: 'blender', tag: 'MCP App', cat: 'vision', desc: 'Interactive viewport capture with Refresh & raycast picking.', schema: 'mode, shading, target, resolution, frame, frames, return_base64' },
    { name: 'pick_object_at', mod: 'blender', tag: 'App Only', cat: 'vision', desc: 'Raycast click-to-mention object picker inside the look widget.', schema: 'x: float, y: float (visibility=["app"])' },
    { name: 'get_render_base64', mod: 'blender', tag: 'Vision', cat: 'vision', desc: 'Compact JPEG base64 fallback for cloud-only MCP clients.', schema: 'max_dim=768, quality=80' },
    { name: 'get_scene_info', mod: 'blender', tag: 'Inspect', cat: 'inspect', desc: 'Scene hierarchy, render settings, bounds, and mesh/rig health.', schema: 'query, root, include_health, limit' },
    { name: 'get_object_info', mod: 'blender', tag: 'Inspect', cat: 'inspect', desc: 'Detailed object transforms, modifiers, materials, and bones.', schema: 'object_name: str' },
    { name: 'get_node_tree', mod: 'blender', tag: 'Shaders', cat: 'inspect', desc: 'Read material, world, or geometry node graphs and links.', schema: 'name: str, context="material"' },
    { name: 'list_datablocks', mod: 'blender', tag: 'Data', cat: 'inspect', desc: 'Browse meshes, materials, actions, armatures, and collections.', schema: 'kind="all", query="", limit=60' },
    { name: 'inspect_blender_api', mod: 'blender', tag: 'API', cat: 'core', desc: 'Query live Blender 4.x/5.x Python/RNA documentation.', schema: 'symbol="", query=""' },
    { name: 'list_skills', mod: 'blender', tag: 'Skills', cat: 'core', desc: 'List local 3D and pipeline skills in the skills hub.', schema: 'query=""' },
    { name: 'read_skill', mod: 'blender', tag: 'Skills', cat: 'core', desc: 'Read full instructions for a local Blender skill.', schema: 'name: str, max_chars=24000' },
    { name: 'search_polyhaven_assets', mod: 'blender', tag: 'Assets', cat: 'assets', desc: 'Search free CC0 Poly Haven HDRIs, textures, and models.', schema: 'asset_type, categories, query, limit' },
    { name: 'import_polyhaven_asset', mod: 'blender', tag: 'Assets', cat: 'assets', desc: 'Download and import a Poly Haven asset into Blender.', schema: 'asset_id, asset_type, resolution, target_object' },
    { name: 'execute_code', mod: 'blender', tag: 'Python', cat: 'core', desc: 'Run Python (bpy) scripts directly inside Blender.', schema: 'code: str' },
    // Local Folders module (11)
    { name: 'fs_list_roots', mod: 'folders', tag: 'Folder', cat: 'folders', desc: 'List enabled connected folders and their permissions.', schema: '(no args)' },
    { name: 'fs_list_dir', mod: 'folders', tag: 'Folder', cat: 'folders', desc: 'Browse files and subdirectories inside a connected folder.', schema: 'root, path="", max_entries=200' },
    { name: 'fs_read_file', mod: 'folders', tag: 'Read', cat: 'folders', desc: 'Read a UTF-8 text file safely with line range caps.', schema: 'root, path, start_line=1, end_line=400' },
    { name: 'fs_file_info', mod: 'folders', tag: 'Meta', cat: 'folders', desc: 'Get size, mtime, binary check, and line count.', schema: 'root, path' },
    { name: 'fs_search_files', mod: 'folders', tag: 'Search', cat: 'folders', desc: 'Find files by glob pattern inside an allowed folder.', schema: 'root, pattern="*", max_results=100' },
    { name: 'fs_grep_text', mod: 'folders', tag: 'Grep', cat: 'folders', desc: 'Case-insensitive text search across files in a folder.', schema: 'root, query, glob="*", max_results=50' },
    { name: 'fs_write_file', mod: 'folders', tag: 'Write', cat: 'folders', desc: 'Create or overwrite a text file (requires Write toggle ON).', schema: 'root, path, content, overwrite=False' },
    { name: 'fs_edit_file', mod: 'folders', tag: 'Write', cat: 'folders', desc: 'Replace exact text inside a file (requires Write toggle ON).', schema: 'root, path, target, replacement' },
    { name: 'fs_create_dir', mod: 'folders', tag: 'Write', cat: 'folders', desc: 'Create a directory inside a folder (requires Write toggle ON).', schema: 'root, path' },
    { name: 'fs_move', mod: 'folders', tag: 'Write', cat: 'folders', desc: 'Move or rename inside the same root (requires Write toggle ON).', schema: 'root, src, dst' },
    { name: 'fs_delete', mod: 'folders', tag: 'Delete', cat: 'folders', desc: 'Delete a single file (requires Delete toggle ON).', schema: 'root, path' },
    // DaVinci Resolve module (7)
    { name: 'resolve_status', mod: 'davinci_resolve', tag: 'Resolve', cat: 'davinci', desc: 'Check live DaVinci Resolve connection, page, and project.', schema: '(no args)' },
    { name: 'resolve_get_project_info', mod: 'davinci_resolve', tag: 'Resolve', cat: 'davinci', desc: 'Project resolution, frame rate, and timeline summary.', schema: '(no args)' },
    { name: 'resolve_list_timelines', mod: 'davinci_resolve', tag: 'Resolve', cat: 'davinci', desc: 'List timelines with track counts and frame ranges.', schema: '(no args)' },
    { name: 'resolve_switch_timeline', mod: 'davinci_resolve', tag: 'Resolve', cat: 'davinci', desc: 'Switch active DaVinci Resolve timeline by name.', schema: 'name: str' },
    { name: 'resolve_list_media', mod: 'davinci_resolve', tag: 'Media', cat: 'davinci', desc: 'Browse clips inside Media Pool bins/folders.', schema: 'folder_name=""' },
    { name: 'resolve_add_render_job', mod: 'davinci_resolve', tag: 'Render', cat: 'davinci', desc: 'Add the active timeline to the Deliver render queue.', schema: 'target_dir="", custom_name="", preset=""' },
    { name: 'resolve_execute_python', mod: 'davinci_resolve', tag: 'Python', cat: 'davinci', desc: 'Run Python against live Resolve, project, and timeline.', schema: 'code: str' },
    { name: 'resolve_look', mod: 'davinci_resolve', tag: 'Vision', cat: 'davinci', desc: 'Capture current Resolve viewer frame as an image.', schema: 'max_dim=1024, quality=82, return_base64=False' },
    // OBS Studio module (7)
    { name: 'obs_status', mod: 'obs_studio', tag: 'OBS', cat: 'obs', desc: 'OBS version, active scene, recording & stream state.', schema: '(no args)' },
    { name: 'obs_list_scenes', mod: 'obs_studio', tag: 'OBS', cat: 'obs', desc: 'List all OBS scenes and mark the active program scene.', schema: '(no args)' },
    { name: 'obs_switch_scene', mod: 'obs_studio', tag: 'OBS', cat: 'obs', desc: 'Switch the live OBS program scene.', schema: 'scene_name: str' },
    { name: 'obs_list_sources', mod: 'obs_studio', tag: 'OBS', cat: 'obs', desc: 'List sources and enabled visibility state in a scene.', schema: 'scene_name=""' },
    { name: 'obs_set_source_visible', mod: 'obs_studio', tag: 'OBS', cat: 'obs', desc: 'Show or hide a source inside an OBS scene.', schema: 'source_name, visible, scene_name=""' },
    { name: 'obs_control_recording', mod: 'obs_studio', tag: 'Record', cat: 'obs', desc: 'Start, stop, pause, resume, or toggle OBS recording.', schema: 'action: str' },
    { name: 'obs_control_streaming', mod: 'obs_studio', tag: 'Stream', cat: 'obs', desc: 'Start, stop, or toggle OBS live streaming.', schema: 'action: str' },
    { name: 'obs_look', mod: 'obs_studio', tag: 'Vision', cat: 'obs', desc: 'Capture a live screenshot from OBS scene or source.', schema: 'source_name="", width=960, height=540, return_base64=False' },
    // Adobe After Effects & Photoshop module (5)
    { name: 'adobe_status', mod: 'adobe_ae', tag: 'Adobe', cat: 'adobe', desc: 'Detect installed Photoshop and After Effects paths.', schema: '(no args)' },
    { name: 'photoshop_run_jsx', mod: 'adobe_ae', tag: 'PS JSX', cat: 'adobe', desc: 'Run ExtendScript inside Adobe Photoshop.', schema: 'script: str' },
    { name: 'photoshop_list_layers', mod: 'adobe_ae', tag: 'PS', cat: 'adobe', desc: 'Inspect active Photoshop document size and layers.', schema: '(no args)' },
    { name: 'aftereffects_run_jsx', mod: 'adobe_ae', tag: 'AE JSX', cat: 'adobe', desc: 'Run ExtendScript inside Adobe After Effects.', schema: 'script: str' },
    { name: 'aftereffects_list_comps', mod: 'adobe_ae', tag: 'AE', cat: 'adobe', desc: 'List compositions in the active After Effects project.', schema: '(no args)' },
    { name: 'photoshop_look', mod: 'adobe_ae', tag: 'Vision', cat: 'adobe', desc: 'Capture active Photoshop document preview as an image.', schema: 'max_dim=1024, quality=82, return_base64=False' },
    { name: 'aftereffects_look', mod: 'adobe_ae', tag: 'Vision', cat: 'adobe', desc: 'Capture After Effects composition frame as an image.', schema: 'time_sec=None, max_dim=1024, return_base64=False' }
  ];

  let appState = { config: {}, running: false, dev_mode: false, version: 'v2.0.0', hub: null };
  let activeTab = 'Deck';
  let activeHubView = 'connectors';
  let activeToolCat = 'all';
  let pollTimer = null;
  let toastTimer = null;
  let lastDoctorChecks = [];
  let expandedDocKeys = new Set();
  let lastLogs = [];

  function escapeHtml(s) {
    return String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  function currentMcpUrl() {
    const dom = (appState.config && appState.config.domain) || 'your-domain.ngrok-free.dev';
    return 'https://' + dom + '/mcp';
  }

  function showToast(msg, isErr) {
    const el = document.getElementById('toast');
    el.textContent = msg;
    el.className = 'toast show' + (isErr ? ' err' : '');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { el.className = 'toast'; }, 2600);
  }

  function applyDevModeUI(enabled) {
    appState.dev_mode = !!enabled;
    document.querySelectorAll('.dev-only').forEach(el => {
      el.classList.toggle('hidden', !appState.dev_mode);
    });
    const sw = document.getElementById('devModeSwitch');
    if (sw) {
      sw.classList.toggle('on', appState.dev_mode);
      sw.setAttribute('aria-checked', String(appState.dev_mode));
    }
    renderTools();
    if (lastDoctorChecks.length) renderDoctorChecks(lastDoctorChecks);
  }

  async function toggleDevMode() {
    const next = !appState.dev_mode;
    const res = await window.pywebview.api.set_dev_mode(next);
    if (res && res.ok) {
      appState.config = res.config;
      applyDevModeUI(res.dev_mode);
      showToast(res.dev_mode ? 'Developer Mode enabled' : 'Developer Mode disabled');
    }
  }

  function switchTab(tab) {
    if (tab === 'Tools') {
      tab = 'Hub';
      setHubView('tools');
    }
    activeTab = tab;
    document.getElementById('viewSetup').classList.add('hidden');
    document.getElementById('bottomDock').classList.remove('hidden');
    document.getElementById('dockScrim').classList.remove('hidden');
    ['Deck', 'Doctor', 'Hub', 'Settings'].forEach(t => {
      document.getElementById('tab' + t).classList.toggle('hidden', t !== tab);
      document.getElementById('dock' + t).classList.toggle('active', t === tab);
    });
    if (tab === 'Doctor') refreshDoctor();
    if (tab === 'Settings') fillSettingsForm(appState.config);
    if (tab === 'Hub') {
      refreshHub();
      renderTools();
    }
    window.scrollTo(0, 0);
  }

  function setHubView(view) {
    activeHubView = view === 'tools' ? 'tools' : 'connectors';
    const cBtn = document.getElementById('hubSegConnectors');
    const tBtn = document.getElementById('hubSegTools');
    const cView = document.getElementById('hubConnectorsView');
    const tView = document.getElementById('hubToolsView');
    if (cBtn) cBtn.classList.toggle('active', activeHubView === 'connectors');
    if (tBtn) tBtn.classList.toggle('active', activeHubView === 'tools');
    if (cView) cView.classList.toggle('hidden', activeHubView !== 'connectors');
    if (tView) tView.classList.toggle('hidden', activeHubView !== 'tools');
    if (activeHubView === 'tools') renderTools();
  }

  function showSetupWizard() {
    document.getElementById('bottomDock').classList.add('hidden');
    document.getElementById('dockScrim').classList.add('hidden');
    ['Deck', 'Doctor', 'Hub', 'Settings'].forEach(t => {
      document.getElementById('tab' + t).classList.add('hidden');
    });
    document.getElementById('viewSetup').classList.remove('hidden');
  }

  let issueImages = [];

  function openIssueModal() {
    clearIssueError();
    document.getElementById('issueModal').classList.remove('hidden');
  }
  function closeIssueModal() {
    document.getElementById('issueModal').classList.add('hidden');
  }
  function clearIssueError() {
    const el = document.getElementById('issueErr');
    if (el) { el.classList.add('hidden'); el.textContent = ''; }
  }
  function showIssueError(msg) {
    const el = document.getElementById('issueErr');
    if (el) { el.textContent = msg; el.classList.remove('hidden'); }
  }
  function renderIssueThumbs() {
    const wrap = document.getElementById('issueThumbs');
    const btn = document.getElementById('issueAddImgBtn');
    if (btn) {
      btn.textContent = `+ Add Image (${issueImages.length}/3)`;
      btn.disabled = issueImages.length >= 3;
    }
    if (!wrap) return;
    if (issueImages.length === 0) {
      wrap.classList.add('hidden');
      wrap.innerHTML = '';
      return;
    }
    wrap.classList.remove('hidden');
    wrap.innerHTML = issueImages.map((img, i) => `
      <div class="issue-thumb">
        <img src="${img.data_url}" alt="Screenshot ${i + 1}">
        <button type="button" onclick="removeIssueImage(${i})" aria-label="Remove image">&times;</button>
      </div>
    `).join('');
  }
  function removeIssueImage(idx) {
    issueImages.splice(idx, 1);
    renderIssueThumbs();
  }
  function handleIssueFiles(ev) {
    clearIssueError();
    const files = Array.from(ev.target.files || []);
    ev.target.value = '';
    if (issueImages.length + files.length > 3) {
      showIssueError('Maximum 3 images allowed.');
    }
    const remaining = Math.max(0, 3 - issueImages.length);
    for (const file of files.slice(0, remaining)) {
      if (!file.type.startsWith('image/')) continue;
      if (file.size > 8 * 1024 * 1024) {
        showIssueError('Each image must be under 8 MB.');
        continue;
      }
      const reader = new FileReader();
      reader.onload = () => {
        if (issueImages.length < 3) {
          issueImages.push({ name: file.name, data_url: String(reader.result || '') });
          renderIssueThumbs();
        }
      };
      reader.readAsDataURL(file);
    }
  }
  async function submitIssue() {
    clearIssueError();
    const msg = (document.getElementById('issueText')?.value || '').trim();
    if (!msg) {
      showIssueError('Please describe what went wrong.');
      return;
    }
    if (/(https?:\/\/|www\.|[a-zA-Z0-9-]+\.(com|org|net|io|dev|gg|me|co|app|xyz)\b)/i.test(msg)) {
      showIssueError('Links are not allowed in issue reports.');
      return;
    }
    const btn = document.getElementById('issueSendBtn');
    if (btn) { btn.disabled = true; btn.textContent = 'Opening...'; }
    const res = await window.pywebview.api.submit_issue_report(msg, issueImages);
    if (btn) { btn.disabled = false; btn.textContent = 'Send Issue'; }
    if (!res || !res.ok) {
      showIssueError((res && res.message) || 'Could not prepare report.');
      return;
    }
    showToast(res.message);
    document.getElementById('issueText').value = '';
    issueImages = [];
    renderIssueThumbs();
    closeIssueModal();
  }

  function openAbout() {
    document.getElementById('aboutVersion').textContent = appState.version || 'v2.0.0';
    document.getElementById('aboutModal').classList.remove('hidden');
  }
  function closeAbout() {
    document.getElementById('aboutModal').classList.add('hidden');
  }
  function openMaithil() { window.pywebview.api.open_url('https://' + 'maithil.studio'); }
  function openGithub() { window.pywebview.api.open_url('https://' + 'github.com/vickysahuhere'); }
  function openNgrokDashboard() { window.pywebview.api.open_url('https://' + 'dashboard.ngrok.com/get-started/your-authtoken'); }
  function openNgrokDomains() { window.pywebview.api.open_url('https://' + 'dashboard.ngrok.com/domains'); }

  function setToolFilter(cat) {
    activeToolCat = cat;
    document.querySelectorAll('.filter-chip').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.cat === cat);
    });
    renderTools();
  }

  function isModOn(modId) {
    const mods = (appState.hub && appState.hub.modules) || [];
    const found = mods.find(m => m.id === modId);
    return found ? !!found.enabled : true;
  }

  function modIconSvg(modId) {
    if (modId === 'blender') {
      return '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l8 4.5v9L12 21l-8-4.5v-9L12 3Z"/><path d="M12 12l8-4.5M12 12v9M12 12L4 7.5"/></svg>';
    }
    if (modId === 'folders') {
      return '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7Z"/></svg>';
    }
    if (modId === 'davinci_resolve') {
      return '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="7.5" r="3"/><circle cx="7.5" cy="15.5" r="3"/><circle cx="16.5" cy="15.5" r="3"/></svg>';
    }
    if (modId === 'obs_studio') {
      return '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="2.8"/></svg>';
    }
    if (modId === 'adobe_ae') {
      return '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3.5" y="3.5" width="17" height="17" rx="4"/><path d="M8.5 16l2.5-8 2.5 8M9.3 13.5h3.4M16 11v5"/></svg>';
    }
    return '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="16" rx="4"/><path d="M9 12h6M12 9v6"/></svg>';
  }

  function renderHub(hub) {
    if (!hub) return;
    appState.hub = hub;
    const mods = hub.modules || [];
    const folders = hub.folders || [];
    const enabledCount = typeof hub.enabled_tools_count === 'number' ? hub.enabled_tools_count : 0;

    const badge = document.getElementById('hubEnabledBadge');
    if (badge) badge.textContent = `${enabledCount} tool${enabledCount === 1 ? '' : 's'} live`;
    const tSeg = document.getElementById('hubSegTools');
    if (tSeg) tSeg.textContent = `Tools (${MCP_TOOLS.length})`;

    // Active modules
    const modList = document.getElementById('hubModulesList');
    if (modList) {
      const activeMods = mods.filter(m => m.status === 'available');
      modList.innerHTML = activeMods.map(m => {
        const subText = m.id === 'folders'
          ? `${m.tool_count} tools · ${folders.filter(f => f.enabled).length} folder${folders.filter(f => f.enabled).length === 1 ? '' : 's'} active`
          : `${m.tool_count} tools · ${escapeHtml(m.transport || '')}`;
        return `
          <div class="mod-row">
            <div class="mod-left">
              <div class="mod-ico ${m.enabled ? 'on' : ''}">${modIconSvg(m.id)}</div>
              <div class="mod-meta">
                <div class="mod-name-row">
                  <span class="mod-name">${escapeHtml(m.name)}</span>
                </div>
                <span class="mod-sub">${subText}</span>
              </div>
            </div>
            <button class="switch ${m.enabled ? 'on' : ''}" role="switch" aria-checked="${m.enabled ? 'true' : 'false'}"
              aria-label="Toggle ${escapeHtml(m.name)}" onclick="toggleModule('${escapeHtml(m.id)}', ${!m.enabled})"></button>
          </div>
        `;
      }).join('');
    }

    // Connected folders
    const fList = document.getElementById('hubFoldersList');
    if (fList) {
      if (folders.length === 0) {
        fList.innerHTML = '<div class="card empty-hub">No folders connected yet. <strong>Assigning a project folder is recommended</strong> to keep work easy — click <strong>+ Add Folder</strong> so AI can read briefs, save scripts, and organize renders in one place.</div>';
      } else {
        fList.innerHTML = folders.map(f => {
          const miss = f.exists === false ? '<span class="pill-badge warn">Missing</span>' : '';
          return `
            <div class="card folder-card ${f.enabled ? '' : 'disabled'}">
              <div class="folder-top">
                <div class="folder-title-wrap">
                  <div class="mod-ico ${f.enabled ? 'on' : ''}">${modIconSvg('folders')}</div>
                  <div class="mod-meta">
                    <div class="mod-name-row">
                      <span class="folder-alias">${escapeHtml(f.alias)}</span>
                      ${miss}
                    </div>
                    <span class="folder-path selectable" title="${escapeHtml(f.path)}">${escapeHtml(f.path)}</span>
                  </div>
                </div>
                <button class="switch ${f.enabled ? 'on' : ''}" role="switch" aria-checked="${f.enabled ? 'true' : 'false'}"
                  aria-label="Toggle folder ${escapeHtml(f.alias)}" onclick="toggleFolderFlag('${escapeHtml(f.id)}', 'enabled', ${!f.enabled})"></button>
              </div>
              <div class="folder-perms">
                <div class="perm-chips">
                  <span class="perm-chip readonly" title="Read access is enabled whenever folder is Active">Read</span>
                  <button class="perm-chip ${f.allow_write ? 'write-on' : ''}" type="button"
                    onclick="toggleFolderFlag('${escapeHtml(f.id)}', 'allow_write', ${!f.allow_write})">${f.allow_write ? 'Write ON' : 'Write OFF'}</button>
                  <button class="perm-chip ${f.allow_delete ? 'delete-on' : ''}" type="button"
                    onclick="toggleFolderFlag('${escapeHtml(f.id)}', 'allow_delete', ${!f.allow_delete})">${f.allow_delete ? 'Delete ON' : 'Delete OFF'}</button>
                </div>
                <button class="folder-remove" type="button" title="Disconnect from Articulous (never deletes files)"
                  onclick="removeFolder('${escapeHtml(f.id)}')">Remove</button>
              </div>
            </div>
          `;
        }).join('');
      }
    }

    // Planned connectors (auto-hidden when all modules are live)
    const pHead = document.getElementById('hubPlannedHead');
    const pList = document.getElementById('hubPlannedList');
    if (pList) {
      const planned = mods.filter(m => m.status === 'planned');
      if (pHead) pHead.classList.toggle('hidden', planned.length === 0);
      pList.classList.toggle('hidden', planned.length === 0);
      pList.innerHTML = planned.map(m => `
        <div class="mod-row" style="opacity:0.74;">
          <div class="mod-left">
            <div class="mod-ico">${modIconSvg(m.id)}</div>
            <div class="mod-meta">
              <div class="mod-name-row">
                <span class="mod-name">${escapeHtml(m.name)}</span>
              </div>
              <span class="mod-sub">${escapeHtml(m.category)} · ${escapeHtml(m.transport || '')}</span>
            </div>
          </div>
          <span class="pill-badge">Planned</span>
        </div>
      `).join('');
    }
  }

  async function refreshHub() {
    if (!window.pywebview || !window.pywebview.api || !window.pywebview.api.get_hub_state) return;
    const res = await window.pywebview.api.get_hub_state();
    if (res && res.ok) renderHub(res);
  }

  async function toggleModule(moduleId, enabled) {
    const res = await window.pywebview.api.set_module_enabled(moduleId, enabled);
    if (res && res.ok) {
      renderHub(res.hub);
      renderTools();
      showToast(res.message);
      await pollStatus();
    } else if (res) {
      showToast(res.message || 'Failed to toggle module', true);
    }
  }

  async function addFolderViaPicker() {
    const btn = document.getElementById('addFolderBtn');
    if (btn) btn.disabled = true;
    const picked = await window.pywebview.api.pick_folder();
    if (btn) btn.disabled = false;
    if (!picked || !picked.ok) {
      if (picked && !picked.cancelled && picked.message) showToast(picked.message, true);
      return;
    }
    const added = await window.pywebview.api.add_folder(picked.path, '', false, false);
    if (added && added.ok) {
      renderHub(added.hub);
      showToast(added.message);
      await pollStatus();
    } else if (added) {
      showToast(added.message || 'Could not add folder', true);
    }
  }

  async function toggleFolderFlag(folderId, field, value) {
    const patch = {};
    patch[field] = value;
    const res = await window.pywebview.api.update_folder(folderId, patch);
    if (res && res.ok) {
      renderHub(res.hub);
      const label = field === 'enabled' ? (value ? 'Active' : 'Paused') : (field === 'allow_write' ? (value ? 'Write ON' : 'Write OFF') : (value ? 'Delete ON' : 'Delete OFF'));
      showToast(`${res.folder.alias}: ${label}`);
      await pollStatus();
    } else if (res) {
      showToast(res.message || 'Update failed', true);
    }
  }

  async function removeFolder(folderId) {
    const res = await window.pywebview.api.remove_folder(folderId);
    if (res && res.ok) {
      renderHub(res.hub);
      showToast(res.message);
      await pollStatus();
    } else if (res) {
      showToast(res.message || 'Remove failed', true);
    }
  }

  function renderTools() {
    const list = document.getElementById('toolsList');
    if (!list) return;
    const q = (document.getElementById('toolSearch')?.value || '').trim().toLowerCase();
    const filtered = MCP_TOOLS.filter(t => {
      if (activeToolCat === 'blender' && t.mod !== 'blender') return false;
      else if (activeToolCat === 'folders' && t.mod !== 'folders') return false;
      else if (activeToolCat === 'davinci' && t.mod !== 'davinci_resolve') return false;
      else if (activeToolCat === 'obs' && t.mod !== 'obs_studio') return false;
      else if (activeToolCat === 'adobe' && t.mod !== 'adobe_ae') return false;
      else if (activeToolCat !== 'all' && !['blender','folders','davinci','obs','adobe'].includes(activeToolCat) && t.cat !== activeToolCat) return false;
      if (q && !t.name.toLowerCase().includes(q) && !t.desc.toLowerCase().includes(q) && !t.tag.toLowerCase().includes(q) && !t.mod.toLowerCase().includes(q)) return false;
      return true;
    });
    list.innerHTML = '';
    if (filtered.length === 0) {
      list.innerHTML = '<div class="tool-row"><div class="tool-desc" style="text-align:center; padding:12px 0;">No tools match "' + escapeHtml(q) + '".</div></div>';
      return;
    }
    for (const t of filtered) {
      const enabled = isModOn(t.mod);
      const row = document.createElement('div');
      row.className = 'tool-row' + (enabled ? '' : ' mod-off');
      const schemaHtml = appState.dev_mode ? `<div class="tool-schema">${escapeHtml(t.schema)}</div>` : '';
      const offPill = enabled ? '' : '<span class="pill-badge warn">OFF</span>';
      row.innerHTML = `
        <div class="tool-head">
          <div class="tool-left">
            <span class="tool-name" title="Click to copy tool name" onclick="copyText('${t.name}', 'Copied ${t.name}')">${t.name}</span>
            ${offPill}
          </div>
          <span class="tool-tag t-${t.cat}">${t.tag}</span>
        </div>
        <div class="tool-desc">${escapeHtml(t.desc)}</div>
        ${schemaHtml}
      `;
      list.appendChild(row);
    }
  }

  function renderDoctorChecks(checks) {
    lastDoctorChecks = checks || [];
    const list = document.getElementById('docList');
    if (!list) return;
    list.innerHTML = '';

    let okCount = 0, warnCount = 0, errCount = 0;
    for (const c of lastDoctorChecks) {
      if (c.status === 'ok') okCount++;
      else if (c.status === 'error') errCount++;
      else warnCount++;
    }
    const total = Math.max(1, lastDoctorChecks.length);
    const circ = 119.38;
    const arc = document.getElementById('healthRingArc');
    if (arc) {
      arc.style.strokeDashoffset = String(circ * (1 - okCount / total));
      arc.style.stroke = errCount > 0 ? '#E11D48' : (warnCount > 0 ? '#D97706' : '#10B981');
    }
    const num = document.getElementById('healthRingNum');
    if (num) num.textContent = `${okCount}/${lastDoctorChecks.length}`;
    const verdict = document.getElementById('docVerdict');
    if (verdict) {
      if (errCount > 0) verdict.textContent = `${errCount} critical issue${errCount > 1 ? 's' : ''}`;
      else if (warnCount > 0) verdict.textContent = `${warnCount} item${warnCount > 1 ? 's' : ''} to review`;
      else verdict.textContent = 'All systems healthy';
    }
    const badges = document.getElementById('docBadges');
    if (badges) {
      const parts = [];
      if (okCount) parts.push(`<span class="pill-badge ok">${okCount} OK</span>`);
      if (warnCount) parts.push(`<span class="pill-badge warn">${warnCount} Warn</span>`);
      if (errCount) parts.push(`<span class="pill-badge err">${errCount} Error</span>`);
      badges.innerHTML = parts.join('');
    }

    const iconOk = '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6L9 17l-5-5"/></svg>';
    const iconWarn = '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.7" stroke-linecap="round"><path d="M12 7v6"/><circle cx="12" cy="17.2" r="1.2" fill="currentColor" stroke="none"/></svg>';
    const iconErr = '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="M18 6L6 18M6 6l12 12"/></svg>';

    for (const chk of lastDoctorChecks) {
      const card = document.createElement('div');
      const statusCls = chk.status === 'ok' ? 'ok' : (chk.status === 'error' ? 'error' : 'warn');
      card.className = 'doc-card ' + statusCls;
      const ico = chk.status === 'ok' ? iconOk : (chk.status === 'error' ? iconErr : iconWarn);
      const isExpanded = appState.dev_mode || chk.status !== 'ok' || expandedDocKeys.has(chk.title);
      let fixHtml = '';
      if (chk.fix_action && chk.fix_label) {
        const btnCls = chk.status === 'error' ? 'btn sm accent' : 'btn sm primary';
        fixHtml = `<button class="${btnCls}" onclick="event.stopPropagation(); runDoctorFix('${escapeHtml(chk.fix_action)}')">${escapeHtml(chk.fix_label)}</button>`;
      }
      const detailHtml = isExpanded ? `<div class="doc-detail">${escapeHtml(chk.detail)}</div>` : '';
      card.innerHTML = `
        <div class="doc-head" onclick="toggleDocDetail('${escapeHtml(chk.title).replace(/'/g, "\\'")}')">
          <div class="doc-title-wrap">
            <span class="doc-ico">${ico}</span>
            <span class="doc-name">${escapeHtml(chk.title)}</span>
          </div>
          ${fixHtml}
        </div>
        ${detailHtml}
      `;
      list.appendChild(card);
    }
  }

  function toggleDocDetail(title) {
    if (expandedDocKeys.has(title)) expandedDocKeys.delete(title);
    else expandedDocKeys.add(title);
    if (lastDoctorChecks.length) renderDoctorChecks(lastDoctorChecks);
  }

  let psChecksCache = [];

  async function refreshPowerShellChecks() {
    if (!window.pywebview || !window.pywebview.api || !window.pywebview.api.get_powershell_checks) return;
    const list = document.getElementById('psChecksList');
    if (!list) return;
    const res = await window.pywebview.api.get_powershell_checks();
    psChecksCache = (res && res.checks) || [];
    list.innerHTML = psChecksCache.map((c, idx) => `
      <div class="ps-card">
        <div class="ps-head">
          <span>${escapeHtml(c.title)}</span>
          <button class="console-copy" type="button" onclick="copyPsCheck(${idx})">Copy</button>
        </div>
        <pre class="ps-cmd">${escapeHtml(c.cmd)}</pre>
      </div>
    `).join('');
  }

  function copyPsCheck(idx) {
    const item = psChecksCache[idx];
    if (item && item.cmd) copyText(item.cmd, `Copied check #${idx + 1}`);
  }

  async function refreshDoctor() {
    const btn = document.getElementById('rerunDocBtn');
    const list = document.getElementById('docList');
    if (btn) { btn.disabled = true; btn.textContent = 'Scanning...'; }
    list.innerHTML = '<div class="doc-card ok"><div class="doc-name" style="color:var(--ink-2);">Running hop-by-hop diagnostics...</div></div>';
    const res = await window.pywebview.api.run_doctor();
    if (btn) { btn.disabled = false; btn.textContent = 'Run Checks'; }
    renderDoctorChecks(res.checks || []);
    refreshPowerShellChecks();
  }

  async function runDoctorFix(action) {
    if (action === 'open_settings') {
      switchTab('Settings');
      return;
    }
    showToast('Applying fix...');
    const res = await window.pywebview.api.run_doctor_fix(action);
    showToast(res.message, !res.ok);
    await refreshDoctor();
    await pollStatus();
  }

  function goWizardStep(n) {
    for (let i = 1; i <= 4; i++) {
      document.getElementById('wizardStep' + i).classList.toggle('hidden', i !== n);
      const pill = document.getElementById('pill' + i);
      pill.classList.remove('active', 'done');
      if (i < n) pill.classList.add('done');
      if (i === n) pill.classList.add('active');
    }
    if (n === 1) refreshBlenderInstalls();
    if (n === 2) refreshNgrok();
  }

  function renderBlenderSummary(installs) {
    const el = document.getElementById('wizBlenderSummary');
    if (!el) return;
    if (!installs || installs.length === 0) {
      el.textContent = 'Open Blender once, then click Rescan.';
      return;
    }
    const vers = installs.map(i => i.version).join(', ');
    const allReady = installs.every(i => i.addon_up_to_date);
    el.textContent = allReady
      ? `Blender ${vers} detected — Articulous add-on is up to date.`
      : `Blender ${vers} detected — install the bundled Articulous add-on.`;
  }

  async function refreshBlenderInstalls() {
    const res = await window.pywebview.api.get_blender_installs();
    renderBlenderSummary(res.installs || []);
  }

  async function doInstallAddon(fromWizard) {
    const btn = fromWizard ? document.getElementById('wizInstallAddonBtn') : null;
    if (btn) { btn.disabled = true; btn.textContent = 'Installing...'; }
    showToast('Installing Articulous add-on...');
    const res = await window.pywebview.api.install_addon(true);
    if (btn) { btn.disabled = false; btn.textContent = 'Install Add-on'; }
    showToast(res.message, !res.ok);
    if (res.installs) renderBlenderSummary(res.installs);
  }

  async function refreshNgrok() {
    const res = await window.pywebview.api.check_ngrok_status();
    const stateEl = document.getElementById('setupNgrokState');
    const installBtn = document.getElementById('installNgrokBtn');
    if (res.found) {
      stateEl.textContent = 'Ready';
      stateEl.style.color = 'var(--ok-ink)';
      installBtn.classList.add('hidden');
    } else {
      stateEl.textContent = 'Not installed';
      stateEl.style.color = 'var(--warn-ink)';
      installBtn.classList.remove('hidden');
    }
  }

  let ngrokDlPoll = null;

  function renderNgrokProgress(p) {
    const box = document.getElementById('ngrokDlBox');
    const phase = document.getElementById('ngrokDlPhase');
    const stats = document.getElementById('ngrokDlStats');
    const fill = document.getElementById('ngrokDlFill');
    const err = document.getElementById('ngrokDlErr');
    if (!box) return;
    box.classList.remove('hidden');
    const pct = Math.max(0, Math.min(100, Number(p.percent || 0)));
    if (phase) phase.textContent = p.phase || 'Downloading ngrok...';
    if (stats) {
      if (p.total_mb > 0) stats.textContent = `${Number(p.downloaded_mb || 0).toFixed(1)} / ${Number(p.total_mb).toFixed(1)} MB (${Math.round(pct)}%)`;
      else if (p.downloaded_mb > 0) stats.textContent = `${Number(p.downloaded_mb).toFixed(1)} MB (${Math.round(pct)}%)`;
      else stats.textContent = `${Math.round(pct)}%`;
    }
    if (fill) {
      fill.style.width = `${pct}%`;
      fill.classList.toggle('ok', !!(p.done && p.ok));
      fill.classList.toggle('err', !!(p.done && !p.ok));
    }
    if (err) {
      const showErr = !!(p.done && !p.ok && p.message);
      err.classList.toggle('hidden', !showErr);
      if (showErr) err.textContent = p.message;
    }
  }

  async function doInstallNgrok() {
    const btn = document.getElementById('installNgrokBtn');
    btn.disabled = true;
    btn.textContent = 'Downloading...';
    renderNgrokProgress({ phase: 'Starting download...', percent: 2, downloaded_mb: 0, total_mb: 0, done: false, ok: false });

    const res = await window.pywebview.api.install_ngrok();
    if (res && res.already_installed) {
      btn.disabled = false;
      btn.textContent = 'Install ngrok';
      renderNgrokProgress({ phase: 'Ready', percent: 100, done: true, ok: true });
      showToast(res.message);
      await refreshNgrok();
      return;
    }
    if (!res || !res.ok) {
      btn.disabled = false;
      btn.textContent = 'Retry Install';
      renderNgrokProgress({ phase: 'Failed', percent: 0, done: true, ok: false, message: (res && res.message) || 'Install failed.' });
      showToast((res && res.message) || 'Install failed.', true);
      return;
    }

    clearInterval(ngrokDlPoll);
    ngrokDlPoll = setInterval(async () => {
      try {
        const p = await window.pywebview.api.get_ngrok_install_progress();
        renderNgrokProgress(p);
        if (p.done) {
          clearInterval(ngrokDlPoll);
          btn.disabled = false;
          btn.textContent = p.ok ? 'Installed' : 'Retry Install';
          showToast(p.message || (p.ok ? 'ngrok ready.' : 'Download failed.'), !p.ok);
          await refreshNgrok();
        }
      } catch (_) {}
    }, 250);
  }

  async function doUpdateNgrok() {
    showToast('Updating ngrok...');
    const res = await window.pywebview.api.update_ngrok();
    showToast(res.message, !res.ok);
  }

  function updateDashFields(cfg) {
    const dom = cfg.domain || 'your-domain.ngrok-free.dev';
    const hostEl = document.getElementById('mcpUrlHost');
    if (hostEl) hostEl.textContent = dom;
  }

  function fillSettingsForm(cfg) {
    document.getElementById('setToken').value = cfg.authtoken || '';
    document.getElementById('setDomain').value = cfg.domain || '';
    document.getElementById('setBlenderPort').value = cfg.blender_port || 9876;
    document.getElementById('setBridgePort').value = cfg.bridge_port || 8000;
    const obsP = document.getElementById('setObsPort');
    if (obsP) obsP.value = cfg.obs_port || 4455;
    const obsPw = document.getElementById('setObsPassword');
    if (obsPw) obsPw.value = cfg.obs_password || '';
    document.getElementById('setNgrokPath').value = cfg.ngrok_path || '';
    document.getElementById('setBlenderExe').value = cfg.blender_exe || '';
  }

  function togglePw(id) {
    const el = document.getElementById(id);
    el.type = el.type === 'password' ? 'text' : 'password';
  }

  async function saveSetup() {
    const btn = document.getElementById('saveSetupBtn');
    btn.disabled = true;
    const res = await window.pywebview.api.save_settings({
      authtoken: document.getElementById('setupToken').value,
      domain: document.getElementById('setupDomain').value,
      blender_port: 9876,
      bridge_port: 8000,
    });
    btn.disabled = false;
    if (!res.ok) {
      showToast(res.message, true);
      return;
    }
    appState.config = res.config;
    updateDashFields(res.config);
    document.getElementById('wizMcpUrl').textContent = 'https://' + res.config.domain + '/mcp';
    showToast('Credentials saved');
    goWizardStep(4);
  }

  async function saveSettingsForm() {
    const res = await window.pywebview.api.save_settings({
      authtoken: document.getElementById('setToken').value,
      domain: document.getElementById('setDomain').value,
      blender_port: document.getElementById('setBlenderPort').value,
      bridge_port: document.getElementById('setBridgePort').value,
      obs_port: document.getElementById('setObsPort')?.value || 4455,
      obs_password: document.getElementById('setObsPassword')?.value || '',
      ngrok_path: document.getElementById('setNgrokPath').value,
      blender_exe: document.getElementById('setBlenderExe').value,
      dev_mode: appState.dev_mode,
    });
    if (!res.ok) {
      showToast(res.message, true);
      return;
    }
    appState.config = res.config;
    updateDashFields(res.config);
    showToast('Settings saved');
  }

  function openWizardFromSettings() {
    document.getElementById('setupToken').value = appState.config.authtoken || '';
    document.getElementById('setupDomain').value = appState.config.domain || '';
    showSetupWizard();
    goWizardStep(1);
  }

  async function copyText(text, toastMsg) {
    let ok = false;
    // 1. Native OS clipboard via pywebview backend (most reliable in Edge WebView2)
    if (window.pywebview && window.pywebview.api && typeof window.pywebview.api.copy_to_clipboard === 'function') {
      try {
        const res = await window.pywebview.api.copy_to_clipboard(text);
        if (res && res.ok) ok = true;
      } catch (_) {}
    }
    // 2. Modern Clipboard API fallback
    if (!ok && navigator.clipboard && navigator.clipboard.writeText) {
      try {
        await navigator.clipboard.writeText(text);
        ok = true;
      } catch (_) {}
    }
    // 3. Legacy execCommand fallback
    if (!ok) {
      try {
        const ta = document.createElement('textarea');
        ta.value = text;
        ta.setAttribute('readonly', '');
        ta.style.position = 'fixed';
        ta.style.left = '-9999px';
        ta.style.top = '0';
        document.body.appendChild(ta);
        ta.focus();
        ta.select();
        ta.setSelectionRange(0, text.length);
        ok = document.execCommand('copy');
        document.body.removeChild(ta);
      } catch (_) {}
    }
    showToast(ok ? toastMsg : 'Copy failed — please copy manually', !ok);
    return ok;
  }

  function copyWizUrl() {
    const url = document.getElementById('wizMcpUrl').textContent;
    copyText(url, 'MCP URL copied');
    const btn = document.getElementById('wizCopyBtn');
    btn.textContent = 'Copied';
    setTimeout(() => { btn.textContent = 'Copy'; }, 1400);
  }

  function finishWizard() {
    updateDashFields(appState.config);
    switchTab('Deck');
    startPolling();
  }

  async function doResetSetup() {
    const res = await window.pywebview.api.reset_setup();
    appState.config = res.config;
    applyDevModeUI(false);
    document.getElementById('setupToken').value = '';
    document.getElementById('setupDomain').value = '';
    showSetupWizard();
    goWizardStep(1);
    showToast('Configuration cleared');
  }

  async function toggleConnection() {
    const btn = document.getElementById('toggleBtn');
    btn.disabled = true;
    if (appState.running) {
      await window.pywebview.api.stop_bridge();
      appState.running = false;
      showToast('Bridge stopped');
    } else {
      const res = await window.pywebview.api.start_bridge();
      if (!res.ok) {
        showToast(res.message, true);
      } else {
        appState.running = true;
        showToast('Articulous is live');
      }
    }
    btn.disabled = false;
    await pollStatus();
  }

  function copyMcpUrl() {
    const url = currentMcpUrl();
    copyText(url, 'Endpoint URL copied');
    const lbl = document.getElementById('copyBtnLbl');
    if (lbl) {
      lbl.textContent = 'Copied!';
      setTimeout(() => { lbl.textContent = 'Copy Endpoint'; }, 1500);
    }
  }

  async function copyClientConfig(client) {
    const url = currentMcpUrl();
    let payload = url;
    let label = 'HTTPS /mcp URL';
    if (client === 'cursor') {
      payload = JSON.stringify({ mcpServers: { articulous: { url } } }, null, 2);
      label = 'Cursor mcpServers JSON';
    } else if (client === 'claude') {
      payload = url;
      label = 'Claude HTTPS /mcp URL';
    } else if (client === 'gemini') {
      payload = url;
      label = 'Gemini HTTPS /mcp URL';
    } else if (client === 'chatgpt') {
      payload = url;
      label = 'ChatGPT HTTPS /mcp URL';
    }
    const ok = await copyText(payload, `Copied ${label}`);
    if (ok) {
      const idMap = { claude: 'cliClaude', gemini: 'cliGemini', chatgpt: 'cliChatgpt', cursor: 'cliCursor' };
      const tile = document.getElementById(idMap[client]);
      if (tile) {
        tile.classList.add('copied');
        setTimeout(() => tile.classList.remove('copied'), 1200);
      }
    }
  }

  function copyLogs() {
    copyText(lastLogs.join('\n'), 'Logs copied');
  }

  async function testMcpUrl() {
    const btn = document.getElementById('testBtn');
    const lbl = document.getElementById('testBtnLbl');
    const badge = document.getElementById('endpointBadge');
    btn.disabled = true;
    if (lbl) lbl.textContent = '...';
    const res = await window.pywebview.api.test_mcp_endpoint();
    btn.disabled = false;
    if (lbl) lbl.textContent = 'Test';
    if (badge) {
      badge.className = 'pill-badge ' + (res.ok ? 'ok' : 'err');
      badge.textContent = res.ok ? 'Verified' : 'Unreachable';
    }
    showToast(res.message, !res.ok);
  }

  function renderBlendChip(connected, filename) {
    const chip = document.getElementById('hdrChip');
    const dot = document.getElementById('hdrDot');
    const wrap = document.getElementById('hdrBlend');
    chip.classList.toggle('connected', !!connected);
    dot.className = 'status-dot ' + (connected ? 'live-pulse' : '');
    if (!connected) {
      wrap.innerHTML = '<span class="blend-stem">Offline</span>';
      return;
    }
    const name = filename || 'Untitled.blend';
    const idx = name.lastIndexOf('.');
    if (idx > 0 && name.slice(idx).toLowerCase() === '.blend') {
      wrap.innerHTML = `<span class="blend-stem">${escapeHtml(name.slice(0, idx))}</span><span class="blend-ext">.blend</span>`;
    } else {
      wrap.innerHTML = `<span class="blend-stem">${escapeHtml(name)}</span>`;
    }
  }

  function formatLogs(lines) {
    return (lines || []).map(line => {
      const esc = escapeHtml(line);
      const m = esc.match(/^(\[\d{2}:\d{2}:\d{2}\])\s*(.*)$/);
      if (!m) return esc;
      const body = m[2];
      let cls = '';
      if (/error|failed|ERR_NGROK/i.test(body)) cls = 'log-line-err';
      else if (/warn|retry|exit/i.test(body)) cls = 'log-line-warn';
      else if (/active|connected|ready|live|enabled/i.test(body)) cls = 'log-line-ok';
      else if (/look\(|pick_object_at\(|execute_code/i.test(body)) cls = 'log-line-accent';
      return `<span class="log-line-ts">${m[1]}</span> <span class="${cls}">${body}</span>`;
    }).join('\n');
  }

  async function pollStatus() {
    if (!window.pywebview || !window.pywebview.api) return;
    const st = await window.pywebview.api.get_live_status();
    appState.running = !!st.running;

    // Header .blend chip
    renderBlendChip(st.blender_ok, st.blend_file);

    // Hero card & Power Button
    const hero = document.getElementById('heroCard');
    const isAllLive = !!(st.running && st.ngrok_ok && st.blender_ok);
    hero.classList.toggle('live', !!st.running);

    const hDot = document.getElementById('heroDot');
    const hEye = document.getElementById('heroEyebrow');
    const hHead = document.getElementById('heroHeadline');
    const hSub = document.getElementById('heroSub');
    if (st.running) {
      hDot.className = 'status-dot ' + (isAllLive ? 'live-pulse' : (st.ngrok_exited ? 'err' : 'warn'));
      hEye.textContent = isAllLive ? 'ONLINE · STREAMING' : (st.ngrok_exited ? 'TUNNEL ISSUE' : 'CONNECTING');
      hHead.textContent = isAllLive ? 'Bridge Live' : (st.ngrok_exited ? 'Check Doctor' : 'Starting Up');
      hSub.textContent = st.blender_ok
        ? `Serving ${st.blend_file || 'Untitled.blend'} over HTTPS`
        : 'Waiting for Blender socket on :' + st.blender_port;
    } else {
      hDot.className = 'status-dot ' + (st.blender_ok ? 'ok' : '');
      hEye.textContent = st.blender_ok ? 'BLENDER READY' : 'STANDBY · LOCAL';
      hHead.textContent = 'Bridge Offline';
      hSub.textContent = st.blender_ok
        ? 'Click Connect to publish your MCP endpoint'
        : 'Open Blender and click Connect to begin';
    }

    const btn = document.getElementById('toggleBtn');
    const lbl = document.getElementById('toggleLabel');
    btn.classList.toggle('live', !!st.running);
    lbl.textContent = st.running ? 'Stop' : 'Connect';

    // 3-Node Signal Pipeline
    const nB = document.getElementById('nodeBlender');
    nB.className = 'pipe-station ' + (st.blender_ok ? 'on' : 'warn');
    document.getElementById('stateBlender').textContent = st.blender_ok ? 'Ready' : 'Offline';

    const nC = document.getElementById('nodeCore');
    nC.className = 'pipe-station ' + (st.bridge_ok ? 'on' : '');
    document.getElementById('stateCore').textContent = st.bridge_ok ? 'Active' : 'Standby';

    const nH = document.getElementById('nodeHttps');
    nH.className = 'pipe-station ' + (st.ngrok_ok ? 'on' : (st.running ? 'warn' : ''));
    document.getElementById('stateHttps').textContent = st.ngrok_ok ? 'Live' : (st.ngrok_exited ? 'Error' : (st.running ? 'Linking' : 'Offline'));

    document.getElementById('rail1').classList.toggle('active', !!(st.blender_ok && st.bridge_ok));
    document.getElementById('rail2').classList.toggle('active', !!(st.bridge_ok && st.ngrok_ok));

    // Metrics
    document.getElementById('metricScene').textContent = st.blender_ok ? (st.active_scene || 'Scene') : '—';
    document.getElementById('metricTools').textContent = (st.tools_count || 13) + ' Tools';
    document.getElementById('metricCalls').textContent = String(st.call_count || 0);

    // Endpoint badge passive state
    const epBadge = document.getElementById('endpointBadge');
    if (epBadge && epBadge.textContent !== 'Verified' && epBadge.textContent !== 'Unreachable') {
      epBadge.className = 'pill-badge ' + (st.ngrok_ok ? 'ok' : '');
      epBadge.textContent = st.ngrok_ok ? 'HTTPS · Live' : 'HTTPS · Streamable';
    }

    // Dev Console
    const devPorts = document.getElementById('devPortsLabel');
    if (devPorts) devPorts.textContent = `Blender :${st.blender_port} · Core :${st.bridge_port}`;
    lastLogs = st.logs || [];
    const logBox = document.getElementById('logBox');
    if (logBox) {
      logBox.innerHTML = formatLogs(lastLogs);
      logBox.scrollTop = logBox.scrollHeight;
    }
  }

  function startPolling() {
    clearInterval(pollTimer);
    pollStatus();
    pollTimer = setInterval(pollStatus, 2000);
  }

  window.addEventListener('pywebviewready', async () => {
    appState = await window.pywebview.api.get_initial_state();
    const ver = appState.version || 'v2.0.0';
    const hdrVer = document.getElementById('hdrVer');
    if (hdrVer) hdrVer.textContent = ver.replace(/\.0$/, '');
    renderBlenderSummary(appState.blender_installs || []);
    if (appState.hub) renderHub(appState.hub);
    applyDevModeUI(!!(appState.config && appState.config.dev_mode));
    if (appState.config && appState.config.setup_complete && appState.config.domain) {
      updateDashFields(appState.config);
      switchTab('Deck');
      startPolling();
    } else {
      showSetupWizard();
      goWizardStep(1);
      startPolling();
    }
  });
</script>
</body>
</html>
"""
