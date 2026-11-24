/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./App.{js,jsx,ts,tsx}",
    "./components/**/*.{js,jsx,ts,tsx}",
    "./screens/**/*.{js,jsx,ts,tsx}",
    "./services/**/*.{js,jsx,ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        background: "#0B1220",
        surface: "#0F172A",
        card: "#152136",
        cardAlt: "#1E293B",
        accentEmerald: "#34D399",
        accentCyan: "#22D3EE",
        accentYellow: "#FDE68A",
        accentRed: "#DC2626",
      },
    },
  },
  plugins: [],
};
