/**
 * TWP signature — Tailwind preset. Same tokens as signature.css, as Tailwind
 * scales, so utilities (bg-canvas, text-muted, rounded-card, …) carry the
 * signature. Drop signature.css in too (it defines the CSS variables this maps
 * to) and switch themes with <html data-theme="light|dark">.
 *
 * TAILWIND v3 (this file's native form):
 *   // tailwind.config.js
 *   module.exports = { presets: [require("./twp/tailwind.preset.js")],
 *                      content: ["./src/**\/*.{html,js,ts,jsx,tsx,vue,blade.php}"] }
 *
 * TAILWIND v4 (CSS-first — config moved into CSS). Two options:
 *   A) Keep this JS preset: in your main CSS add
 *        @import "tailwindcss";
 *        @config "./twp/tailwind.preset.js";   // loads this file in v4
 *        @source "../src";                     // replaces the `content` array
 *   B) Preferred — skip this file and map the tokens in an @theme block, since
 *      signature.css already defines every --twp-* variable:
 *        @import "tailwindcss";
 *        @import "./twp/signature.css";
 *        @theme {
 *          --color-canvas: var(--twp-canvas);
 *          --color-accent: var(--twp-accent);
 *          --radius-card: var(--twp-r-3);
 *          ...one line per token you want exposed as a utility...
 *        }
 *   signature.css (plain CSS variables) works unchanged in v3 and v4.
 */
module.exports = {
  theme: {
    extend: {
      colors: {
        canvas:   "var(--twp-canvas)",
        surface:  { 1: "var(--twp-surface-1)", 2: "var(--twp-surface-2)", 3: "var(--twp-surface-3)" },
        line:     "var(--twp-border)",
        "line-strong": "var(--twp-border-strong)",
        ink:      { 1: "var(--twp-text-1)", 2: "var(--twp-text-2)", 3: "var(--twp-text-3)" },
        accent:   { DEFAULT: "var(--twp-accent)", weak: "var(--twp-accent-weak)", ink: "var(--twp-accent-ink)" },
        danger:   "var(--twp-danger)",
        success:  "var(--twp-success)",
        warning:  "var(--twp-warning)",
      },
      fontFamily: {
        ui:   ["var(--twp-font-ui)"],
        mono: ["var(--twp-font-mono)"],
      },
      fontSize: { ui: ["13px", { letterSpacing: "-0.01em" }] },
      fontWeight: { reg: "400", med: "600" },
      spacing: {
        1: "4px", 2: "8px", 3: "12px", 4: "16px",
        5: "24px", 6: "32px", 7: "40px", 8: "64px",
      },
      height: { row: "32px", tap: "44px" },
      minHeight: { tap: "44px" },
      minWidth: { tap: "44px" },
      borderRadius: {
        1: "4px", 2: "8px", 3: "12px", 4: "16px", 5: "24px",
        badge: "4px", input: "8px", card: "12px", modal: "16px", panel: "24px",
      },
      transitionDuration: { fast: "80ms", base: "150ms", enter: "240ms", exit: "150ms" },
      transitionTimingFunction: {
        twp: "cubic-bezier(0.2,0,0,1)", "twp-in": "cubic-bezier(0.4,0,1,1)",
      },
      boxShadow: { twp: "var(--twp-shadow)", focus: "var(--twp-focus)" },
      ringColor: { accent: "var(--twp-accent)" },
    },
  },
  corePlugins: { /* keep defaults; the preset only extends the scale */ },
};
