// ===============================
// Loader Animation
// ===============================
function startLoading() {
  let loader = document.getElementById("loader");
  let bar = document.getElementById("bar");

  if (!loader || !bar) return;

  loader.style.display = "block";
  bar.style.width = "0%";

  let width = 0;
  let interval = setInterval(() => {
    width += 10;
    bar.style.width = width + "%";

    if (width >= 90) {
      clearInterval(interval);
    }
  }, 300);
}

// ===============================
// Theme Toggle (Dark / Light)
// ===============================
function toggleTheme() {
  document.body.classList.toggle("dark");

  let icon = document.getElementById("themeIcon");
  if (!icon) return;

  if (document.body.classList.contains("dark")) {
    icon.textContent = "🌞";
    localStorage.setItem("theme", "dark");
  } else {
    icon.textContent = "🌙";
    localStorage.setItem("theme", "light");
  }
}

// ===============================
// Load Theme on Startup
// ===============================
window.onload = function () {
  let savedTheme = localStorage.getItem("theme");

  if (savedTheme === "dark") {
    document.body.classList.add("dark");
    let icon = document.getElementById("themeIcon");
    if (icon) icon.textContent = "🌞";
  }
};
