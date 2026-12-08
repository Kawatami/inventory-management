---
name: frontend-design
description: Redesign a Vue 3 app's UI into a modern, professional SaaS-style interface. Replace a top navigation bar with a vertical left sidebar (collapsible to an icon rail, icons-only automatically on medium screens, off-canvas drawer on phones, grouped sections, inline SVG icons), apply a consistent spacing/radius/type token system, and restyle cards, KPI tiles, tables, badges and page headers into a polished, cohesive look without breaking routes, i18n, or existing behavior. Use this skill whenever the user wants to modernize, restyle, "make it look like a SaaS product", add or move to a sidebar or side nav, give a Vue/Vite app a dashboard or admin-panel layout, fix inconsistent spacing or cards, or make a Vue app look more professional or polished, even if they don't say "redesign" or "sidebar" explicitly.
---

# Frontend Design: Vue 3 SaaS Redesign

This skill turns an existing Vue 3 app into a modern SaaS-style interface: a left sidebar, a slim top bar inside the content area, consistent spacing, and cards, tables and KPI tiles that look like one product. It is a **restyle and re-layout, not a rewrite**. Every route, data flow, translation and interaction that worked before has to keep working. Users notice a broken page far more than they notice an improved one.

## Defaults (override when the user or project says otherwise)

| Choice | Default | Alternatives the user may ask for |
|---|---|---|
| Sidebar theme | **Dark slate** (`#0f172a` sidebar, light `#f8fafc` content) | Light sidebar with border; tinted brand sidebar |
| Density | **Compact** (16px card padding, 12px gaps, 40px table rows) | Comfortable (24px padding, 16-20px gaps, 48px rows) |
| Collapse | User-toggled icon rail on wide screens, remembered in `localStorage` | Always expanded |
| Responsive | ≥1280px expanded · 768-1279px icons only · <768px drawer | Breakpoints tuned to the app |
| Icons | Inline SVG, 20px, `stroke="currentColor"`, 1.75 stroke width | An existing icon set already in the project |
| Grouping | Group nav items under section labels when there are >5 | Flat list |

Respect the project first. If a `CLAUDE.md`, design-system doc, or existing palette defines colors, fonts or rules (for example "no emojis", "custom SVG charts only", "delegate .vue work to agent X"), those win over these defaults. Fold the existing palette into the tokens rather than replacing it.

## Workflow

### 1. Survey before touching anything

Read enough to answer each of these questions. Write the answers down briefly, because they decide the plan.

- **Layout shell:** which component renders the top nav and `<router-view>`? It's usually `App.vue`, sometimes a `layouts/` component.
- **Routes:** list every route in the router file, and every nav link in the shell. Note any route with no nav link (leave it unlinked, but mention it), and any nav link with no route.
- **Styling approach:** plain CSS (global styles in `App.vue` or `style.css`, plus scoped blocks), Tailwind, a UI library (Vuetify, PrimeVue, Element Plus, Naive UI), or CSS modules. **Work with the approach the project already uses.** Don't add Tailwind to a plain-CSS app, and don't fight a component library's theming system. In a library app, put the sidebar inside the library's layout primitives and theme it through the library's tokens.
- **Shared global classes:** which class names (`.card`, `.stat-card`, `.badge`, `.page-header`, ...) are defined globally and used across views? Restyling these in place is the most effective change you can make: one edit upgrades every page. Renaming them breaks pages, so keep the names.
- **Header widgets:** language switcher, profile menu, notifications, global filters, search. They have to keep working in the new layout.
- **Overlays:** modals, dropdowns and toasts, with their `z-index` and positioning. The sidebar and drawer must not cover them.
- **Component style:** Options API, `setup()` returning bindings, or `<script setup>`. Match it in new components.
- **i18n:** if nav labels come from `t('...')`, new labels (section headings, "Collapse") need keys in **every** locale file.

### 2. Establish design tokens

Add a single `:root` token block in the global stylesheet. Then rewrite existing values to use the tokens as you touch each rule. Consistency comes from everyone drawing on the same few values, not from any particular choice of values. Read `references/design-tokens.md` for the full token set (spacing scale, radii, shadows, type scale, both themes, both densities) and for the card, KPI tile, table, badge and page-header patterns.

The key rules:
- **Spacing:** only use values from the 4px scale (4, 8, 12, 16, 20, 24, 32, 40, 48). Replace stray values like 15px, 18px or 30px with the nearest step.
- **Radii:** about three of them: small for badges and inputs, medium for cards, large for modals.
- **Shadows:** about two of them. Prefer a 1px border plus a very soft shadow over heavy shadows. Heavy shadows look dated.
- **Type scale:** about six steps. Use `font-variant-numeric: tabular-nums` on numbers in tables and KPIs so columns line up.
- **Color:** one accent for interactive things, the existing status colors for status only, and slate grays for everything else.

### 3. Build the shell

Read `references/layout-shell.md`. It has a complete, working reference implementation: an `AppSidebar.vue` component, a `useSidebar` composable for collapse, drawer and breakpoint state, and the shell CSS. Adapt it to the project instead of pasting it blindly: match the component style, the i18n, and the existing class names.

