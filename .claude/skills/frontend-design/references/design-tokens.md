# Design tokens and component patterns

## Contents
1. Token block (defaults: dark slate sidebar, compact density)
2. Theme variants (light sidebar, tinted sidebar)
3. Density variants (comfortable)
4. Base styles
5. Patterns: page header, card, KPI tile, table, badge, button, input/select, states, focus ring
6. Mapping existing styles onto tokens

Put the token block once, at the top of the global stylesheet: the non-scoped `<style>` in `App.vue`, or `src/style.css` / `src/assets/main.css`, whichever the project uses. If the project already has CSS variables, keep its names and add whatever is missing. Two token systems side by side is worse than one imperfect one.

---

## 1. Token block

```css
:root {
  /* Spacing: 4px scale. Use only these values for padding, margin and gap. */
  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-5: 20px;
  --space-6: 24px;
  --space-8: 32px;
  --space-10: 40px;
  --space-12: 48px;

  /* Radius */
  --radius-sm: 6px;     /* badges, inputs, small buttons */
  --radius-md: 10px;    /* cards, dropdowns */
  --radius-lg: 14px;    /* modals, large panels */
  --radius-full: 999px; /* pills, avatars */

  /* Elevation: prefer border + shadow-sm; reserve shadow-lg for overlays */
  --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.05);
  --shadow-md: 0 4px 12px -2px rgba(15, 23, 42, 0.08), 0 2px 4px -2px rgba(15, 23, 42, 0.05);
  --shadow-lg: 0 24px 48px -12px rgba(15, 23, 42, 0.28);

  /* Typography */
  --font-sans: "Inter", ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto,
               "Helvetica Neue", Arial, "Noto Sans", "Noto Sans JP", sans-serif;
  --font-mono: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  --text-xs: 12px;   /* labels, table headers, badges */
  --text-sm: 13px;   /* secondary text, table cells in compact mode */
  --text-base: 14px; /* body */
  --text-md: 16px;   /* card titles */
  --text-lg: 20px;   /* page titles (compact) */
  --text-xl: 24px;   /* KPI values */
  --text-2xl: 30px;  /* hero numbers, used sparingly */
  --leading-tight: 1.25;
  --leading-normal: 1.5;

  /* Neutrals (slate) */
  --color-bg: #f8fafc;
  --color-surface: #ffffff;
  --color-surface-muted: #f1f5f9;
  --color-border: #e2e8f0;
  --color-border-strong: #cbd5e1;
  --color-text: #0f172a;
  --color-text-muted: #64748b;
  --color-text-subtle: #94a3b8;

  /* Accent: interactive elements only (links, primary buttons, active nav, focus) */
  --color-accent: #2563eb;
  --color-accent-hover: #1d4ed8;
  --color-accent-soft: #eff6ff;

  /* Status: status meaning only, never decoration */
  --color-success: #16a34a;  --color-success-soft: #f0fdf4;  --color-success-text: #15803d;
  --color-warning: #d97706;  --color-warning-soft: #fffbeb;  --color-warning-text: #b45309;
  --color-danger:  #dc2626;  --color-danger-soft:  #fef2f2;  --color-danger-text:  #b91c1c;
  --color-info:    #2563eb;  --color-info-soft:    #eff6ff;  --color-info-text:    #1d4ed8;

  /* Sidebar: dark slate (default theme) */
  --sidebar-bg: #0f172a;
  --sidebar-border: #1e293b;
  --sidebar-text: #cbd5e1;
  --sidebar-text-muted: #64748b;
  --sidebar-hover-bg: #1e293b;
  --sidebar-active-bg: rgba(59, 130, 246, 0.16);
  --sidebar-active-text: #ffffff;
  --sidebar-indicator: #3b82f6;
  --sidebar-w-expanded: 240px;
  --sidebar-w-collapsed: 68px;
  --topbar-h: 56px;

  /* Density: compact (default) */
  --page-padding: var(--space-6);
  --card-padding: var(--space-4);
  --grid-gap: var(--space-3);
  --section-gap: var(--space-6);
  --table-row-h: 40px;
  --table-cell-px: var(--space-3);
  --control-h: 32px;

  /* Motion */
  --dur: 200ms;
  --ease: cubic-bezier(0.2, 0.8, 0.2, 1);

  /* Z-index ladder: keep overlays above the navigation */
  --z-topbar: 30;
  --z-sidebar: 40;
  --z-backdrop: 45;
  --z-drawer: 50;
  --z-dropdown: 60;
  --z-modal: 100;
  --z-toast: 120;
}

@media (prefers-reduced-motion: reduce) {
  :root { --dur: 0ms; }
}
```

## 2. Theme variants

