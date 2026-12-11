/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./templates/**/*.html",
    "./apps/**/templates/**/*.html",
  ],
  safelist: [
    {
      pattern: /^vault-/,
    },
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          DEFAULT: "#ad563d",
          dark: "#873f2d",
          light: "#f6e5dc",
        },
        ink: "#292b32",
      },
    },
  },
  plugins: [],
};
