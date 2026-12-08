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
        <span class="topbar-title">{{ currentTitle }}</span>
        <div class="topbar-actions">
          <LanguageSwitcher />
          <ProfileMenu
            @show-profile-details="showProfileDetails = true"
            @show-tasks="showTasks = true"
          />
        </div>
      </header>
      <FilterBar />
      <main class="main-content">
        <router-view />
      </main>
    </div>

    <ProfileDetailsModal
      :is-open="showProfileDetails"
      @close="showProfileDetails = false"
    />

    <TasksModal
      :is-open="showTasks"
      :tasks="tasks"
      @close="showTasks = false"
      @add-task="addTask"
      @delete-task="deleteTask"
      @toggle-task="toggleTask"
    />
  </div>
</template>

<script>
import { ref, onMounted, computed, watch } from 'vue'
import { useRoute } from 'vue-router'
import { api } from './api'
import { useAuth } from './composables/useAuth'
import { useI18n } from './composables/useI18n'
import FilterBar from './components/FilterBar.vue'
import ProfileMenu from './components/ProfileMenu.vue'
import ProfileDetailsModal from './components/ProfileDetailsModal.vue'
import TasksModal from './components/TasksModal.vue'
import LanguageSwitcher from './components/LanguageSwitcher.vue'
import AppSidebar from './components/AppSidebar.vue'
import AppIcon from './components/AppIcon.vue'
import { useSidebar } from './composables/useSidebar'

export default {
  name: 'App',
  components: {
    FilterBar,
    ProfileMenu,
    ProfileDetailsModal,
    TasksModal,
    LanguageSwitcher,
    AppSidebar,
    AppIcon
  },
  setup() {
    const { currentUser } = useAuth()
    const { t } = useI18n()
    const route = useRoute()
    const { isCollapsed, isMobile, drawerOpen, openDrawer, closeDrawer } = useSidebar()

    // The drawer should get out of the way as soon as the user navigates
    watch(() => route.fullPath, closeDrawer)

    // computed so labels re-translate when the locale changes
    const navGroups = computed(() => [
      { id: 'main', items: [
        { to: '/', label: t('nav.overview'), icon: 'dashboard', exact: true }
      ] },
      { id: 'operations', label: t('nav.groups.operations'), items: [
        { to: '/inventory', label: t('nav.inventory'), icon: 'inventory' },
        { to: '/orders', label: t('nav.orders'), icon: 'orders' },
        { to: '/restocking', label: t('nav.restocking'), icon: 'truck' }
      ] },
      { id: 'insights', label: t('nav.groups.insights'), items: [
        { to: '/demand', label: t('nav.demandForecast'), icon: 'trending' },
        { to: '/spending', label: t('nav.finance'), icon: 'finance' },
        { to: '/reports', label: t('nav.reports'), icon: 'reports' }
      ] }
    ])

    // Top bar title: label of the nav item for the current route ("/" only matches exactly)
    const currentTitle = computed(() => {
      const items = navGroups.value.flatMap(g => g.items)
      const match = items.find(i => i.exact ? route.path === i.to : route.path.startsWith(i.to))
      return match ? match.label : ''
    })
    const showProfileDetails = ref(false)
    const showTasks = ref(false)
    const apiTasks = ref([])

    // Merge mock tasks from currentUser with API tasks
    const tasks = computed(() => {
      return [...currentUser.value.tasks, ...apiTasks.value]
    })

    const loadTasks = async () => {
      try {
        apiTasks.value = await api.getTasks()
      } catch (err) {
        console.error('Failed to load tasks:', err)
      }
    }

    const addTask = async (taskData) => {
      try {
        const newTask = await api.createTask(taskData)
        // Add new task to the beginning of the array
        apiTasks.value.unshift(newTask)
      } catch (err) {
        console.error('Failed to add task:', err)
      }
    }

    const deleteTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const isMockTask = currentUser.value.tasks.some(t => t.id === taskId)

        if (isMockTask) {
          // Remove from mock tasks
          const index = currentUser.value.tasks.findIndex(t => t.id === taskId)
          if (index !== -1) {
            currentUser.value.tasks.splice(index, 1)
          }
        } else {
          // Remove from API tasks
          await api.deleteTask(taskId)
          apiTasks.value = apiTasks.value.filter(t => t.id !== taskId)
        }
      } catch (err) {
        console.error('Failed to delete task:', err)
      }
    }

    const toggleTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const mockTask = currentUser.value.tasks.find(t => t.id === taskId)

        if (mockTask) {
          // Toggle mock task status
          mockTask.status = mockTask.status === 'pending' ? 'completed' : 'pending'
        } else {
          // Toggle API task
          const updatedTask = await api.toggleTask(taskId)
          const index = apiTasks.value.findIndex(t => t.id === taskId)
          if (index !== -1) {
            apiTasks.value[index] = updatedTask
          }
        }
      } catch (err) {
        console.error('Failed to toggle task:', err)
      }
    }

    onMounted(loadTasks)

    return {
      t,
      navGroups,
      currentTitle,
      isCollapsed,
      isMobile,
      drawerOpen,
      openDrawer,
      showProfileDetails,
      showTasks,
      tasks,
      addTask,
      deleteTask,
      toggleTask
    }
  }
}
</script>


