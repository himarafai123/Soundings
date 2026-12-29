document.querySelectorAll("[data-open]").forEach((button) => {
  button.onclick = () =>
    document.getElementById(button.dataset.open).showModal();
});
document.querySelectorAll(".close,.cancel").forEach((button) => {
  button.onclick = () => button.closest("dialog").close();
});
setTimeout(() => document.querySelector(".toast")?.remove(), 3200);
