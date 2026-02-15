import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        surface: {
          DEFAULT: "var(--surface)",
          1: "var(--surface-1)",
          2: "var(--surface-2)",
          3: "var(--surface-3)",
        },
        accent: {
          DEFAULT: "var(--accent)",
          dim: "var(--accent-dim)",
          glow: "var(--accent-glow)",
        },
        "accent-2": {
          DEFAULT: "var(--accent-2)",
          dim: "var(--accent-2-dim)",
          glow: "var(--accent-2-glow)",
        },
        border: {
          DEFAULT: "var(--border)",
          active: "var(--border-active)",
        },
        fg: {
          DEFAULT: "var(--fg)",
          1: "var(--fg-1)",
          2: "var(--fg-2)",
          muted: "var(--fg-muted)",
        },
      },
      fontFamily: {
        sans: ['"Libre Baskerville"', '"Times New Roman"', "Times", "serif"],
        mono: ['"JetBrains Mono"', '"Fira Code"', "monospace"],
      },
      maxWidth: {
        thread: "42rem",
      },
      lineHeight: {
        "relaxed-plus": "1.75",   /* Perplexity's generous body line-height */
      },
    },
  },
  plugins: [],
} satisfies Config;

