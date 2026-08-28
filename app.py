import gradio as gr
import pandas as pd
import time
from RAG3 import AbsurdPaperGenerator
import os
os.environ.setdefault("XDG_CACHE_HOME", "/tmp/.cache")
os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import random
import sqlite3
import uuid
from datetime import datetime
import re

# =========================
# THEME OVERRIDES (only colors, no layout change)
# - Make all primary UI color #1D44A1
# - Replace light-blue chips with beige #F0F0E8
# =========================
THEME_CSS = """
/* =====================================================================
   B.L.A.H JOURNAL — "TATE MODERN PLAQUE x DECLASSIFIED ARCHIVE" THEME
   Visual brand book:
     - Parchment   #F8F4EB  (main surface / paper)
     - Klein Blue  #1D44A1  (primary tone / borders / text)
     - Coral Red   #F58D80  (accent / stamps / highlights)
   Design language: International Typographic Style (Swiss grid),
   brutalist hard edges, zero gradients, zero soft gray shadows,
   now scaled up to GRAND, immersive "physical archive" proportions.
   ===================================================================== */

/* ---- Webfonts: a grotesque for UI, a serif for editorial body ---- */
@import url('https://fonts.googleapis.com/css2?family=Archivo:wght@300;400;500;600;700;900&family=Spectral:ital,wght@0,300;0,400;1,300&family=Poiret+One&display=swap');
:root, .gradio-container {
  /* Locked palette tokens */
  --blah-parchment: #F8F4EB;
  --blah-parchment-2: #F0F0E8;
  --blah-blue: #1D44A1;
  --blah-coral: #F58D80;

  /* Shared "paper-stack" drop shadow + premium easing curve */
  --blah-lift: cubic-bezier(0.2, 0.8, 0.2, 1);
  --blah-stack-shadow: 4px 6px 0 rgba(29,68,161,0.10), 9px 13px 22px rgba(29,68,161,0.14);

  /* Remap Gradio's primary ramp entirely onto Klein Blue */
  --primary-50:  #F8F4EB;
  --primary-100: #E8EDF8;
  --primary-200: #A3B7E3;
  --primary-300: #476FC7;
  --primary-400: #1D44A1;
  --primary-500: #1D44A1;
  --primary-600: #173783;
  --primary-700: #112A65;

  /* Kill rounded radii globally at the token level */
  --radius-xs: 0px;
  --radius-sm: 0px;
  --radius-md: 0px;
  --radius-lg: 0px;
  --radius-xl: 0px;
  --radius-xxl: 0px;

  /* Surfaces */
  --body-background-fill: var(--blah-parchment) !important;
  --background-fill-primary: var(--blah-parchment) !important;
  --background-fill-secondary: var(--blah-parchment) !important;
  --block-background-fill: var(--blah-parchment) !important;

  /* Chip / label background: beige with blue ink */
  --block-label-background-fill: var(--blah-parchment-2);
  --block-label-text-color: var(--blah-blue);

  /* Buttons */
  --button-primary-background-fill: var(--blah-blue);
  --button-primary-text-color: #FFFFFF;
  --button-secondary-border-color: var(--blah-blue);
  --button-secondary-text-color: var(--blah-blue);

  /* Typography base */
  --font: 'Archivo', 'Helvetica Neue', Arial, sans-serif;
  --body-text-color: var(--blah-blue);
}

/* ---------------------------------------------------------------------
   KEYFRAMES — premium micro-animations
   --------------------------------------------------------------------- */

/* "stamp-in": violently stamped onto the paper — scale 1.5 -> 1 + fade */
@keyframes stamp-in {
  0%   { opacity: 0; transform: var(--stamp-rot, rotate(0deg)) scale(1.5); }
  60%  { opacity: 1; transform: var(--stamp-rot, rotate(0deg)) scale(0.92); }
  100% { opacity: 1; transform: var(--stamp-rot, rotate(0deg)) scale(1); }
}

/* gentle entrance for content panels so a tab switch feels editorial */
@keyframes archive-rise {
  0%   { opacity: 0; transform: translateY(10px); }
  100% { opacity: 1; transform: translateY(0); }
}

/* ---- Global canvas: warm parchment, never white ---- */
.gradio-container,
.gradio-container .gap,
.gradio-container .form,
gradio-app {
  background: var(--blah-parchment) !important;
  font-family: 'Archivo', 'Helvetica Neue', Arial, sans-serif !important;
  color: var(--blah-blue) !important;
}

/* Grand outer page gutter so the whole app reads like a website ---- */
.gradio-container {
  max-width: 1320px !important;
  margin: 0 auto !important;
  padding: 28px 40px 80px 40px !important;
}

/* ---- BRUTALIST RESET: eradicate every rounded corner, gradient,
        and soft gray shadow Gradio injects by default ---- */
.gradio-container *,
.gradio-container *::before,
.gradio-container *::after {
  border-radius: 0 !important;
  box-shadow: none !important;
  background-image: none !important;
  text-shadow: none !important;
}

/* Structural blocks become flat parchment panels */
.gradio-container .block,
.gradio-container .form,
.gradio-container .panel,
.gradio-container .gr-box,
.gradio-container .gr-panel {
  background: var(--blah-parchment) !important;
  border: none !important;
}

/* ---- Typography: Swiss grid. Uppercase, wide-tracked labels;
        ultra-thin editorial body. ---- */
.gradio-container label,
.gradio-container .block_label,
.gradio-container .label,
.gradio-container .wrap .label,
.gradio-container .block-label,
.gradio-container span[data-testid="block-info"] {
  background: var(--blah-parchment-2) !important;
  color: var(--blah-blue) !important;
  font-family: 'Archivo', sans-serif !important;
  font-weight: 600 !important;
  font-size: 0.7rem !important;
  text-transform: uppercase !important;
  letter-spacing: 2px !important;
  border: none !important;
}

.gradio-container p,
.gradio-container li {
  font-weight: 300 !important;
  line-height: 1.8 !important;
  letter-spacing: 0.2px !important;
}

/* Markdown headings rendered by Gradio */
.gradio-container h1,
.gradio-container h2,
.gradio-container h3 {
  color: var(--blah-blue) !important;
  font-family: 'Archivo', sans-serif !important;
  font-weight: 300 !important;
  letter-spacing: -0.5px !important;
}
.gradio-container h1 { font-size: 2.4rem !important; }
.gradio-container h3 {
  font-weight: 600 !important;
  text-transform: uppercase !important;
  letter-spacing: 1.5px !important;
  font-size: 0.95rem !important;
}

/* ---- INPUT FIELDS: minimalist rectangles, hard 1px Klein-Blue rule ---- */
.gradio-container textarea,
.gradio-container input[type="text"],
.gradio-container input[type="number"],
.gradio-container .gr-text-input,
.gradio-container .wrap input,
.gradio-container .secondary-wrap input {
  background: var(--blah-parchment) !important;
  color: var(--blah-blue) !important;
  border: 1px solid var(--blah-blue) !important;
  border-radius: 0 !important;
  font-family: 'Spectral', Georgia, serif !important;
  font-weight: 300 !important;
  letter-spacing: 0.3px !important;
  outline: none !important;
  padding: 14px 16px !important;
  transition: border-color 0.25s var(--blah-lift), background 0.25s var(--blah-lift) !important;
}
.gradio-container textarea:focus,
.gradio-container input:focus {
  border: 1px solid var(--blah-coral) !important;
  background: var(--blah-parchment-2) !important;
}
.gradio-container textarea::placeholder,
.gradio-container input::placeholder {
  color: rgba(29,68,161,0.4) !important;
  font-style: italic !important;
}

/* Dropdown surface */
.gradio-container .gr-dropdown,
.gradio-container .gr-dropdown *,
.gradio-container [data-testid="dropdown"] input {
  border-radius: 0 !important;
  background: var(--blah-parchment) !important;
  color: var(--blah-blue) !important;
}
.gradio-container [data-testid="dropdown"] {
  border: 1px solid var(--blah-blue) !important;
}
.gradio-container .options,
.gradio-container ul.options {
  border: 1px solid var(--blah-blue) !important;
  background: var(--blah-parchment) !important;
}
.gradio-container .options li.item:hover {
  background: var(--blah-coral) !important;
  color: var(--blah-parchment) !important;
}

/* ---------------------------------------------------------------------
   BUTTONS: physical archive folder tabs — asymmetrical cut top,
   with a premium lift + paper-stack shadow on hover.
   --------------------------------------------------------------------- */
.gradio-container button {
  border-radius: 20px 20px 0 0 !important;   /* folder-tab silhouette */
  font-family: 'Archivo', sans-serif !important;
  font-weight: 600 !important;
  text-transform: uppercase !important;
  letter-spacing: 2px !important;
  font-size: 0.82rem !important;
  padding: 14px 26px !important;
  border: 1px solid var(--blah-blue) !important;
  transition: transform 0.28s var(--blah-lift), box-shadow 0.28s var(--blah-lift), background 0.2s ease, color 0.2s ease !important;
}
.gradio-container button:hover {
  transform: translateY(-3px) !important;
  box-shadow: var(--blah-stack-shadow) !important;
}
.gradio-container button:active {
  transform: translateY(-1px) !important;
  box-shadow: 2px 3px 0 rgba(29,68,161,0.12) !important;
}

/* Primary buttons: solid Klein Blue ink */
.gradio-container button.primary,
.gradio-container button[variant="primary"] {
  background: var(--blah-blue) !important;
  color: var(--blah-parchment) !important;
  border: 1px solid var(--blah-blue) !important;
}
.gradio-container button.primary:hover {
  background: var(--blah-coral) !important;
  color: var(--blah-blue) !important;
  border: 1px solid var(--blah-blue) !important;
}

/* Secondary buttons: parchment with blue outline -> coral on hover */
.gradio-container button.secondary,
.gradio-container button[variant="secondary"] {
  background: var(--blah-parchment) !important;
  color: var(--blah-blue) !important;
  border: 1px solid var(--blah-blue) !important;
}
.gradio-container button.secondary:hover {
  background: var(--blah-coral) !important;
  color: var(--blah-blue) !important;
}

/* ---------------------------------------------------------------------
   GRAND FOLDER TABS — the hero navigation.
   Huge hit-areas, severe asymmetric cut corners, and a seamless
   "front of the stack" merge with the content panel below.
   --------------------------------------------------------------------- */

/* The tab rail sits ON TOP of the content panel's top border line */
.gradio-container .tabs > .tab-nav,
.gradio-container .tab-nav {
  position: relative !important;
  z-index: 5 !important;
  display: flex !important;
  align-items: flex-end !important;
  gap: 10px !important;
  border: none !important;
  border-bottom: 1px solid var(--blah-blue) !important;
  margin: 0 0 0 0 !important;
  padding-left: 8px !important;
  overflow: visible !important;
}

/* Each tab is a GRAND physical folder tab */
.gradio-container .tab-nav button {
  position: relative !important;
  border-radius: 25px 25px 0 0 !important;   /* severe asymmetric cut */
  border: 1px solid rgba(29,68,161,0.45) !important;
  border-bottom: 1px solid var(--blah-blue) !important;
  background: var(--blah-parchment-2) !important;
  color: rgba(29,68,161,0.55) !important;

  /* HUGE proportions */
  padding: 20px 45px !important;
  font-family: 'Archivo', sans-serif !important;
  font-size: 1.1rem !important;
  font-weight: 700 !important;
  letter-spacing: 3px !important;
  text-transform: uppercase !important;

  margin-bottom: 0 !important;
  transition: transform 0.28s var(--blah-lift), box-shadow 0.28s var(--blah-lift),
              background 0.2s ease, color 0.2s ease !important;
}

/* Inactive tab lifts slightly when hovered, like sliding a folder up */
.gradio-container .tab-nav button:hover {
  transform: translateY(-3px) !important;
  color: var(--blah-blue) !important;
  background: var(--blah-parchment) !important;
  box-shadow: var(--blah-stack-shadow) !important;
}

/* ACTIVE tab: solid blue top + side borders, but its BOTTOM border is
   parchment so it visually punches a hole through the rail line and
   merges with the content panel — "front of the stack". */
.gradio-container .tabs button[aria-selected="true"],
.gradio-container .tab-nav button.selected {
  z-index: 6 !important;
  color: var(--blah-blue) !important;
  background: var(--blah-parchment) !important;
  border-top: 1px solid var(--blah-blue) !important;
  border-left: 1px solid var(--blah-blue) !important;
  border-right: 1px solid var(--blah-blue) !important;
  border-bottom: 1px solid var(--blah-parchment) !important;  /* = page body color */
  margin-bottom: -1px !important;            /* seam: overlaps the rail line */
  box-shadow: 0 -4px 0 var(--blah-coral) inset !important;   /* coral spine accent */
}

/* ---------------------------------------------------------------------
   SPATIAL HIERARCHY — content panels breathe like an editorial spread.
   --------------------------------------------------------------------- */
.gradio-container .tabitem {
  border-left: 1px solid var(--blah-blue) !important;
  border-right: 1px solid var(--blah-blue) !important;
  border-bottom: 1px solid var(--blah-blue) !important;
  background: var(--blah-parchment) !important;
  padding: 55px 60px 65px 60px !important;   /* luxury magazine margins */
  margin-top: 0 !important;
  animation: archive-rise 0.45s var(--blah-lift) both !important;
}

/* ---------------------------------------------------------------------
   STAMP ANIMATION — coral elements slam onto the page on load.
   The page-load HTML stamps (LOG_ID, CONFIDENTIAL, etc.) carry their
   own rotation via the --stamp-rot variable so the keyframe preserves it.
   --------------------------------------------------------------------- */

/* LOG_ID stamp on archive plaques (coral outlined, tilted -4deg) */
.gradio-container span[style*="LOG_ID"],
.gradio-container [style*="rotate(-4deg)"][style*="F58D80"] {
  --stamp-rot: rotate(-4deg);
  animation: stamp-in 0.55s var(--blah-lift) both !important;
}

/* CONFIDENTIAL stamp on review receipts (tilted +6deg) */
.gradio-container [style*="rotate(6deg)"][style*="F58D80"] {
  --stamp-rot: rotate(6deg);
  animation: stamp-in 0.55s var(--blah-lift) both !important;
}

/* Boxed coral star-rating + any upright coral stamp badges */
.gradio-container [style*="border:1px solid #F58D80"],
.gradio-container [style*="border: 1px solid #F58D80"],
.gradio-container [style*="border:2px solid #F58D80"],
.gradio-container [style*="border: 2px solid #F58D80"] {
  --stamp-rot: rotate(0deg);
  animation: stamp-in 0.5s var(--blah-lift) both !important;
}

/* ---------------------------------------------------------------------
   ARCHIVE CARDS / PLAQUES — premium hover lift + paper-stack shadow.
   Targets the flat parchment plaques rendered inside gr.HTML.
   --------------------------------------------------------------------- */
.gradio-container [style*="background: #F8F4EB"][style*="border"] {
  transition: transform 0.32s var(--blah-lift), box-shadow 0.32s var(--blah-lift) !important;
}
.gradio-container [style*="background: #F8F4EB"][style*="border"]:hover {
  transform: translateY(-3px) !important;
  box-shadow: var(--blah-stack-shadow) !important;
}

/* ---- SLIDER: a measuring rule — coral fill, square blue handle ---- */
.gradio-container input[type="range"] {
  accent-color: var(--blah-coral) !important;
}
.gradio-container .gr-slider .head,
.gradio-container .slider_input_container input[type="number"] {
  border: 1px solid var(--blah-blue) !important;
}

/* ---- Plot frame: pin it inside an archive mount ---- */
.gradio-container .gr-plot,
.gradio-container [data-testid="plot"] {
  border: 1px solid var(--blah-blue) !important;
  background: var(--blah-parchment) !important;
  padding: 6px !important;
}

/* =====================================================================
   SPLASH SCREEN — "EDITORIAL BRUTALISM" (avant-garde zine)
   Pure uninterrupted parchment, massive negative space, sharp 1px Klein
   Blue rules, zero shadows, zero fills. Naked typographic hero, a wire
   ticker trapped between two rules, a giant centered manifesto poster,
   and three stark newspaper-column board cards.
   ===================================================================== */

/* ---- Entrance choreography: a quiet fade-up, no bounce ---- */
@keyframes blah-rise-in {
  0%   { opacity: 0; transform: translateY(24px); }
  100% { opacity: 1; transform: translateY(0); }
}
.gradio-container .blah-stagger {
  animation: blah-rise-in 0.8s cubic-bezier(0.2,0.8,0.2,1) both;
}
@media (prefers-reduced-motion: reduce) {
  .gradio-container .blah-stagger { animation: none !important; opacity: 1 !important; }
  .gradio-container .blah-ticker__track { animation: none !important; }
}

/* The splash itself is naked parchment — no panels, no shadows.
   We DON'T blanket every descendant here, because that was stripping the
   card's hover background. Target only the structural wrappers instead. */
.gradio-container #splash-screen,
.gradio-container #splash-screen > div,
.gradio-container #splash-screen .blah-hero,
.gradio-container #splash-screen .blah-manifesto,
.gradio-container #splash-screen .blah-board,
.gradio-container #splash-screen .blah-grid {
  background: transparent !important;
  box-shadow: none !important;
}

/* Shared coral kicker label (uppercase, wide-tracked, centered) */
.gradio-container .blah-kicker {
  color: var(--blah-coral) !important;
  font-family: 'Archivo', sans-serif !important;
  font-weight: 600 !important;
  font-size: clamp(0.62rem, 0.8vw, 0.8rem) !important;
  text-transform: uppercase !important;
  letter-spacing: 6px !important;
  text-align: center !important;
  margin: 0 0 30px 0 !important;
}

/* ---------------------------------------------------------------------
   0. NAKED TYPOGRAPHIC HERO — "B.L.A.H. Journal" at the very top.
   Massive, centered, naked on parchment. Letters in Poiret One; the dots
   swapped to a serif for a stark, square-dot punctuation contrast.
   --------------------------------------------------------------------- */
.gradio-container .blah-hero {
  text-align: center !important;
  padding: 4vh 2vw 0 2vw !important;
  margin: 0 !important;
}
.gradio-container .blah-hero__title {
  margin: 0 !important;
  font-family: 'Poiret One', cursive, sans-serif !important;
  font-weight: 400 !important;
  font-size: clamp(3rem, 9vw, 10rem) !important;   /* scales, never overflows */
  line-height: 0.95 !important;
  letter-spacing: 0.01em !important;
  text-transform: none !important;
  color: var(--blah-blue) !important;
  white-space: normal !important;                  /* allow wrap, no overflow */
  overflow-wrap: break-word !important;
}
/* The dots: stark serif square-dot look */
.gradio-container .blah-hero__dot {
  font-family: 'Raanana', 'Spectral', serif !important;
  font-weight: 700 !important;
  color: var(--blah-blue) !important;
  padding: 0 0.02em !important;
}
.gradio-container .blah-hero__word {
  font-family: 'Poiret One', cursive, sans-serif !important;
}

/* ---------------------------------------------------------------------
   1. TICKER — "the wire". Naked scrolling text on parchment, trapped
   tightly between two 1px Klein Blue rules. No background fill.
   --------------------------------------------------------------------- */
.gradio-container .blah-ticker {
  position: relative !important;
  width: 100vw !important;
  margin-left: calc(50% - 50vw) !important;   /* full-bleed past page gutter */
  overflow: hidden !important;
  background: transparent !important;          /* NAKED — no solid band */
  border-top: 1px solid var(--blah-blue) !important;
  border-bottom: 1px solid var(--blah-blue) !important;
  padding: 0.55em 0 !important;
  margin-top: 5vh !important;
  margin-bottom: 13vh !important;
}
/* Top-of-page variant: flush to the very top, acting as a top-border wire */
.gradio-container .blah-ticker--top {
  margin-top: calc(-28px) !important;          /* cancel the container's top padding */
  margin-bottom: 8vh !important;
}
.gradio-container .blah-ticker__track {
  display: inline-flex !important;
  white-space: nowrap !important;
  will-change: transform !important;
  animation: blah-ticker-scroll 38s linear infinite !important;
}
.gradio-container .blah-ticker__group {
  display: inline-flex !important;
  align-items: center !important;
}
.gradio-container .blah-ticker__group > span {
  color: var(--blah-blue) !important;          /* ink on parchment, not white */
  font-family: 'Archivo', sans-serif !important;
  font-weight: 700 !important;
  font-size: 0.95rem !important;
  text-transform: uppercase !important;
  letter-spacing: 2px !important;
  padding: 0 0.6em !important;
  line-height: 1.1 !important;
}
.gradio-container .blah-ticker__sep {
  color: var(--blah-coral) !important;
  padding: 0 0.35em !important;
}
@keyframes blah-ticker-scroll {
  0%   { transform: translateX(0); }
  100% { transform: translateX(-50%); }   /* one full group width */
}

/* ---------------------------------------------------------------------
   2. MANIFESTO — giant centered poster. Premium serif, huge and loud,
   massive vertical breathing room, coral-italic keyword emphasis.
   --------------------------------------------------------------------- */
.gradio-container .blah-manifesto {
  padding: 9vh 8vw 11vh 8vw !important;       /* massive breathing room */
  margin: 0 !important;
  text-align: center !important;
}
.gradio-container .blah-manifesto__title {
  margin: 0 auto !important;
  font-family: 'Spectral', Georgia, serif !important;
  font-weight: 400 !important;
  font-style: normal !important;
  font-size: 3.6vw !important;                /* huge, loud poster type */
  line-height: 1.28 !important;
  letter-spacing: -0.01em !important;
  text-transform: none !important;
  color: var(--blah-blue) !important;
  max-width: 16em !important;
}
.gradio-container .blah-manifesto__title .blah-line {
  display: block !important;
  color: var(--blah-blue) !important;
}
/* Keyword emphasis: Coral Red italics, same serif family */
.gradio-container .blah-manifesto__title em,
.gradio-container .blah-manifesto__title strong {
  font-family: 'Spectral', Georgia, serif !important;
  font-weight: 400 !important;
  font-style: italic !important;
  text-transform: none !important;
  letter-spacing: -0.01em !important;
  color: var(--blah-coral) !important;
}

/* A sharp full-bleed rule to separate manifesto from the board ---- */
.gradio-container .blah-rule {
  width: 100vw !important;
  margin-left: calc(50% - 50vw) !important;
  height: 0 !important;
  border: none !important;
  border-top: 1px solid var(--blah-blue) !important;
}

/* ---------------------------------------------------------------------
   3. EDITORIAL BOARD — stark newspaper columns / raw wireframes.
   Rigorous 3-column grid, sharp 0px corners, 1px blue borders, pure
   parchment, no fills, no shadows.
   --------------------------------------------------------------------- */
.gradio-container .blah-board {
  padding: 9vh 6vw 7vh 6vw !important;
  margin: 0 !important;
}
.gradio-container .blah-grid {
  display: grid !important;
  grid-template-columns: repeat(3, 1fr) !important;   /* strict, uniform */
  grid-auto-rows: 1fr !important;
  gap: 0 !important;                                   /* shared hairline seams */
  align-items: stretch !important;
  border-top: 1px solid var(--blah-blue) !important;
  border-left: 1px solid var(--blah-blue) !important;
}
/* Neutralise any legacy span/offset modifiers */
.gradio-container .blah-card--tall,
.gradio-container .blah-card--short,
.gradio-container .blah-card--wide {
  grid-column: auto !important;
  grid-row: auto !important;
  margin-top: 0 !important;
}

.gradio-container .blah-card {
  display: flex !important;
  flex-direction: column !important;
  height: 100% !important;
  background: var(--blah-parchment) !important;        /* pure parchment */
  border: none !important;
  border-right: 1px solid var(--blah-blue) !important; /* column seams */
  border-bottom: 1px solid var(--blah-blue) !important;
  border-radius: 0 !important;                         /* SHARP corners */
  overflow: visible !important;
  transition: background 0.18s ease, color 0.18s ease !important;
}

/* Tab becomes a stark wireframe index label, not a software pill ---- */
.gradio-container .blah-card__tab {
  background: transparent !important;
  color: var(--blah-blue) !important;
  font-family: 'Archivo', monospace !important;
  font-size: 0.62rem !important;
  font-weight: 700 !important;
  letter-spacing: 3px !important;
  text-transform: uppercase !important;
  padding: 16px 22px !important;
  border-radius: 0 !important;
  border-bottom: 1px solid var(--blah-blue) !important;
}
.gradio-container .blah-card__body { flex: 1 1 auto !important; padding: 28px 24px 36px 24px !important; }
.gradio-container .blah-card__title {
  color: var(--blah-blue) !important;
  font-family: 'Archivo', sans-serif !important;
  font-size: 1.15em !important;
  font-weight: 700 !important;
  text-transform: uppercase !important;
  letter-spacing: 0.5px !important;
  margin: 0 0 18px 0 !important;
  padding-bottom: 16px !important;
  border-bottom: 1px solid var(--blah-blue) !important;
}
.gradio-container .blah-card__title--xl { font-size: 1.15em !important; font-weight: 700 !important; }
.gradio-container .blah-card__text {
  color: var(--blah-blue) !important;
  font-family: 'Spectral', Georgia, serif !important;
  font-size: 1em !important;
  line-height: 1.7 !important;
  font-weight: 300 !important;
  margin: 0 !important;
}

/* =======================================================
   Hover fix: solid Klein Blue card + parchment text.
   Root cause of the persistent bug: the splash-wide transparent
   background reset (applied to every descendant) was overriding
   the card's hover background, so the blue never appeared and the
   pale text sat invisibly on parchment. Now the reset no longer hits
   the card, and we force the blue fill + parchment text below.
   ======================================================= */
.gradio-container .blah-card:hover,
.gradio-container .blah-card:hover .blah-card__tab,
.gradio-container .blah-card:hover .blah-card__body {
  background-color: #1D44A1 !important;   /* fill the whole card Klein Blue */
}

/* Force every descendant (title, text, tab, icons) to pure parchment.
   Setting both color AND -webkit-text-fill-color prevents the webkit
   invisibility bug; transparent child backgrounds let the blue show. */
.gradio-container .blah-card:hover,
.gradio-container .blah-card:hover * {
  color: #F8F4EB !important;
  -webkit-text-fill-color: #F8F4EB !important;
}
.gradio-container .blah-card:hover .blah-card__title,
.gradio-container .blah-card:hover .blah-card__text {
  background: transparent !important;     /* let the blue card show through */
}

/* Invert the hairline dividers to parchment as well */
.gradio-container .blah-card:hover .blah-card__tab,
.gradio-container .blah-card:hover .blah-card__title {
  border-bottom: 1px solid #F8F4EB !important;
}

/* Responsive: stack the columns; rescale the manifesto + ticker ---- */
@media (max-width: 860px) {
  .gradio-container .blah-grid { grid-template-columns: 1fr !important; grid-auto-rows: auto !important; }
  .gradio-container .blah-manifesto__title { font-size: 6.2vw !important; }
  .gradio-container .blah-ticker__group > span { font-size: 0.8rem !important; }
}

/* ---------------------------------------------------------------------
   4. ENTRY BUTTON — a stark full-width brutalist bar. Sharp corners,
   1px rule, no shadow; inverts to coral on hover.
   --------------------------------------------------------------------- */
.gradio-container #splash-cta-row {
  padding: 0 6vw 6vh 6vw !important;
  display: flex !important;
  animation: blah-rise-in 0.8s cubic-bezier(0.2,0.8,0.2,1) both;
  animation-delay: 0.3s;
}
/* Collapse the two flanking spacer columns so the CTA is a full-width block */
.gradio-container #splash-cta-row > .column:first-child,
.gradio-container #splash-cta-row > .column:last-child {
  flex: 0 0 0 !important;
  min-width: 0 !important;
  width: 0 !important;
  padding: 0 !important;
}
.gradio-container #splash-cta-row > .column:nth-child(2) { flex: 1 1 100% !important; }
.gradio-container #splash-cta-row button.primary {
  width: 100% !important;
  padding: 30px 40px !important;
  font-size: 1.2rem !important;
  font-weight: 700 !important;
  letter-spacing: 8px !important;
  text-transform: uppercase !important;
  border-radius: 0 !important;                 /* SHARP */
  background: var(--blah-parchment) !important;
  color: var(--blah-blue) !important;
  border: 1px solid var(--blah-blue) !important;
  box-shadow: none !important;
  transition: background 0.2s ease, color 0.2s ease !important;
}
.gradio-container #splash-cta-row button.primary:hover {
  background: var(--blah-coral) !important;
  color: var(--blah-blue) !important;
  box-shadow: none !important;
  transform: none !important;
}

"""

