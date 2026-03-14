import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}"
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          50: "#f2f9f8",
          100: "#d8ece8",
          200: "#acd8d0",
          300: "#74beb3",
          400: "#499f95",
          500: "#317f78",
          600: "#276761",
          700: "#22544f",
          800: "#204340",
          900: "#1d3936"
        }
      }
    }
  },
  plugins: []
};

export default config;
