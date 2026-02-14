import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        surface: {
          DEFAULT: "#0f1117",
          1: "#161822",
          2: "#1c1f2e",
          3: "#252839",
        },
        accent: {
          DEFAULT: "#2dd4bf",
          dim: "#1a9e8f",
          glow: "#5eead4",
        },
        border: {
          DEFAULT: "#2a2d3e",
          active: "#3b3f54",
        },
      },
      fontFamily: {
        sans: ['"Inter"', "system-ui", "sans-serif"],
        mono: ['"JetBrains Mono"', '"Fira Code"', "monospace"],
      },
    },
  },
  plugins: [],
} satisfies Config;
