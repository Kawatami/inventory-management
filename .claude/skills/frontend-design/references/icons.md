# Inline SVG nav icons

These are simple, original line icons drawn on a 24×24 grid: stroke only, `currentColor`, round caps and joins. Each icon is a list of path `d` strings, so one component can render any of them, and they inherit the sidebar's text color (muted, hover and active) for free.

Save this as `src/components/icons.js` (or the project's equivalent). Copy only the icons you need, plus the UI icons (`menu`, `close`, `chevronsLeft`, `chevronsRight`).

```js
// Inline SVG icon paths (24x24 grid, stroke-only). Render with stroke="currentColor"
// so icons follow the surrounding text color in every nav state.
export const icons = {
  // Navigation
  dashboard:  ['M3 3h7v9H3z', 'M14 3h7v5h-7z', 'M14 12h7v9h-7z', 'M3 16h7v5H3z'],
  inventory:  ['M21 8l-9-5-9 5 9 5 9-5z', 'M3 8v8l9 5 9-5V8', 'M12 13v8'],
  orders:     ['M9 3h6v3H9z', 'M7 4.5H5V21h14V4.5h-2', 'M9 11h6', 'M9 15h6', 'M9 19h3'],
  finance:    ['M3 7h16a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z', 'M3 7V6a2 2 0 0 1 2-2h11', 'M16 13.5h2'],
  trending:   ['M3 17l6-6 4 4 8-8', 'M15 7h6v6'],
  truck:      ['M2 5h12v11H2z', 'M14 9h4l3 3v4h-7', 'M4 18a2 2 0 1 0 4 0a2 2 0 1 0-4 0', 'M15 18a2 2 0 1 0 4 0a2 2 0 1 0-4 0'],
  reports:    ['M6 2h9l5 5v15H6z', 'M14 2v6h6', 'M9 13h6', 'M9 17h6'],
  barChart:   ['M4 20V10', 'M10 20V4', 'M16 20v-7', 'M22 20H2'],
  alert:      ['M10.3 3.9L1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z', 'M12 9v4', 'M12 17h.01'],
  users:      ['M9 11a4 4 0 1 0 0-8a4 4 0 1 0 0 8z', 'M2 21v-1a5 5 0 0 1 5-5h4a5 5 0 0 1 5 5v1', 'M16 3.5a4 4 0 0 1 0 7', 'M22 21v-1a5 5 0 0 0-3.5-4.8'],
  calendar:   ['M3 6h18v15H3z', 'M3 10h18', 'M8 3v4', 'M16 3v4'],
  tag:        ['M3 3h8l10 10-8 8L3 11z', 'M7.5 7.5h.01'],
  settings:   ['M4 6h9', 'M17 6h3', 'M15 4v4', 'M4 12h3', 'M11 12h9', 'M9 10v4', 'M4 18h11', 'M19 18h1', 'M17 16v4'],
  help:       ['M12 22a10 10 0 1 0 0-20a10 10 0 1 0 0 20z', 'M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3', 'M12 17h.01'],

  // UI
  menu:          ['M4 6h16', 'M4 12h16', 'M4 18h16'],
  close:         ['M6 6l12 12', 'M18 6L6 18'],
  chevronsLeft:  ['M11 17l-5-5 5-5', 'M18 17l-5-5 5-5'],
  chevronsRight: ['M13 17l5-5-5-5', 'M6 17l5-5-5-5'],
  search:        ['M11 18a7 7 0 1 0 0-14a7 7 0 1 0 0 14z', 'M21 21l-4.3-4.3'],
  bell:          ['M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9', 'M10.3 21a1.94 1.94 0 0 0 3.4 0'],
}
```

## Rendering

A tiny functional component keeps templates clean:

```vue
<!-- src/components/AppIcon.vue -->
<template>
  <svg
    :width="size" :height="size" viewBox="0 0 24 24"
    fill="none" stroke="currentColor" stroke-width="1.75"
    stroke-linecap="round" stroke-linejoin="round"
    aria-hidden="true" focusable="false"
  >
    <path v-for="d in paths" :key="d" :d="d" />
  </svg>
</template>

<script>
import { computed } from 'vue'
import { icons } from './icons'

export default {
  name: 'AppIcon',
  props: {
    name: { type: String, required: true },
    size: { type: [Number, String], default: 20 }
  },
  setup(props) {
    // Unknown names render nothing rather than throwing, so a typo can't break the nav
    const paths = computed(() => icons[props.name] || [])
    return { paths }
  }
}
</script>
```

The icons are decorative (`aria-hidden`), so the accessible name has to come from the link: from its visible label, or from an `aria-label` when the sidebar is collapsed.

## Picking icons for routes

Choose by what the page *does*, not by its title:

| Page is about | Icon |
|---|---|
| Overview, home, summary | `dashboard` |
| Stock, products, items, warehouse | `inventory` |
| Orders, purchase orders, requests | `orders` |
| Money, spending, billing, finance | `finance` |
| Forecast, demand, growth, trends | `trending` |
| Restocking, shipping, deliveries, logistics | `truck` |
| Reports, documents, exports | `reports` |
| Analytics, metrics | `barChart` |
| Backlog, issues, alerts, exceptions | `alert` |
| Customers, team, people | `users` |

If nothing fits, use `tag` or `barChart` rather than inventing a new drawing. If you do need a new icon, keep it on the same grid with the same stroke style.