The pieces:
- **`AppSidebar`:**
  - Brand/logo at the top; nav groups with small uppercase section labels.
  - `router-link` items, each with an icon and a label.
  - A collapse toggle at the bottom (visible on wide screens only).
  - Whatever user/profile widget used to live in the top bar, if it fits there better. Otherwise it stays in the top bar.
- **A slim top bar** inside the content column, holding the page title or breadcrumb, global filters, search, language and profile controls. On phones it also holds the hamburger button that opens the drawer.
- **The content column**, with a sensible max width for reading (around 1440px) and consistent page padding.

Behavior that makes it feel professional rather than homemade:
- **Active state:** use `router-link`'s `exact-active-class` for `/`, and `active-class` for the other routes, so `/orders/123` still highlights Orders. `router-link` already sets `aria-current="page"`, so let it. Don't recompute the active state by hand with `$route.path ===` (it breaks on nested routes), unless the project relies on that for a reason.
- **Icon-rail mode:** hide labels and section headings visually, show each label as a tooltip (`title` attribute plus a CSS tooltip) and as an `aria-label`. The icons must stay centered and the same size.
- **Medium screens:** force the icon rail regardless of the saved preference, without overwriting that preference. When the window gets wide again, the user's choice comes back.
- **Phones:** the sidebar becomes an off-canvas drawer with a backdrop. It closes on backdrop click, on Esc and on route change. Body scrolling is locked while it's open. The hamburger button has `aria-expanded` and `aria-controls`.
- **Transitions:** animate `width` and `transform` in about 200ms, and turn animations off under `prefers-reduced-motion`.
- **Focus:** every interactive element gets a visible `:focus-visible` ring.

### 4. Restyle the pages

Work outward from the shared global classes, then fix each view:
1. **Global component classes:** restyle `.card`, `.card-header`, `.stat-card`, `.badge`, tables, buttons, inputs, `.page-header`, and the loading/error states, using the patterns in `references/design-tokens.md`.
2. **View-level layouts:** replace ad-hoc flex/margin stacks with CSS Grid and the spacing tokens. KPI rows use `repeat(auto-fit, minmax(200px, 1fr))`. Make sure nothing assumed the old full-width top-nav layout; for example, `100vw` widths now overflow next to the sidebar.
3. **Scoped styles in each view:** sweep them for hardcoded colors, sizes and spacing, and swap them for tokens. You don't need perfection on every pixel. Do fix anything that looks visibly off next to the restyled shared pieces.
4. **Modals and dropdowns:** make sure they still sit above the sidebar and backdrop. Use a z-index ladder (sidebar 40, drawer backdrop 45, drawer 50, dropdowns 60, modals 100 or higher), and give them the new radius and shadow.

Charts: if the app draws its own SVG charts, update colors, gridlines and fonts to the tokens, but leave the chart logic alone.

### 5. Verify

Only report the redesign as done after you've checked it. In this order:
1. **Build:** `npm run build` (or the project's equivalent) succeeds with no new warnings.
2. **Routes:** every route that had a nav link before still has one, and every nav link still resolves. Write down the before and after lists and compare them.
3. **i18n:** every new `t('...')` key exists in every locale file.
4. **Visual check, if a browser tool is available** (Playwright MCP, Chrome, or the user's browser):
   - Load each page at about 1440px, 1024px and 390px wide.
   - At 1440, toggle the collapse.
   - At 390, open and close the drawer.
   - Open one modal.
   - Check the console for errors.

   Take screenshots if you can. If no browser is available, say so plainly, and tell the user what to click through themselves.
5. **Behavior:** filters, the language switch, and anything else in the old top bar still work after moving.

Finish with a short summary: what changed structurally (the new files, the shell), which shared classes were restyled, anything you deliberately left alone, and how the user can check it.

## Pitfalls seen in practice

- **Renaming global classes** silently unstyles pages you didn't open. Restyle them in place.
- **`position: fixed` sidebar with no offset** makes content slide under it. Use a CSS Grid shell (`grid-template-columns: var(--sidebar-w) 1fr`), or put a matching margin on the content.
- **Sticky headers inside an `overflow: auto` container** stop sticking. Decide whether the window or the content column scrolls, and use one scroll container only.
- **Reading `localStorage` at module load** breaks SSR and tests. Guard it with `typeof window !== 'undefined'`.
- **Dropping the old header widgets on the floor.** Every item that was in the old top nav needs a new home.
- **Emoji icons** look unprofessional and many design systems ban them. Use inline SVG.
- **Huge diffs from unrelated "cleanup".** Keep the change about layout and visual design. Don't refactor logic while you're there.

## Reference files

- `references/layout-shell.md`: the complete `AppSidebar.vue`, `useSidebar.js`, shell CSS, and how to wire them into `App.vue`. Read it before step 3.
- `references/design-tokens.md`: the token block (both themes, both densities) and the card/KPI/table/badge/button/page-header patterns. Read it before step 2.
- `references/icons.md`: inline SVG paths for common SaaS nav items (dashboard, inventory, orders, finance, analytics, reports, settings, and more). Use these instead of drawing new icons.
