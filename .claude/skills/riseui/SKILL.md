---
name: riseui
description: Design system and interaction rules for the RISE dashboard UI (Streamlit). Use when adding or changing any RISE screen, meter, matrix, drill-down, colour, button or layout so the look and navigation stay consistent.
---

# RiseUI - design rules for the RISE dashboard

Implementation lives in `app.py` (Streamlit + Plotly). Light, professional, Smartsheet-style layout: navy side rail, white cards, one blue accent, RAG colours used only for status.

## Tokens
- RAG (status only, never decoration): Green #1e9e5a, Amber #f2a900, Red #e03e3e, No data #9aa5b1. Soft fills: #e3f5ea, #fdf3d8, #fce4e4. Text on Amber is dark (#3b2a00); on Green/Red white.
- Bands: Green >= 90, Amber 70-90, Red < 70 (`schema.GREEN_MIN/AMBER_MIN`). Risk meter bands: <15 green, 15-35 amber, >=35 red.
- Accent blue #0b6bcb (primary buttons, active nav). Navy #0f1f3d (sidebar), ink #14213d, muted #5b6b7f, page background #f5f7fa, card border #e3e8ef, radius 8-12px, Segoe UI.
- Severity chips: Critical #b42323, High #e03e3e, Medium #f2a900. Fix-type chip colours in `FIXC`; Short term teal #0f8f8f, Long term purple #6b4fbb.

## Screens and drill-down (one path, four levels)
1. **Portfolio matrix**: one row per project, columns Health, Project, Development, Quality, Resource, Communication, Next-sprint risk, Issues. No KPI tiles on top. Every coloured cell is a button: project name or health -> Project; dimension score -> Dimension. Bottom: "Needs attention now" (Critical issues, each opens its metric) and validator status. A project that failed validation shows "Information missing" instead of scores.
2. **Project**: health and risk gauges, summary, validator banner, dimension table (name and rating are buttons), then every metric grouped by dimension.
3. **Dimension**: metric list, then issue cards: reasons, trend with threshold lines, fixes (fix type chip + Short/Long term chip, owner, effort, expected health gain), evidence expander.
4. **Metric**: why it is Green/Amber/Red (Green gets supporting reasons: vs target, streak, trend, headroom, weight), trend chart, fixes (or "Keep it Green"), where the number comes from, underlying records, related documents.
Every level has a breadcrumb and back buttons. Green must be as clickable as Red.

## Components
- Gauge: Plotly Indicator, steps at 70 and 90, axis ticks 0/70/90/100 (`health_gauge`). Risk gauge ticks 0/15/35/100.
- Coloured clickable cell: `score_button(label, key, rag, page, pid, dim, mid)`; `paint()` adds `.st-key-<key> button {...}` CSS (Streamlit >= 1.39 gives each keyed widget that class); `flush_css()` emits all rules once at the end of the run. Keys: letters, digits, underscore only.
- Rows of metrics: `metric_rows(ms, pid, ctx)`; ctx makes keys unique per page.
- Chips via `chip()`, `rag_chip()`; score bars via `bar()`; cards via `st.container(border=True)`.
- Navigation state: `st.session_state` keys `page`, `pid`, `dim`, `mid`; change it only with `go_to(page, pid, dim, mid)` in `on_click` callbacks (no `st.rerun` loops).
- **Refresh data** button: fixed top right (`.st-key-refresh_btn`, z-index above Streamlit's header, right of nothing else), blue primary, runs `rise.refresh.refresh()`, shows spinner, then a success/warning banner. Sidebar footer shows "Data as of" and project count.

## Rules
- Plain language, no jargon in labels: "Information missing", "Why this is Green", "Keep it Green".
- Fixes are always labelled indicative and carry a fix type and Short/Long term.
- Never show a number without its unit; "n/a" or "No data" instead of zeros for missing data.
- Colour is never the only signal: pair it with a word or number (e.g. "Green · 96").
- Keep layout wide (max 1400px); phone-width is not a goal for the analyst screens.
- No emojis in the UI; the only symbols are the chevron ›, ‹ and the refresh glyph.

## Testing a UI change
Run `streamlit run app.py --server.port 8600 --server.headless true` in the background, drive it with Playwright (click project name, a Green metric, Refresh), check `[data-testid=stException]` count is 0, and look at a screenshot. Do not `pkill -f streamlit` in the same shell command as other work. Streamlit keeps scroll position between pages; that is expected.
