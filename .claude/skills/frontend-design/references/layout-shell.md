# Layout shell reference implementation

## Contents
1. How the shell behaves (the three responsive tiers)
2. `useSidebar.js`: shared sidebar state
3. `AppSidebar.vue`: the sidebar component
4. Wiring it into `App.vue`: the grid shell and top bar
5. Adapting it: `<script setup>`, Tailwind, component libraries, i18n
6. Checklist

The code below uses `setup()` returning bindings, plain CSS and `vue-router` 4. Adapt the syntax to the project; the behavior is what matters.

---

## 1. Behavior

| Viewport | Sidebar | Collapse toggle | Hamburger |
|---|---|---|---|
| ≥ 1280px | Expanded (240px), or the icon rail (68px) if the user collapsed it. Remembered in `localStorage`. | Shown | Hidden |
| 768-1279px | **Icon rail, forced.** The saved preference is ignored but kept. | Hidden | Hidden |
| < 768px | Hidden off-canvas. It opens as a 240px drawer over the content, with a backdrop. | Hidden | Shown in the top bar |

The page scrolls on the window. The sidebar is `position: sticky; top: 0; height: 100vh` with its own `overflow-y: auto`, so long nav lists scroll on their own. The top bar is `sticky` inside the content column. Having a single main scroll container keeps sticky table headers and browser scroll restoration working.

---

## 2. `src/composables/useSidebar.js`

Module-level state makes this a singleton: the sidebar, the top bar's hamburger and the shell all share it without prop drilling. This is the same pattern as a shared `useFilters` composable.

```js
import { ref, computed, watch } from 'vue'

const STORAGE_KEY = 'app-sidebar-collapsed'
// Breakpoints: below RAIL the sidebar is forced to icons only; below DRAWER it becomes off-canvas
const BP_RAIL = 1280
const BP_DRAWER = 768

const hasWindow = typeof window !== 'undefined'

// The user's explicit choice on wide screens. Never overwritten by the automatic medium-screen rail.
const userCollapsed = ref(hasWindow && window.localStorage.getItem(STORAGE_KEY) === '1')
const isMobile = ref(false)
const isMedium = ref(false)
const drawerOpen = ref(false)

let initialized = false

function init() {
  if (initialized || !hasWindow) return
  initialized = true

  // matchMedia fires only when a breakpoint is crossed, unlike resize, which fires on every pixel
  const mqDrawer = window.matchMedia(`(max-width: ${BP_DRAWER - 1}px)`)
  const mqRail = window.matchMedia(`(max-width: ${BP_RAIL - 1}px)`)
  const sync = () => {
    isMobile.value = mqDrawer.matches
    isMedium.value = !mqDrawer.matches && mqRail.matches
    // Leaving mobile with the drawer open would leave the scroll lock behind
    if (!mqDrawer.matches) drawerOpen.value = false
  }
  sync()
  mqDrawer.addEventListener('change', sync)
  mqRail.addEventListener('change', sync)

  // Esc closes the drawer
  window.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && drawerOpen.value) drawerOpen.value = false
  })

  // Lock page scroll behind the open drawer
  watch(drawerOpen, (open) => {
    document.body.style.overflow = open ? 'hidden' : ''
  })
}

export function useSidebar() {
  init()

  // Collapsed (icon rail) on medium screens always; on wide screens only if the user chose it.
  // Never collapsed on mobile: the drawer always shows full labels.
  const isCollapsed = computed(() => !isMobile.value && (isMedium.value || userCollapsed.value))
  const canToggleCollapse = computed(() => !isMobile.value && !isMedium.value)

  const toggleCollapsed = () => {
    userCollapsed.value = !userCollapsed.value
    if (hasWindow) window.localStorage.setItem(STORAGE_KEY, userCollapsed.value ? '1' : '0')
  }
  const openDrawer = () => { drawerOpen.value = true }
  const closeDrawer = () => { drawerOpen.value = false }
  const toggleDrawer = () => { drawerOpen.value = !drawerOpen.value }

  return {
    isMobile, isMedium, isCollapsed, canToggleCollapse, drawerOpen,
    toggleCollapsed, openDrawer, closeDrawer, toggleDrawer
  }
}
```

