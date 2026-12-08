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

  // UI
  menu:          ['M4 6h16', 'M4 12h16', 'M4 18h16'],
  close:         ['M6 6l12 12', 'M18 6L6 18'],
  chevronsLeft:  ['M11 17l-5-5 5-5', 'M18 17l-5-5 5-5'],
  chevronsRight: ['M13 17l5-5-5-5', 'M6 17l5-5-5-5']
}
