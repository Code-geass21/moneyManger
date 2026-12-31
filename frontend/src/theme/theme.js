export function applyThemeSettings({ theme_mode = "dark", accent_color = "#ef5350" } = {}) {
  const root = document.documentElement;
  if (theme_mode === "system") {
    const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
    root.dataset.theme = prefersDark ? "dark" : "light";
  } else {
    root.dataset.theme = theme_mode;
  }
  if (accent_color) {
    root.style.setProperty("--mm-expense", accent_color);
  }
}
