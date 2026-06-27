# Sellos publicados

Un archivo por partido: `match-<número de partido>.json` (los números 1–104 del
Mundial 2026).

- Se **añaden**, nunca se editan. Un sello ya publicado no se modifica jamás.
- Si un partido se reabre y se vuelve a sellar de forma legítima, se añade un
  archivo nuevo `match-<n>.r2.json` (`r3`, …) y el motivo queda en el mensaje
  del commit. El historial completo permanece visible en git.

El formato de cada archivo está definido en [../SPEC.md](../SPEC.md).