<style>
/* Design tokens: dark slate sidebar, compact density. Colors reference slate palette from CLAUDE.md. */
:root {
  /* Spacing: 4px scale */
  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-5: 20px;
  --space-6: 24px;
  --space-8: 32px;
  --space-10: 40px;
  --space-12: 48px;

  --radius-sm: 6px;
  --radius-md: 10px;
  --radius-lg: 14px;
  --radius-full: 999px;

  --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.05);
  --shadow-md: 0 4px 12px -2px rgba(15, 23, 42, 0.08), 0 2px 4px -2px rgba(15, 23, 42, 0.05);
  --shadow-lg: 0 24px 48px -12px rgba(15, 23, 42, 0.28);

  --font-sans: "Inter", ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto,
               "Helvetica Neue", Arial, "Noto Sans", "Noto Sans JP", sans-serif;
  --font-mono: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  --text-xs: 12px;
  --text-sm: 13px;
  --text-base: 14px;
  --text-md: 16px;
  --text-lg: 20px;
  --text-xl: 24px;
  --text-2xl: 30px;
  --leading-tight: 1.25;
  --leading-normal: 1.5;

  --color-bg: #f8fafc;
  --color-surface: #ffffff;
  --color-surface-muted: #f1f5f9;
  --color-border: #e2e8f0;
  --color-border-strong: #cbd5e1;
  --color-text: #0f172a;
  --color-text-muted: #64748b;
  --color-text-subtle: #94a3b8;

  --color-accent: #2563eb;
  --color-accent-hover: #1d4ed8;
  --color-accent-soft: #eff6ff;

  --color-success: #16a34a;  --color-success-soft: #f0fdf4;  --color-success-text: #15803d;
  --color-warning: #d97706;  --color-warning-soft: #fffbeb;  --color-warning-text: #b45309;
  --color-danger:  #dc2626;  --color-danger-soft:  #fef2f2;  --color-danger-text:  #b91c1c;
  --color-info:    #2563eb;  --color-info-soft:    #eff6ff;  --color-info-text:    #1d4ed8;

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

  /* Density: compact */
  --page-padding: var(--space-6);
  --card-padding: var(--space-4);
  --grid-gap: var(--space-3);
  --section-gap: var(--space-6);
  --table-row-h: 40px;
  --table-cell-px: var(--space-3);
  --control-h: 32px;

  --dur: 200ms;
  --ease: cubic-bezier(0.2, 0.8, 0.2, 1);

  /* Filter bar sits between topbar and sidebar-level overlays */
  --z-filterbar: 25;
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

*, *::before, *::after {
  box-sizing: border-box;
}

* {
  margin: 0;
  padding: 0;
}

