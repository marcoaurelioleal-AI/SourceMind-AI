/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#17211b",
        moss: "#34513f",
        leaf: "#4f7b5d",
        mint: "#d9efe0",
        paper: "#f7f5ef",
        line: "#dedbd0",
        amber: "#c7832b"
      },
      boxShadow: {
        panel: "0 18px 50px rgba(23, 33, 27, 0.08)"
      }
    }
  },
  plugins: []
};