# =========================
# Generator
# =========================
generator = AbsurdPaperGenerator()

# =========================
# Review DB (SQLite, persistent)
# =========================
REVIEW_DB = "reviews.db"

def init_review_db():
    conn = sqlite3.connect(REVIEW_DB)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            paper_id TEXT NOT NULL,
            paper_title TEXT,
            domain TEXT,
            user_name TEXT,
            rating INTEGER,
            comment TEXT,
            created_at TEXT
        )
    """)
    conn.commit()
    conn.close()

init_review_db()

def add_review(paper_id: str, paper_title: str, domain: str, user_name: str, rating: int, comment: str):
    if not paper_id:
        return
    user_name = (user_name or "").strip()[:40] or "Anonymous"
    comment = (comment or "").strip()[:800] or "(No comment)"
    rating = int(rating)
    created_at = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")

    conn = sqlite3.connect(REVIEW_DB)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO reviews (paper_id, paper_title, domain, user_name, rating, comment, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (paper_id, paper_title, domain, user_name, rating, comment, created_at))
    conn.commit()
    conn.close()

def load_reviews(paper_id: str):
    if not paper_id:
        return []
    conn = sqlite3.connect(REVIEW_DB)
    cur = conn.cursor()
    cur.execute("""
        SELECT user_name, rating, comment, created_at
        FROM reviews
        WHERE paper_id = ?
        ORDER BY id DESC
        LIMIT 50
    """, (paper_id,))
    rows = cur.fetchall()
    conn.close()
    return [{"user_name": r[0], "rating": r[1], "comment": r[2], "created_at": r[3]} for r in rows]

def render_reviews_html(paper_id: str) -> str:
    reviews = load_reviews(paper_id)
    if not reviews:
        return """
        <div style="border: 1px dashed #1D44A1; padding: 22px 24px; background: #F8F4EB; position: relative;">
            <div style="position:absolute; top:14px; right:18px; color:#F58D80; font-family: 'Archivo', monospace; font-size:0.62rem; font-weight:600; text-transform:uppercase; letter-spacing:2px; border:1px solid #F58D80; padding:2px 8px;">
                AWAITING SUBMISSION
            </div>
            <p style="margin:0; color:#1D44A1; font-family:'Spectral', Georgia, serif; font-style:italic; font-weight:300; letter-spacing:0.3px;">
                The review dossier is empty. No referee has yet committed a verdict to the record.
            </p>
        </div>
        """

    cards = "<div style='display:flex; flex-direction:column; gap:22px;'>"
    for rv in reviews:
        stars = "★" * int(rv["rating"]) + "☆" * (5 - int(rv["rating"]))
        comment_html = rv["comment"].replace("\n", "<br>")
        # Confidential peer-review receipt: hard rectangle, perforated left
        # margin with "punch holes", coral CONFIDENTIAL stamp + star rating.
        cards += f"""
        <div style="border: 1px solid #1D44A1; padding: 0; background: #F8F4EB; position: relative; display:flex; overflow:hidden;">

            <!-- Perforated binder margin with punch holes -->
            <div style="flex:0 0 34px; border-right: 1px dashed #1D44A1; background:#F0F0E8; display:flex; flex-direction:column; align-items:center; justify-content:flex-start; gap:18px; padding:22px 0;">
                <span style="width:11px; height:11px; border:1px solid #1D44A1; border-radius:50%; background:#F8F4EB; display:block;"></span>
                <span style="width:11px; height:11px; border:1px solid #1D44A1; border-radius:50%; background:#F8F4EB; display:block;"></span>
                <span style="width:11px; height:11px; border:1px solid #1D44A1; border-radius:50%; background:#F8F4EB; display:block;"></span>
            </div>

            <!-- Receipt body -->
            <div style="flex:1; padding: 20px 24px;">

                <!-- Diagonal CONFIDENTIAL stamp -->
                <div style="position:absolute; top:18px; right:-4px; transform: rotate(6deg); border:2px solid #F58D80; color:#F58D80; font-family:'Archivo', monospace; font-weight:700; font-size:0.62rem; letter-spacing:3px; text-transform:uppercase; padding:4px 12px;">
                    CONFIDENTIAL
                </div>

                <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:12px; padding-right:120px;">
                    <div style="color:#1D44A1; font-family:'Archivo', monospace; font-size:0.72rem; font-weight:600; letter-spacing:2px; text-transform:uppercase;">
                        REFEREE // {rv["user_name"]}
                    </div>
                </div>

                <!-- Coral stamped star rating -->
                <div style="display:inline-block; color:#F58D80; font-size:1.15rem; letter-spacing:4px; border:1px solid #F58D80; padding:2px 10px; margin-bottom:14px;">
                    {stars}
                </div>

                <div style="color:#1D44A1; font-size:0.62rem; text-transform:uppercase; letter-spacing:2px; font-family:'Archivo', monospace; margin-bottom:14px; opacity:0.7;">
                    FILED // {rv["created_at"]}
                </div>

                <div style="color:#1D44A1; font-family:'Spectral', Georgia, serif; font-size:1rem; line-height:1.8; font-weight:300; border-top:1px dashed #1D44A1; padding-top:14px;">
                    {comment_html}
                </div>
            </div>
        </div>
        """
    cards += "</div>"
    return cards

def submit_review(paper_id, paper_title, domain, reviewer_name, rating, comment):
    if not paper_id:
        return "<p style='color:#1D44A1; font-style:italic;'>Generate a paper first.</p>"
    add_review(paper_id, paper_title, domain, reviewer_name, rating, comment)
    return render_reviews_html(paper_id)

# =========================
# Metrics (color #0644A7 -> #1D44A1)
# =========================
def generate_bs_metrics():
    jargon_density = round(random.uniform(95.0, 99.9), 1)
    validity = round(random.uniform(0.001, 0.05), 3)
    bs_index = random.randint(9000, 9999)

    score_html = f"""
    <div style="border-top: 1px solid #1D44A1; border-bottom: 1px solid #1D44A1; padding: 16px 0; margin-bottom: 20px;">
        <div style="color: #F58D80; font-size: 0.66rem; text-transform: uppercase; letter-spacing: 3px; margin-bottom: 16px; font-weight: 700; font-family:'Archivo', sans-serif;">
            ✦ B.L.A.H Journal Metrics
        </div>

        <div style="display: flex; justify-content: space-between; border-bottom: 1px dotted rgba(29,68,161,0.3); padding-bottom: 5px; margin-bottom: 8px;">
            <span style="color: #1D44A1; font-size: 0.75em; text-transform: uppercase; letter-spacing: 1px;">Jargon Density</span>
            <span style="color: #1D44A1; font-family: monospace; font-size: 0.85em;">{jargon_density}% <span style="color:#F58D80">[CRITICAL]</span></span>
        </div>

        <div style="display: flex; justify-content: space-between; border-bottom: 1px dotted rgba(29,68,161,0.3); padding-bottom: 5px; margin-bottom: 8px;">
            <span style="color: #1D44A1; font-size: 0.75em; text-transform: uppercase; letter-spacing: 1px;">Scientific Validity</span>
            <span style="color: #1D44A1; font-family: monospace; font-size: 0.85em;">{validity}% <span style="color:gray">[NEGLIGIBLE]</span></span>
        </div>

        <div style="display: flex; justify-content: space-between; padding-bottom: 5px;">
            <span style="color: #1D44A1; font-size: 0.75em; text-transform: uppercase; letter-spacing: 1px;">Total B.S. Index</span>
            <span style="color: #1D44A1; font-family: monospace; font-size: 0.85em;">{bs_index} / 10000</span>
        </div>
    </div>
    """
    return score_html

# =========================
# Plot (line color -> #1D44A1 to match)
# =========================
def create_fake_plot(user_input, domain):
    fig, ax = plt.subplots(figsize=(6, 4))
    x = np.linspace(0, 10, 100)

    curve_type = random.choice(['exponential', 'sigmoid', 'oscillation'])

    if curve_type == 'exponential':
        y = np.exp(x * random.uniform(0.1, 0.5)) + np.random.normal(0, 0.5, 100)
        y_label = "Cumulative Entropy (milli-traumas)"
    elif curve_type == 'sigmoid':
        y = 1 / (1 + np.exp(-x + 5)) + np.random.normal(0, 0.05, 100)
        y_label = "Cognitive Dissonance Ratio"
    else:
        y = np.sin(x * random.uniform(1, 3)) * np.exp(x * 0.2) + np.random.normal(0, 0.2, 100)
        y_label = "Quantum Fluctuation (q-units)"

    ax.plot(x, y, color='#1D44A1', linewidth=2)

    short_input = user_input[:15] + "..." if len(user_input) > 15 else user_input
    ax.set_title(f"Empirical Data on: {short_input}", fontsize=11, fontweight='bold')

    ax.set_xlabel("Time (Temporal Cycles)", fontsize=10)
    ax.set_ylabel(y_label, fontsize=10)
    ax.grid(True, linestyle='--', alpha=0.6)

    plt.tight_layout()
    return fig

# =========================
# Public Archives (keep your original, only color swap)
# =========================
CSV_FILE = "published_papers.csv"

def publish_paper(title, abstract, metrics):
    if not title or not title.strip() or "解析失败" in title or "Parse failed" in title:
        return "[ERROR] No valid academic anomaly detected. Generate a paper first."

    if not os.path.exists(CSV_FILE):
        df = pd.DataFrame(columns=["Title", "Abstract", "Metrics", "Timestamp"])
        df.to_csv(CSV_FILE, index=False)

    df_exist = pd.read_csv(CSV_FILE)
    if not df_exist.empty and title in df_exist["Title"].values:
        return "[NOTICE] This anomaly has already been logged in the public records."

    new_row = {
        "Title": title,
        "Abstract": abstract,
        "Metrics": metrics,
        "Timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    }
    df_new = pd.DataFrame([new_row])
    df_new.to_csv(CSV_FILE, mode='a', header=False, index=False)

    return "[SUCCESS] Paper successfully indexed. It is now open for public scrutiny."

def load_public_archives():
    empty_html = "<div style='border:1px dashed #1D44A1; background:#F8F4EB; padding:48px; text-align:center;'><p style=\"color:#1D44A1; font-family:'Spectral', Georgia, serif; font-style:italic; font-weight:300; letter-spacing:0.3px; margin:0;\">The archive is pristine. No anomaly has yet been committed to the public record.</p></div>"

    if not os.path.exists(CSV_FILE):
        return empty_html

    # Read defensively: a malformed / half-written CSV must not crash the page.
    try:
        df = pd.read_csv(CSV_FILE)
    except Exception as e:
        print(f"[ARCHIVE] Could not read {CSV_FILE}: {e}")
        return empty_html

    if df.empty:
        return empty_html

    # Make sure every expected column exists, even if the CSV is old / mislabelled.
    for col in ["Title", "Abstract", "Metrics", "Timestamp"]:
        if col not in df.columns:
            df[col] = ""

    def safe(value):
        # Convert NaN / None to empty string so f-strings never print "nan".
        if value is None:
            return ""
        if isinstance(value, float) and pd.isna(value):
            return ""
        try:
            if pd.isna(value):
                return ""
        except (TypeError, ValueError):
            pass
        return str(value)

    html_content = "<div style='display: flex; flex-direction: column; gap: 42px; padding: 10px 5%;'>"
    for idx, row in df.iloc[::-1].iterrows():
        title = safe(row.get("Title"))
        abstract = safe(row.get("Abstract"))
        metrics = safe(row.get("Metrics"))
        timestamp = safe(row.get("Timestamp"))

        # Skip a fully blank row instead of rendering an empty card.
        if not title and not abstract:
            continue

        html_content += f"""
        <div style="border: 1px solid #1D44A1; padding: 34px 36px; background: #F8F4EB; position: relative;">

            <!-- LOG_ID rendered as a tilted coral ink stamp -->
            <span style="position: absolute; top: 22px; right: 26px; transform: rotate(-4deg); color: #F58D80; font-family: 'Archivo', monospace; font-size: 0.8rem; font-weight: 700; letter-spacing: 2px; border: 2px solid #F58D80; padding: 5px 12px; text-transform: uppercase;">
                LOG_ID // #{idx+101:03d}
            </span>

            <p style="color: #F58D80; font-size: 0.62rem; text-transform: uppercase; letter-spacing: 3px; margin: 0 0 6px 0; font-weight: 600; font-family:'Archivo', sans-serif;">
                Peer-Reviewed Anomaly
            </p>
            <h3 style="color: #1D44A1; font-size: 1.7em; font-weight: 300; margin-bottom: 6px; margin-top: 0; letter-spacing:-0.5px; padding-right: 140px;">
                <span style="color:#F58D80;">■</span> {title}
            </h3>
            <p style="color: #1D44A1; opacity:0.7; font-size: 0.66rem; text-transform: uppercase; letter-spacing: 2px; margin-bottom: 22px; font-family:'Archivo', monospace;">
                Indexed Temporal Node: {timestamp}
            </p>

            {metrics}

            <div style="color: #1D44A1; font-family:'Spectral', Georgia, serif; font-size: 1.02em; line-height: 1.8; font-weight: 300; margin-top: 22px; border-top: 1px dashed #1D44A1; padding-top: 18px;">
                {abstract}
            </div>
        </div>
        """
    html_content += "</div>"
    return html_content


# =========================
# Generate (keep your plaque design, only color swap + paper_id + review html)
# =========================
def generate_for_web(user_input, domain_choice):
    if not user_input.strip():
        return " **Error:** Please enter a life seed first!", "", None, "", "", "", "", "", ""

    print(f"[Space Execution] Generating paper for: '{user_input}' in {domain_choice}...")

    title, abstract = generator.generate(user_input, domain_choice)

    if not title or not abstract:
        return "**Generation failed.** Please check your Hugging Face Space Secret `HF_TOKEN` and selected `HF_MODEL`.", "", None, "", "", "", "", "", ""

    clean_title = title
    safe_abstract = abstract

    if "解析失败" in clean_title:
        raw_text = abstract.replace("Here is the rewritten draft:", "").replace("Here is the rewritten paper:", "").strip()
        match = re.search(r'\*\*(.*?)\*\*', raw_text)
        if match:
            clean_title = match.group(1)
            safe_abstract = raw_text.replace(match.group(0), "").strip()
        else:
            clean_title = "Phenomenological Analysis of the Event"
            safe_abstract = raw_text
    else:
        clean_title = clean_title.replace("Here is the rewritten paper:", "").replace("Here is the rewritten draft:", "").strip()
        if clean_title.upper().startswith("TITLE:"):
            clean_title = clean_title[6:].strip()

    clean_title = clean_title.replace("**", "").strip('"').strip("'").strip()
    safe_abstract = safe_abstract.replace("Here is the rewritten draft:", "").replace("Here is the rewritten paper:", "").strip()
    safe_abstract = safe_abstract.replace("**", "")

    safe_abstract = safe_abstract.replace("\n\n", "<br><br>").replace("\n", "<br><br>")

    while safe_abstract.startswith("<br>"):
        safe_abstract = safe_abstract[4:].strip()

    first_letter = safe_abstract[0] if len(safe_abstract) > 0 else " "
    rest_abstract = safe_abstract[1:] if len(safe_abstract) > 1 else ""

    plaque_html = f"""
    <div style="border-left: 8px solid #1D44A1; border-top: 1px solid #1D44A1; border-right: 1px solid #1D44A1; border-bottom: 1px solid #1D44A1; padding: 26px 34px; background: #F8F4EB; margin-bottom: 20px;">

        <p style="color:#F58D80; font-family:'Archivo', sans-serif; font-size:0.62rem; text-transform:uppercase; letter-spacing:3px; font-weight:600; margin:0 0 10px 0;">
            Exhibit // Manuscript of Record
        </p>

        <h1 style="color: #1D44A1; font-size: 2.3em; font-weight: 300; line-height: 1.15; letter-spacing: -0.5px; margin-top: 0;">
            <span style="font-size: 0.55em; vertical-align: middle; color: #F58D80;">■</span> {clean_title}
        </h1>

        <div style="border-top: 1px solid #1D44A1; border-bottom: 1px solid #1D44A1; padding: 12px 0; margin: 22px 0;">
            <span style="color: #1D44A1; font-family:'Archivo', sans-serif; font-size: 0.66rem; text-transform: uppercase; letter-spacing: 2px;">
                <strong>Journal:</strong> B.L.A.H Journal &nbsp;&nbsp;|&nbsp;&nbsp; <strong>Domain:</strong> {domain_choice}
            </span><br>
            <span style="color: #1D44A1; font-family:'Archivo', sans-serif; font-size: 0.66rem; text-transform: uppercase; letter-spacing: 2px;">
                <strong>Workflow Status:</strong> <span style="color: #F58D80;">Consensus Reached via 3-Agent Loop</span>
            </span>
        </div>

        <div style="color: #1D44A1; font-family:'Spectral', Georgia, serif; font-size: 1.08em; line-height: 1.85; font-weight: 300;">
            <span style="color: #F58D80; font-family:'Archivo', sans-serif; font-size: 3.4em; float: left; margin-top: -10px; margin-right: 14px; line-height: 0.8; font-weight: 700;">{first_letter}</span>{rest_abstract}
        </div>

        <div style="margin-top: 35px; font-family:'Archivo', monospace; font-size: 0.7rem; color: #F58D80; border-top: 1px dashed #1D44A1; padding-top: 16px; letter-spacing: 0.5px; line-height:1.9;">
            > SYS.LOG // Agent Researcher injected original anomaly genome.<br>
            > SYS.LOG // Agent Reviewer evaluated structural risk & generated hostile critique.<br>
            > SYS.LOG // Agent Editor-in-Chief overruled rejection, forced max jargon density.
        </div>

    </div>
    """

    bs_scores = generate_bs_metrics()
    fake_plot = create_fake_plot(user_input, domain_choice)

    paper_id = str(uuid.uuid4())
    reviews_html = render_reviews_html(paper_id)

    return plaque_html, bs_scores, fake_plot, clean_title, safe_abstract, bs_scores, paper_id, domain_choice, reviews_html

def open_archive():
    time.sleep(1.5)
    return gr.update(visible=False), gr.update(visible=True)

def return_home():
    return gr.update(visible=True), gr.update(visible=False)

# =========================
# UI (keep your layout; remove Chinese; add review)
# =========================
with gr.Blocks(title="B.L.A.H Journal Demo") as demo:
    current_title = gr.State("")
    current_abstract = gr.State("")
    current_metrics = gr.State("")
    current_paper_id = gr.State("")
    current_domain = gr.State("")

    # Splash screen (unchanged layout)
    with gr.Column(visible=True, elem_id="splash-screen") as splash_screen:
        # THE WIRE — scrolling ticker at the absolute top, acting as a top-border wire.
        gr.HTML("""
        <div class="blah-ticker blah-ticker--top">
            <div class="blah-ticker__track">
                <span class="blah-ticker__group">
                    <span>LATEST: B.L.A.H. Impact Factor Reaches 9000+</span><span class="blah-ticker__sep">✦</span>
                    <span>BREAKING: Reviewer #2 hospitalized for severe cognitive dissonance after reading "I ate a banana"</span><span class="blah-ticker__sep">✦</span>
                    <span>CALL FOR PAPERS: The Phenomenology of Stubbed Toes</span><span class="blah-ticker__sep">✦</span>
                </span>
                <span class="blah-ticker__group" aria-hidden="true">
                    <span>LATEST: B.L.A.H. Impact Factor Reaches 9000+</span><span class="blah-ticker__sep">✦</span>
                    <span>BREAKING: Reviewer #2 hospitalized for severe cognitive dissonance after reading "I ate a banana"</span><span class="blah-ticker__sep">✦</span>
                    <span>CALL FOR PAPERS: The Phenomenology of Stubbed Toes</span><span class="blah-ticker__sep">✦</span>
                </span>
            </div>
        </div>
        """)
        # NAKED TYPOGRAPHIC HERO — massive centered title, naked on parchment.
        gr.HTML("""
        <div class="blah-hero blah-stagger" style="--d:0.02s;">
            <h1 class="blah-hero__title">
                <span class="blah-hero__word">B</span><span class="blah-hero__dot">.</span><span class="blah-hero__word">L</span><span class="blah-hero__dot">.</span><span class="blah-hero__word">A</span><span class="blah-hero__dot">.</span><span class="blah-hero__word">H</span><span class="blah-hero__dot">.</span> <span class="blah-hero__word">Journal</span>
            </h1>
        </div>
        """)
        gr.HTML("""
        <div class="blah-manifesto">
            <p class="blah-kicker blah-stagger" style="--d:0.05s;">our manifesto</p>
            <h1 class="blah-manifesto__title">
                <span class="blah-stagger blah-line" style="--d:0.15s;">We reject the <em>hierarchy of significance</em>.</span>
                <span class="blah-stagger blah-line" style="--d:0.30s;">A dropped toothbrush is a <em>gravitational anomaly</em>.</span>
                <span class="blah-stagger blah-line" style="--d:0.45s;">We transform the mundane into the <em>monumental</em>.</span>
            </h1>
        </div>
        """)
        gr.HTML('<hr class="blah-rule">')
        gr.HTML("""
        <div class="blah-board">
            <p class="blah-kicker blah-stagger" style="--d:0.55s;">meet the editorial board</p>
            <div class="blah-grid">

                <!-- Uniform dossier folder 1 -->
                <article class="blah-card blah-stagger" style="--d:0.65s;">
                    <div class="blah-card__tab">FILE // E-01</div>
                    <div class="blah-card__body">
                        <h3 class="blah-card__title">meet the researcher</h3>
                        <p class="blah-card__text">Operates on a multi-billion dollar virtual budget. Specializes in deploying particle accelerators to analyze spilled coffee.</p>
                    </div>
                </article>

                <!-- Uniform dossier folder 2 -->
                <article class="blah-card blah-stagger" style="--d:0.78s;">
                    <div class="blah-card__tab">FILE // E-02</div>
                    <div class="blah-card__body">
                        <h3 class="blah-card__title">meet reviewer </h3>
                        <p class="blah-card__text">The infamous OpenReview assassin. Exists solely to find logical fallacies in jokes and demand mathematical proofs for suffering.</p>
                    </div>
                </article>

                <!-- Uniform dossier folder 3 -->
                <article class="blah-card blah-stagger" style="--d:0.91s;">
                    <div class="blah-card__tab">FILE // E-03</div>
                    <div class="blah-card__body">
                        <h3 class="blah-card__title">meet the editor</h3>
                        <p class="blah-card__text">The ultimate academic dictator. Overrules all rejections to maximize jargon density. Believes clear sentences are scientifically invalid.</p>
                    </div>
                </article>

            </div>
        </div>
        """)
        with gr.Row(elem_id="splash-cta-row"):
            gr.Column(scale=1)
            enter_btn = gr.Button("ACCESS THE ARCHIVES", variant="primary", scale=1)
            gr.Column(scale=1)

    # Main app (unchanged structure)
    with gr.Column(visible=False) as main_app:
        with gr.Row():
            back_btn = gr.Button("← BACK TO INDEX", size="sm", min_width=150)
            gr.HTML("<div style='text-align: right; color: #1D44A1; font-family: \"Archivo\", monospace; font-weight:600; font-size: 0.7rem; text-transform:uppercase; letter-spacing:2px; padding-top: 14px;'>B.L.A.H. SECURE TERMINAL v1.1</div>")

        with gr.Tabs() as tabs:

            #  Removed Chinese from tab label
            with gr.Tab("RESEARCH TERMINAL", id=0):
                gr.Markdown("# B.L.A.H Journal: Absurd Paper Generator")

                with gr.Row():
                    with gr.Column(scale=1):
                        gr.Markdown("### Step 1: Input Your Life Seed")
                        user_input = gr.Textbox(
                            label="Life Seed", placeholder="My toothbrush fell into the toilet...", lines=3
                        )
                        domain_choice = gr.Dropdown(
                            choices=["Applied Physics", "Behavioral Economics", "Medical Science", "Computer Science", "Sociology"],
                            label="Target Academic Domain", value="Applied Physics"
                        )
                        submit_btn = gr.Button("Generate Academic Paper", variant="primary")

                        gr.Markdown("<br>")
                        publish_btn = gr.Button("PUBLISH TO PUBLIC ARCHIVES", variant="secondary")
                        publish_status = gr.Markdown("*Awaiting generation...*")

                    with gr.Column(scale=2):
                        gr.Markdown("### Step 2: Academic Output")
                        with gr.Row():
                            with gr.Column():
                                score_display = gr.HTML("<em style='color:gray'>Metrics pending...</em>")
                            with gr.Column():
                                plot_display = gr.Plot(label="Empirical Data")

                        output_display = gr.HTML("<em style='color:gray'>Awaiting generation...</em>")

                #  Review section (same design palette)
                gr.HTML("""
                <div style="padding: 0 2%; margin-top: 10px;">
                    <div style="border-top: 1px solid #1D44A1; margin: 30px 0 22px 0;"></div>
                    <p style="color:#F58D80; font-family:'Archivo', sans-serif; font-size:0.62rem; font-weight:600; text-transform:uppercase; letter-spacing:3px; margin:0 0 6px 0;">Confidential Dossier</p>
                    <h3 style="color:#1D44A1; font-family:'Archivo', sans-serif; font-weight:300; letter-spacing: -0.3px; text-transform: none; font-size:1.6em; margin: 0;">
                        Peer Review Comments
                    </h3>
                </div>
                """)

                with gr.Row():
                    reviewer_name = gr.Textbox(label="Your Name", placeholder="Anonymous", lines=1)
                    rating = gr.Slider(1, 5, value=5, step=1, label="Rating (1–5)")

                review_comment = gr.Textbox(label="Review Comment", placeholder="Write your review here...", lines=4)
                review_btn = gr.Button("SUBMIT REVIEW", variant="secondary")

                reviews_view = gr.HTML("<em style='color:gray'>Generate a paper to open a review thread...</em>")

            #  Removed Chinese from tab label
            with gr.Tab("PUBLIC ARCHIVES", id=1) as archive_tab:
                gr.Markdown("# B.L.A.H. Public Repository")
                gr.Markdown("Chronological ledger of peer-reviewed human everyday anomalies.")

                archive_viewer = gr.HTML()
                #  Removed Chinese from refresh label
                refresh_btn = gr.Button("REFRESH LEDGER")

    # navigation
    enter_btn.click(fn=open_archive, inputs=[], outputs=[splash_screen, main_app])
    back_btn.click(fn=return_home, inputs=[], outputs=[splash_screen, main_app])

    # generation (now also sets paper_id + domain + reviews)
    submit_btn.click(
        fn=generate_for_web,
        inputs=[user_input, domain_choice],
        outputs=[
            output_display,
            score_display,
            plot_display,
            current_title,
            current_abstract,
            current_metrics,
            current_paper_id,
            current_domain,
            reviews_view
        ]
    )

    # publish (unchanged)
    publish_btn.click(
        fn=publish_paper,
        inputs=[current_title, current_abstract, current_metrics],
        outputs=[publish_status]
    )

    # archive (unchanged behavior)
    archive_tab.select(fn=load_public_archives, inputs=[], outputs=[archive_viewer])
    refresh_btn.click(fn=load_public_archives, inputs=[], outputs=[archive_viewer])

    # review submit (uses stored paper_id/title/domain)
    review_btn.click(
        fn=submit_review,
        inputs=[current_paper_id, current_title, current_domain, reviewer_name, rating, review_comment],
        outputs=[reviews_view]
    )

if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", 7860)),
    )