body {
  font-family: var(--font-sans);
  font-size: var(--text-base);
  line-height: var(--leading-normal);
  background: var(--color-bg);
  color: var(--color-text);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

:focus-visible {
  outline: 2px solid var(--color-accent);
  outline-offset: 2px;
  border-radius: var(--radius-sm);
}

/* Shell layout */
.app-shell {
  --sidebar-w: var(--sidebar-w-expanded);
  display: grid;
  grid-template-columns: var(--sidebar-w) minmax(0, 1fr);
  min-height: 100vh;
  transition: grid-template-columns var(--dur) var(--ease);
}
.app-shell.is-collapsed { --sidebar-w: var(--sidebar-w-collapsed); }
/* On mobile the sidebar is fixed/off-canvas, so content takes the full width */
.app-shell.is-mobile { grid-template-columns: minmax(0, 1fr); }

/* min-width: 0 stops wide tables from stretching the grid */
.app-main { min-width: 0; display: flex; flex-direction: column; }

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
.topbar-title {
  font-size: var(--text-sm);
  font-weight: 600;
  color: var(--color-text-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.topbar-actions { margin-left: auto; display: flex; align-items: center; gap: var(--space-2); }
.topbar-icon-btn {
  display: grid;
  place-items: center;
  width: 36px;
  height: 36px;
  margin-left: calc(var(--space-2) * -1);
  border: 0;
  border-radius: var(--radius-sm);
  background: transparent;
  color: var(--color-text);
  cursor: pointer;
}
.topbar-icon-btn:hover { background: var(--color-surface-muted); }

.main-content {
  flex: 1;
  width: 100%;
  padding: var(--page-padding);
}
@media (max-width: 767px) {
  :root { --page-padding: var(--space-4); }
}

h1, h2, h3, h4 { line-height: var(--leading-tight); }

/* Page header */
.page-header {
  margin-bottom: var(--section-gap);
}
.page-header h2 {
  font-size: var(--text-lg);
  font-weight: 600;
  color: var(--color-text);
  letter-spacing: -0.01em;
}
.page-header p {
  margin-top: var(--space-1);
  color: var(--color-text-muted);
  font-size: var(--text-sm);
}

/* KPI tiles */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: var(--grid-gap);
  margin-bottom: var(--section-gap);
}
.stat-card {
  position: relative;
  background: var(--color-surface);
  padding: var(--card-padding);
  border-radius: var(--radius-md);
  border: 1px solid var(--color-border);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
  transition: border-color var(--dur) var(--ease), box-shadow var(--dur) var(--ease);
}
.stat-card:hover {
  border-color: var(--color-border-strong);
  box-shadow: var(--shadow-md);
}
/* Status accent bar */
.stat-card::before {
  content: "";
  position: absolute;
  inset: 0 0 auto 0;
  height: 3px;
  background: var(--stat-accent, transparent);
}
.stat-card.success { --stat-accent: var(--color-success); }
.stat-card.warning { --stat-accent: var(--color-warning); }
.stat-card.danger  { --stat-accent: var(--color-danger); }
.stat-card.info    { --stat-accent: var(--color-info); }

.stat-label {
  color: var(--color-text-muted);
  font-size: var(--text-xs);
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}
.stat-value {
  margin-top: var(--space-1);
  font-size: var(--text-xl);
  font-weight: 600;
  color: var(--color-text);
  letter-spacing: -0.02em;
  font-variant-numeric: tabular-nums;
}
/* Values keep the neutral color; the accent bar carries the status */

/* Cards */
.card {
  background: var(--color-surface);
  border-radius: var(--radius-md);
  padding: var(--card-padding);
  border: 1px solid var(--color-border);
  box-shadow: var(--shadow-sm);
  margin-bottom: var(--grid-gap);
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--space-3);
  margin: calc(var(--card-padding) * -1) calc(var(--card-padding) * -1) var(--card-padding);
  padding: var(--space-3) var(--card-padding);
  border-bottom: 1px solid var(--color-border);
}
.card-title {
  font-size: var(--text-md);
  font-weight: 600;
  color: var(--color-text);
}

/* Tables */
.table-container {
  overflow-x: auto;
}
table {
  width: 100%;
  border-collapse: collapse;
  font-size: var(--text-sm);
}
thead {
  background: var(--color-surface-muted);
  border-top: 1px solid var(--color-border);
  border-bottom: 1px solid var(--color-border);
}
th {
  text-align: left;
  height: 36px;
  padding: 0 var(--table-cell-px);
  font-weight: 600;
  color: var(--color-text-muted);
  font-size: var(--text-xs);
  text-transform: uppercase;
  letter-spacing: 0.04em;
  white-space: nowrap;
}
td {
  /* height acts as a minimum on table cells, so wrapped content still grows the row */
  height: var(--table-row-h);
  padding: 0 var(--table-cell-px);
  border-top: 1px solid var(--color-border);
  color: var(--color-text);
  font-size: var(--text-sm);
  font-variant-numeric: tabular-nums;
}
tbody tr:first-child td { border-top: none; }
tbody tr {
  transition: background-color var(--dur) var(--ease);
}
tbody tr:hover {
  background: var(--color-surface-muted);
}
td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; }

/* Badges: soft background, strong text, pill shape */
.badge {
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  height: 22px;
  padding: 0 var(--space-2);
  border-radius: var(--radius-full);
  font-size: var(--text-xs);
  font-weight: 500;
  line-height: 1;
  white-space: nowrap;
  background: var(--color-surface-muted);
  color: var(--color-text-muted);
}
.badge.success,
.badge.increasing { background: var(--color-success-soft); color: var(--color-success-text); }
.badge.warning,
.badge.medium     { background: var(--color-warning-soft); color: var(--color-warning-text); }
.badge.danger,
.badge.decreasing,
.badge.high       { background: var(--color-danger-soft);  color: var(--color-danger-text); }
.badge.info,
.badge.low        { background: var(--color-info-soft);    color: var(--color-info-text); }
.badge.stable     { background: var(--color-surface-muted); color: var(--color-text-muted); }

/* States */
.loading {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  min-height: 160px;
  padding: var(--space-8);
  border: 1px dashed var(--color-border-strong);
  border-radius: var(--radius-md);
  color: var(--color-text-muted);
  font-size: var(--text-sm);
  text-align: center;
}
.error {
  background: var(--color-danger-soft);
  border: 1px solid #fecaca;
  color: var(--color-danger-text);
  padding: var(--space-4);
  border-radius: var(--radius-md);
  margin: var(--space-4) 0;
  font-size: var(--text-sm);
}
</style>
