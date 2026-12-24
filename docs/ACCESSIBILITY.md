# CineMatch Accessibility (WCAG 2.1 AA)

CineMatch is designed for keyboard-only and assistive-technology navigation:

- **Skip Navigation**: `.cm-skip-link` jumps directly to `#main-content`.
- **Keyboard Navigation**: Tabs (`a11y.js`), autocomplete combobox (`autocomplete.js`), and rating controls support full keyboard operation (`ArrowLeft`, `ArrowRight`, `ArrowUp`, `ArrowDown`, `Escape`, `Enter`).
- **Focus Visibility**: `:focus-visible` outlines (`2px solid`) across all interactive elements (`static/css/a11y.css`).
- **ARIA Live Announcements**: `#cm-aria-live` announces asynchronous saves, deletions, errors, and list updates to screen readers.
- **Reduced Motion**: `@media (prefers-reduced-motion: reduce)` disables non-essential animations and transitions.
