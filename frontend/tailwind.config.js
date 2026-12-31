/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        surface: {
          bg: "var(--mm-bg)",
          card: "var(--mm-card)",
          elevated: "var(--mm-elevated)",
          border: "var(--mm-border)",
        },
        accent: {
          expense: "var(--mm-expense)",
          income: "var(--mm-income)",
          transfer: "var(--mm-transfer)",
        },
      },
    },
  },
  plugins: [],
};