---

## 3. `src/components/AppSidebar.vue`

It takes the nav structure as a prop, so the shell owns *what* is in the nav (and its translations), and the sidebar owns *how* it looks.

```vue
<template>
  <!-- Backdrop only exists while the mobile drawer is open -->
  <div v-if="isMobile && drawerOpen" class="sidebar-backdrop" @click="closeDrawer" />

  <aside
    id="app-sidebar"
    :class="['sidebar', { 'is-collapsed': isCollapsed, 'is-mobile': isMobile, 'is-open': drawerOpen }]"
    :aria-label="navLabel"
  >
    <div class="sidebar-brand">
      <div class="brand-mark" aria-hidden="true">{{ brandName.charAt(0) }}</div>
      <div class="brand-text">
        <span class="brand-name">{{ brandName }}</span>
        <span v-if="brandSubtitle" class="brand-subtitle">{{ brandSubtitle }}</span>
      </div>
      <button v-if="isMobile" type="button" class="icon-btn drawer-close" :aria-label="closeLabel" @click="closeDrawer">
        <AppIcon name="close" />
      </button>
    </div>

    <nav class="sidebar-nav">
      <div v-for="group in groups" :key="group.id" class="nav-group">
        <div v-if="group.label" class="nav-group-label">{{ group.label }}</div>
        <!--
          Exact items (like "/") must only highlight on an exact match, otherwise "/" would be active
          on every page. Other items use the prefix match so nested routes keep their parent active.
        -->
        <router-link
          v-for="item in group.items"
          :key="item.to"
          :to="item.to"
          class="nav-item"
          :active-class="item.exact ? 'nav-item-prefix' : 'is-active'"
          exact-active-class="is-active"
          :title="isCollapsed ? item.label : null"
          :aria-label="isCollapsed ? item.label : null"
        >
          <AppIcon :name="item.icon" class="nav-icon" />
          <span class="nav-label">{{ item.label }}</span>
          <span v-if="item.badge" class="nav-badge">{{ item.badge }}</span>
        </router-link>
      </div>
    </nav>

    <div class="sidebar-footer">
      <slot name="footer" />
      <button
        v-if="canToggleCollapse"
        type="button"
        class="nav-item collapse-toggle"
        :aria-label="isCollapsed ? expandLabel : collapseLabel"
        :title="isCollapsed ? expandLabel : null"
        @click="toggleCollapsed"
      >
        <AppIcon :name="isCollapsed ? 'chevronsRight' : 'chevronsLeft'" class="nav-icon" />
        <span class="nav-label">{{ collapseLabel }}</span>
      </button>
    </div>
  </aside>
</template>

<script>
import AppIcon from './AppIcon.vue'
import { useSidebar } from '../composables/useSidebar'

export default {
  name: 'AppSidebar',
  components: { AppIcon },
  props: {
    // [{ id, label?, items: [{ to, label, icon, exact?, badge? }] }]
    groups: { type: Array, required: true },
    brandName: { type: String, required: true },
    brandSubtitle: { type: String, default: '' },
    navLabel: { type: String, default: 'Main navigation' },
    collapseLabel: { type: String, default: 'Collapse' },
    expandLabel: { type: String, default: 'Expand' },
    closeLabel: { type: String, default: 'Close menu' }
  },
  setup() {
    return useSidebar()
  }
}
</script>

<style scoped>
.sidebar {
  position: sticky;
  top: 0;
  height: 100vh;
  display: flex;
  flex-direction: column;
  width: 100%;              /* fills its grid column; the shell decides the width */
  background: var(--sidebar-bg);
  border-right: 1px solid var(--sidebar-border);
  color: var(--sidebar-text);
  z-index: var(--z-sidebar);
  overflow: hidden;
}

/* Mobile: take the sidebar out of the grid and slide it in as a drawer */
.sidebar.is-mobile {
  position: fixed;
  inset: 0 auto 0 0;
  width: var(--sidebar-w-expanded);
  transform: translateX(-100%);
  transition: transform var(--dur) var(--ease);
  z-index: var(--z-drawer);
  box-shadow: var(--shadow-lg);
}
.sidebar.is-mobile.is-open { transform: translateX(0); }

.sidebar-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(15, 23, 42, 0.5);
  z-index: var(--z-backdrop);
}

/* Brand */
.sidebar-brand {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  height: var(--topbar-h);
  padding: 0 var(--space-4);
  border-bottom: 1px solid var(--sidebar-border);
  flex-shrink: 0;
}
.brand-mark {
  display: grid;
  place-items: center;
  width: 32px;
  height: 32px;
  flex-shrink: 0;
  border-radius: var(--radius-sm);
  background: var(--sidebar-indicator);
  color: #fff;
  font-weight: 700;
  font-size: var(--text-sm);
}
.brand-text { display: flex; flex-direction: column; min-width: 0; }
.brand-name { font-weight: 600; font-size: var(--text-sm); color: var(--sidebar-active-text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.brand-subtitle { font-size: var(--text-xs); color: var(--sidebar-text-muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.drawer-close { margin-left: auto; }

/* Nav */
.sidebar-nav {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-3) var(--space-3);
}
.nav-group + .nav-group { margin-top: var(--space-4); }
.nav-group-label {
  padding: 0 var(--space-3);
  margin-bottom: var(--space-1);
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--sidebar-text-muted);
  white-space: nowrap;
}

.nav-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: var(--space-3);
  width: 100%;
  height: 36px;
  padding: 0 var(--space-3);
  margin-bottom: 2px;
  border: 0;
  border-radius: var(--radius-sm);
  background: transparent;
  color: var(--sidebar-text);
  font: 500 var(--text-sm) var(--font-sans);
  text-decoration: none;
  white-space: nowrap;
  cursor: pointer;
  transition: background var(--dur) var(--ease), color var(--dur) var(--ease);
}
.nav-item:hover { background: var(--sidebar-hover-bg); color: var(--sidebar-active-text); }
.nav-item.is-active { background: var(--sidebar-active-bg); color: var(--sidebar-active-text); }
.nav-item.is-active::before {     /* left indicator bar */
  content: "";
  position: absolute;
  left: calc(var(--space-3) * -1);
  top: 8px;
  bottom: 8px;
  width: 3px;
  border-radius: 0 3px 3px 0;
  background: var(--sidebar-indicator);
}
.nav-icon { flex-shrink: 0; }
.nav-label { overflow: hidden; text-overflow: ellipsis; }
.nav-badge {
  margin-left: auto;
  min-width: 20px;
  height: 18px;
  padding: 0 6px;
  border-radius: var(--radius-full);
  background: var(--sidebar-hover-bg);
  color: var(--sidebar-text);
  font-size: 11px;
  line-height: 18px;
  text-align: center;
}

.sidebar-footer {
  flex-shrink: 0;
  padding: var(--space-3);
  border-top: 1px solid var(--sidebar-border);
}
.collapse-toggle { color: var(--sidebar-text-muted); }

/* Icon rail: hide text visually but keep layout stable, and center the icons */
.sidebar.is-collapsed .brand-text,
.sidebar.is-collapsed .nav-label,
.sidebar.is-collapsed .nav-badge,
.sidebar.is-collapsed .nav-group-label { display: none; }
.sidebar.is-collapsed .sidebar-brand { justify-content: center; padding: 0; }
.sidebar.is-collapsed .nav-item { justify-content: center; padding: 0; }
/* Section labels become a thin divider, so the groups stay visible */
.sidebar.is-collapsed .nav-group + .nav-group { border-top: 1px solid var(--sidebar-border); padding-top: var(--space-3); }

.icon-btn {
  display: grid;
  place-items: center;
  width: 32px;
  height: 32px;
  border: 0;
  border-radius: var(--radius-sm);
  background: transparent;
  color: inherit;
  cursor: pointer;
}
.icon-btn:hover { background: var(--sidebar-hover-bg); }

.nav-item:focus-visible, .icon-btn:focus-visible {
  outline: 2px solid var(--sidebar-indicator);
  outline-offset: -2px;
}
</style>
```

