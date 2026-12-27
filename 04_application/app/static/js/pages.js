
const todayElement = document.querySelector("#today");

if (todayElement) {
  todayElement.textContent = new Date().toLocaleDateString("fa-IR", {
    weekday: "long",
    day: "numeric",
    month: "long"
  });
}

document.querySelector("#menuToggle")?.addEventListener("click", () => {
  document.querySelector("#sidebar")?.classList.toggle("open");
});

document.addEventListener("click", (event) => {
  const sidebar = document.querySelector("#sidebar");
  const toggle = document.querySelector("#menuToggle");

  if (
    window.innerWidth <= 850 &&
    sidebar?.classList.contains("open") &&
    !sidebar.contains(event.target) &&
    !toggle?.contains(event.target)
  ) {
    sidebar.classList.remove("open");
  }
});
