// The TWP signature as video tokens — the single source of truth for the look.
// Mirrors ux-foundations/signature.css so video matches the UI.
export const twp = {
  canvas: "#FFFFFF",
  ink1: "#0A0A0A",
  ink2: "#3A3A3A",
  accent: "#2563EB",
  border: "rgba(0,0,0,0.10)",
  // dark billboard variant (intros/outros read better dark)
  darkCanvas: "#0B0D10",
  darkInk: "#F5F7FA",
  darkAccent: "#3B82F6",
  // motion — ties to ux-craft/ux-web-motion: snappy, ease-out, under ~300ms
  spring: { damping: 200, stiffness: 120, mass: 0.6 },
  fontFamily: "Inter, system-ui, sans-serif",
} as const;