The `title` attribute gives a native tooltip in rail mode. If the project wants styled tooltips, add a `::after` with `content: attr(data-label)`, positioned to the right and shown on `:hover` and `:focus-visible`. Native titles are acceptable and accessible enough for most apps.

---

## 4. Wiring it into `App.vue`

Replace the old `<header class="top-nav">...</header>` with the grid shell. Keep the old header's widgets (language switcher, profile menu, global filter bar) and move them into the top bar.

```vue
<template>
  <div :class="['app-shell', { 'is-collapsed': isCollapsed, 'is-mobile': isMobile }]">
    <AppSidebar
      :groups="navGroups"
      :brand-name="t('nav.companyName')"
      :brand-subtitle="t('nav.subtitle')"
      :nav-label="t('nav.mainNavigation')"
      :collapse-label="t('nav.collapse')"
      :expand-label="t('nav.expand')"
      :close-label="t('nav.closeMenu')"
    />

    <div class="app-main">
      <header class="app-topbar">
        <button
          v-if="isMobile"
          type="button"
          class="topbar-icon-btn"
          :aria-label="t('nav.openMenu')"
          :aria-expanded="drawerOpen ? 'true' : 'false'"
          aria-controls="app-sidebar"
          @click="openDrawer"
        >
          <AppIcon name="menu" />
        </button>
        <h1 class="topbar-title">{{ currentTitle }}</h1>
        <div class="topbar-actions">
          <LanguageSwitcher />
          <ProfileMenu ... />   <!-- keep the existing props and listeners exactly -->
        </div>
      </header>

      <FilterBar />            <!-- if the app had a global filter bar, it sits under the top bar -->

      <main class="main-content">
        <router-view />
      </main>
    </div>

    <!-- existing global modals stay here, unchanged -->
  </div>
</template>

<script>
import { computed, watch } from 'vue'
import { useRoute } from 'vue-router'
import AppSidebar from './components/AppSidebar.vue'
import AppIcon from './components/AppIcon.vue'
import { useSidebar } from './composables/useSidebar'
// ...existing imports

export default {
  components: { AppSidebar, AppIcon /* , existing components */ },
  setup() {
    const route = useRoute()
    const { t } = useI18n()
    const { isCollapsed, isMobile, drawerOpen, openDrawer, closeDrawer } = useSidebar()

    // The drawer should get out of the way as soon as the user navigates
    watch(() => route.fullPath, closeDrawer)

    // computed so labels re-translate when the locale changes
    const navGroups = computed(() => [
      { id: 'main', items: [
        { to: '/', label: t('nav.overview'), icon: 'dashboard', exact: true },
      ]},
      { id: 'operations', label: t('nav.groups.operations'), items: [
        { to: '/inventory', label: t('nav.inventory'), icon: 'inventory' },
        { to: '/orders', label: t('nav.orders'), icon: 'orders' },
      ]},
      // ...one entry per existing nav link, no more and no fewer
    ])

    // Title shown in the top bar: the label of the nav item matching the current route
    const currentTitle = computed(() => {
      const items = navGroups.value.flatMap(g => g.items)
      const match = items.find(i => i.exact ? route.path === i.to : route.path.startsWith(i.to) && i.to !== '/')
        || items.find(i => i.to === route.path)
      return match ? match.label : ''
    })

    return { t, navGroups, currentTitle, isCollapsed, isMobile, drawerOpen, openDrawer /* , existing bindings */ }
  }
}
</script>

<style>
/* Global (not scoped): the shell layout */
.app-shell {
  --sidebar-w: var(--sidebar-w-expanded);
  display: grid;
  grid-template-columns: var(--sidebar-w) minmax(0, 1fr);
  min-height: 100vh;
  transition: grid-template-columns var(--dur) var(--ease);
}
.app-shell.is-collapsed { --sidebar-w: var(--sidebar-w-collapsed); }
/* On mobile the sidebar is fixed/off-canvas, so the content takes the full width */
.app-shell.is-mobile { grid-template-columns: minmax(0, 1fr); }

.app-main { min-width: 0; display: flex; flex-direction: column; }  /* min-width:0 stops wide tables from stretching the grid */

.app-topbar {
  position: sticky;
  top: 0;
  z-index: var(--z-topbar);
  display: flex;
  align-items: center;
  gap: var(--space-3);
  height: var(--topbar-h);
  padding: 0 var(--page-padding);
  background: rgba(248, 250, 252, 0.85);
  backdrop-filter: saturate(180%) blur(8px);
  border-bottom: 1px solid var(--color-border);
}
.topbar-title { font-size: var(--text-md); font-weight: 600; margin: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.topbar-actions { margin-left: auto; display: flex; align-items: center; gap: var(--space-2); }
.topbar-icon-btn {
  display: grid; place-items: center; width: 36px; height: 36px; margin-left: calc(var(--space-2) * -1);
  border: 0; border-radius: var(--radius-sm); background: transparent; color: var(--color-text); cursor: pointer;
}
.topbar-icon-btn:hover { background: var(--color-surface-muted); }

.main-content {
  width: 100%;
  max-width: 1440px;
  margin: 0 auto;
  padding: var(--page-padding);
}
@media (max-width: 767px) {
  :root { --page-padding: var(--space-4); }
}
</style>
```

