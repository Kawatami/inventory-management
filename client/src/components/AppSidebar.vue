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
        </router-link>
      </div>
    </nav>

    <div class="sidebar-footer">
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
    // [{ id, label?, items: [{ to, label, icon, exact? }] }]
    groups: { type: Array, required: true },
    brandName: { type: String, required: true },
    brandSubtitle: { type: String, default: '' },
    navLabel: { type: String, default: 'Main navigation' },
    collapseLabel: { type: String, default: 'Collapse' },
    expandLabel: { type: String, default: 'Expand' },
    closeLabel: { type: String, default: 'Close menu' }
  },
  setup() {
    const { isMobile, isCollapsed, canToggleCollapse, drawerOpen, toggleCollapsed, closeDrawer } = useSidebar()
    return { isMobile, isCollapsed, canToggleCollapse, drawerOpen, toggleCollapsed, closeDrawer }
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
  width: 100%;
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

.sidebar-nav {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-3);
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
/* Left indicator bar */
.nav-item.is-active::before {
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

.sidebar-footer {
  flex-shrink: 0;
  padding: var(--space-3);
  border-top: 1px solid var(--sidebar-border);
}
.sidebar-footer:empty { display: none; }
.collapse-toggle { color: var(--sidebar-text-muted); margin-bottom: 0; }

/* Icon rail: hide text, center the icons */
.sidebar.is-collapsed .brand-text,
.sidebar.is-collapsed .nav-label,
.sidebar.is-collapsed .nav-group-label { display: none; }
.sidebar.is-collapsed .sidebar-brand { justify-content: center; padding: 0; }
.sidebar.is-collapsed .nav-item { justify-content: center; padding: 0; }
/* Section labels become a thin divider so groups stay distinguishable */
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
