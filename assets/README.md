# Shared night mode

Every HTML page loads `theme.js` early in its head and `theme.css` after its own
styles. One `gate-notes-theme` preference is shared across pages and tabs. With
no saved choice, the theme follows the operating system. Storage failures do not
disable the toggle.

For a new subject page, add these paths relative to that page:

```html
<!-- Immediately after the charset declaration -->
<script src="../assets/theme.js"></script>
<!-- After the page's own styles, before </head> -->
<link rel="stylesheet" href="../assets/theme.css">
```

The script adds an accessible toggle to `.topbar-meta`, `.topbar-actions`, or
`.topbar`. An existing button can opt in with `data-theme-toggle`.

Use the shared semantic variables (`--ink`, `--muted`, `--paper`, `--page`,
`--line`, `--soft`, `--blue`) for new components. Existing fixed colors use
`var(--night-ROLE-COLOR, ORIGINAL)` to keep their light appearance; the shared
stylesheet provides their dark counterparts. Embedded SVG artwork keeps its
original palette. Dark colors apply only on screens, leaving printing light.