Override only the sidebar variables, and keep everything else the same.

**Light sidebar** (Notion/Stripe feel):
```css
:root {
  --sidebar-bg: #ffffff;
  --sidebar-border: #e2e8f0;
  --sidebar-text: #334155;
  --sidebar-text-muted: #94a3b8;
  --sidebar-hover-bg: #f1f5f9;
  --sidebar-active-bg: #eff6ff;
  --sidebar-active-text: #1d4ed8;
  --sidebar-indicator: #2563eb;
}
```

**Tinted brand sidebar**: pick the brand's darkest shade for `--sidebar-bg`, a 10%-lighter version of it for hover, and white text. Check that muted text still has 4.5:1 contrast against the background.

## 3. Density variants

**Comfortable:**
```css
:root {
  --page-padding: var(--space-8);
  --card-padding: var(--space-6);
  --grid-gap: var(--space-5);
  --section-gap: var(--space-8);
  --table-row-h: 48px;
  --table-cell-px: var(--space-4);
  --control-h: 36px;
}
```

## 4. Base styles

```css
*, *::before, *::after { box-sizing: border-box; }

body {
  margin: 0;
  font-family: var(--font-sans);
  font-size: var(--text-base);
  line-height: var(--leading-normal);
  color: var(--color-text);
  background: var(--color-bg);
  -webkit-font-smoothing: antialiased;
}

h1, h2, h3, h4 { line-height: var(--leading-tight); margin: 0; color: var(--color-text); }

a { color: var(--color-accent); text-decoration: none; }
a:hover { color: var(--color-accent-hover); }

/* One visible focus treatment for everything keyboard-reachable */
:focus-visible {
  outline: 2px solid var(--color-accent);
  outline-offset: 2px;
  border-radius: var(--radius-sm);
}
```

## 5. Patterns

These selectors use common class names. **Rename the selectors to the project's existing class names; don't rename the classes in the templates.**

### Page header
The title and description sit on the left, and page actions on the right. Keep it compact: the top bar already gives the page some framing.
```css
.page-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: var(--space-4);
  margin-bottom: var(--section-gap);
}
.page-header h2 { font-size: var(--text-lg); font-weight: 600; letter-spacing: -0.01em; }
.page-header p  { margin: var(--space-1) 0 0; color: var(--color-text-muted); font-size: var(--text-sm); }
```

### Card
```css
.card {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-sm);
  padding: var(--card-padding);
}
.card + .card { margin-top: var(--grid-gap); }  /* only if cards are stacked without a grid */
.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-3);
  margin: calc(var(--card-padding) * -1) calc(var(--card-padding) * -1) var(--card-padding);
  padding: var(--space-3) var(--card-padding);
  border-bottom: 1px solid var(--color-border);
}
.card-title { font-size: var(--text-md); font-weight: 600; }
.card-subtitle { font-size: var(--text-sm); color: var(--color-text-muted); }
```
A card that wraps a table should let the table run edge to edge: give the table container negative horizontal margins equal to `--card-padding`, or zero padding on that card.

### KPI / stat tile
The label is small, uppercase and muted. The value is large, semibold and uses tabular numbers. An optional delta line uses a status color. A thin colored top border or a small colored dot shows status better than tinting the whole tile.
```css
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: var(--grid-gap);
  margin-bottom: var(--section-gap);
}
.stat-card {
  position: relative;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-sm);
  padding: var(--card-padding);
  overflow: hidden;
}
.stat-card::before {             /* status accent bar */
  content: "";
  position: absolute; inset: 0 0 auto 0; height: 3px;
  background: var(--stat-accent, transparent);
}
.stat-card.success { --stat-accent: var(--color-success); }
.stat-card.warning { --stat-accent: var(--color-warning); }
.stat-card.danger  { --stat-accent: var(--color-danger); }
.stat-card.info    { --stat-accent: var(--color-info); }
.stat-label {
  font-size: var(--text-xs); font-weight: 500; text-transform: uppercase;
  letter-spacing: 0.05em; color: var(--color-text-muted);
}
.stat-value {
  margin-top: var(--space-1);
  font-size: var(--text-xl); font-weight: 600; letter-spacing: -0.02em;
  font-variant-numeric: tabular-nums; color: var(--color-text);
}
.stat-meta { margin-top: var(--space-1); font-size: var(--text-xs); color: var(--color-text-muted); }
```

