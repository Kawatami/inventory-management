import { ref, computed, watch } from 'vue'

const STORAGE_KEY = 'app-sidebar-collapsed'
// Below RAIL the sidebar is forced to icons only; below DRAWER it becomes off-canvas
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

  // matchMedia fires only when a breakpoint is crossed, unlike resize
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

  // Collapsed on medium screens always; on wide screens only if the user chose it.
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