**The page title:** if every view already renders its own big `.page-header h2`, the top-bar title repeats it. Pick one: either a small breadcrumb-style title in the top bar plus the page header, which is the usual SaaS look, or no top-bar title at all. Don't show the same text twice at the same size.

---

## 5. Adapting

- **`<script setup>` projects:** the same code minus the `export default` wrapper. `defineProps` replaces `props`.
- **Composition API with `setup()` returning bindings:** use as written.
- **Options-API-only projects:** call `useSidebar()` inside `setup()` anyway (Options and `setup()` can coexist), or convert the composable into a tiny reactive store.
- **Tailwind projects:** keep the composable and the template structure, and replace the CSS with utilities:
  - shell: `grid grid-cols-[var(--sidebar-w)_1fr]`
  - sidebar: `sticky top-0 h-screen`
  - drawer: `fixed inset-y-0 left-0 -translate-x-full` → `translate-x-0`

  Put the token values in `tailwind.config` `theme.extend` instead of `:root`.
- **Vuetify / PrimeVue / Element Plus / Naive UI:** use the library's own navigation drawer or layout-sider, which already handles rail and temporary modes (e.g. Vuetify `v-navigation-drawer` with `rail` and `temporary`). Drive its props from `useSidebar`, and theme it through the library's theme tokens instead of overriding its internals.
- **i18n:** every label passed to `AppSidebar` comes from `t()`. Add keys to every locale file:
  - `nav.groups.*`
  - `nav.collapse`, `nav.expand`
  - `nav.openMenu`, `nav.closeMenu`
  - `nav.mainNavigation`
- **No i18n:** pass plain strings.
- **Grouping:** group by user task, not by implementation, and keep it to 2-4 groups. Typical groups are Overview / Operations / Finance / Insights, or Main / Manage / Settings. With five or fewer items, use a single unlabeled group.

---

## 6. Checklist

- [ ] Every old nav link has a sidebar item with the same `to`. The old top-nav markup and its CSS are removed.
- [ ] `/` (or any root/index item) uses `exact: true`. Nested routes still highlight their parent item.
- [ ] Wide screens: the collapse toggle works and survives a reload. Medium: icon rail with no toggle; widening restores the user's choice. Mobile: the drawer opens and closes via the hamburger, backdrop, Esc and navigation.
- [ ] In rail mode, every item has a tooltip and an `aria-label`.
- [ ] Every old header widget lives in the top bar or sidebar footer and still works.
- [ ] Modals and dropdowns render above the sidebar, top bar and backdrop.
- [ ] No horizontal page scroll at 390px. Wide tables scroll inside their container.
- [ ] Nothing animates under `prefers-reduced-motion`.