### Table
```css
.table-container { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; font-size: var(--text-sm); }
thead th {
  position: sticky; top: 0;            /* only works if the window is the scroll container */
  height: 36px;
  padding: 0 var(--table-cell-px);
  background: var(--color-surface-muted);
  border-bottom: 1px solid var(--color-border);
  font-size: var(--text-xs); font-weight: 600; text-transform: uppercase;
  letter-spacing: 0.04em; color: var(--color-text-muted); text-align: left; white-space: nowrap;
}
tbody td {
  height: var(--table-row-h);
  padding: 0 var(--table-cell-px);
  border-bottom: 1px solid var(--color-border);
  color: var(--color-text);
}
tbody tr:last-child td { border-bottom: none; }
tbody tr:hover td { background: var(--color-surface-muted); }
td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; }
```
If rows need to grow for wrapped content, use `min-height` on a wrapper or vertical padding instead of a fixed `height`.

### Badge
A soft background, strong text and pill shape. Badges carry status, so map them to the status tokens.
```css
.badge {
  display: inline-flex; align-items: center; gap: var(--space-1);
  height: 22px; padding: 0 var(--space-2);
  border-radius: var(--radius-full);
  font-size: var(--text-xs); font-weight: 500; line-height: 1; white-space: nowrap;
  background: var(--color-surface-muted); color: var(--color-text-muted);
}
.badge.success { background: var(--color-success-soft); color: var(--color-success-text); }
.badge.warning { background: var(--color-warning-soft); color: var(--color-warning-text); }
.badge.danger  { background: var(--color-danger-soft);  color: var(--color-danger-text); }
.badge.info    { background: var(--color-info-soft);    color: var(--color-info-text); }
```

### Buttons
```css
.btn {
  display: inline-flex; align-items: center; justify-content: center; gap: var(--space-2);
  height: var(--control-h); padding: 0 var(--space-3);
  border-radius: var(--radius-sm); border: 1px solid transparent;
  font: 500 var(--text-sm)/1 var(--font-sans); cursor: pointer;
  transition: background var(--dur) var(--ease), border-color var(--dur) var(--ease);
}
.btn-primary { background: var(--color-accent); color: #fff; }
.btn-primary:hover { background: var(--color-accent-hover); }
.btn-secondary { background: var(--color-surface); color: var(--color-text); border-color: var(--color-border-strong); }
.btn-secondary:hover { background: var(--color-surface-muted); }
.btn:disabled { opacity: 0.5; cursor: not-allowed; }
```

### Inputs and selects
```css
input:not([type="range"]):not([type="checkbox"]):not([type="radio"]), select {
  height: var(--control-h);
  padding: 0 var(--space-3);
  border: 1px solid var(--color-border-strong);
  border-radius: var(--radius-sm);
  background: var(--color-surface);
  font: var(--text-sm) var(--font-sans);
  color: var(--color-text);
}
input:focus-visible, select:focus-visible { outline: 2px solid var(--color-accent); outline-offset: 0; border-color: var(--color-accent); }
input[type="range"] { accent-color: var(--color-accent); }
```

### Loading, empty and error states
These should look intentional: centered, muted and contained in a card-like box, not just bare text.
```css
.loading, .empty-state, .error {
  display: flex; align-items: center; justify-content: center; gap: var(--space-2);
  min-height: 160px; padding: var(--space-8);
  border: 1px dashed var(--color-border-strong); border-radius: var(--radius-md);
  color: var(--color-text-muted); font-size: var(--text-sm); text-align: center;
}
.error { border-style: solid; border-color: #fecaca; background: var(--color-danger-soft); color: var(--color-danger-text); }
```

### Modals
Give them `z-index: var(--z-modal)`, a `--radius-lg` panel with `--shadow-lg`, and a `rgba(15, 23, 42, 0.5)` backdrop. Leave the modal logic alone.

## 6. Mapping existing styles onto tokens

Go through the existing CSS with this lookup:

| Found | Replace with |
|---|---|
| padding/margin 2-5px | `--space-1` |
| 6-10px | `--space-2` |
| 11-14px | `--space-3` |
| 15-18px | `--space-4` |
| 19-22px | `--space-5` |
| 23-28px | `--space-6` |
| 29-36px | `--space-8` |
| 37-44px | `--space-10` |
| any gray hex near #0f172a / #1e293b | `--color-text` |
| near #64748b / #6b7280 | `--color-text-muted` |
| near #e2e8f0 / #e5e7eb | `--color-border` |
| greens / blues / yellows / reds used for status | matching status token |
| `box-shadow` with blur > 16px on cards | `--shadow-sm` |
| `border-radius` 4-8px | `--radius-sm`; 8-12px → `--radius-md`; >12px → `--radius-lg` |

Chart colors: map series colors to the accent first, then a short palette (`#2563eb`, `#0ea5e9`, `#8b5cf6`, `#14b8a6`, `#f59e0b`). Map gridlines to `--color-border` and axis labels to `--color-text-muted` at `--text-xs`.
