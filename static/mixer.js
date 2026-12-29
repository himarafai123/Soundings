import { Player } from "./audio.js";
const $ = (selector) => document.querySelector(selector);
const channels = [...document.querySelectorAll(".channel")];
const icons = {
  rain: "cloud-rain",
  birds: "bird",
  wind: "wind",
  ocean: "waves",
  fire: "flame",
  crickets: "bug",
};
const catalog = JSON.parse($("#catalog").textContent);
const player = new Player();
let scene,
  playing = false,
  deadline = 0;
const play = $("#play");
const status = $("#status");
function state() {
  return {
    scene,
    levels: Object.fromEntries(
      channels.map((el) => [el.dataset.key, +el.querySelector("input").value]),
    ),
  };
}
function adjust(el, value) {
  const key = el.dataset.key;
  const input = el.querySelector("input");
  input.value = value;
  input.style.setProperty("--level", input.value + "%");
  el.querySelector("output").textContent = input.value + "%";
  el.classList.toggle("silent", !value);
  el.querySelector(".mute").setAttribute(
    "aria-label",
    (value ? "Mute " : "Unmute ") + el.querySelector("label").textContent,
  );
  el.querySelector("use").setAttribute("href", "#i-" + icons[key]);
  if (value) el.dataset.last = value;
  player.volume(key, value);
  status.textContent = "";
}
function choose(key, levels) {
  scene = key;
  const [name, place, defaults] = catalog[key];
  $("#scene").textContent = name;
  $("#location").textContent = place;
  document
    .querySelectorAll("[data-art]")
    .forEach((img) => img.classList.toggle("current", img.dataset.art === key));
  channels.forEach((el, index) => {
    el.dataset.last = defaults[index] || 40;
    adjust(el, levels?.[el.dataset.key] ?? defaults[index]);
  });
}
channels.forEach((el) => {
  const input = el.querySelector("input");
  input.oninput = () => adjust(el, +input.value);
  el.querySelector("button").onclick = () =>
    adjust(el, +input.value ? 0 : +el.dataset.last);
});
document.querySelectorAll("[data-scene]").forEach((button) => {
  button.onclick = () => {
    choose(button.dataset.scene);
    $("#scenes").close();
  };
});
$("#reset").onclick = () => choose(scene);
async function toggle() {
  if (play.disabled) return;
  play.disabled = true;
  status.textContent = "";
  try {
    if (playing) {
      deadline = 0;
      await player.pause();
    } else {
      if (!Object.values(state().levels).some(Boolean)) {
        status.textContent = "Raise a sound level to start listening.";
        return;
      }
      play.querySelector("span").textContent = "Loading";
      await player.play(channels);
    }
    playing = !playing;
  } catch {
    status.textContent =
      "Audio could not start. Check your connection and try again.";
  } finally {
    play.disabled = false;
    document.body.classList.toggle("playing", playing);
    play.querySelector("span").textContent = playing ? "Pause mix" : "Play mix";
    play
      .querySelector("use")
      .setAttribute("href", playing ? "#i-pause" : "#i-play");
  }
}
play.onclick = toggle;
function tick() {
  if (!deadline) {
    $("#clock").textContent = "Sleep timer";
    return;
  }
  const left = Math.max(0, Math.ceil((deadline - Date.now()) / 1000));
  $("#clock").textContent =
    Math.floor(left / 60) + ":" + String(left % 60).padStart(2, "0");
  if (left <= 10) player.fade(left / 10);
  if (!left && playing && !play.disabled) toggle();
}
setInterval(tick, 500);
document.addEventListener("visibilitychange", tick);
document.querySelectorAll("[data-time]").forEach((button) => {
  button.onclick = async () => {
    $("#timer").close();
    const minutes = +button.dataset.time;
    if (minutes && !playing) await toggle();
    deadline = minutes && playing ? Date.now() + minutes * 60000 : 0;
    if (playing) player.fade(1);
    tick();
  };
});
const form = $("#save form");
if (form) {
  form.onsubmit = (event) => {
    const { scene, levels } = state();
    if (!Object.values(levels).some(Boolean)) {
      event.preventDefault();
      $("#save").close();
      status.textContent = "Raise a sound level before saving.";
      return;
    }
    form.elements.scene.value = scene;
    form.elements.levels.value = JSON.stringify(levels);
  };
}
document.querySelectorAll(".remember").forEach((link) => {
  link.onclick = () => {
    try {
      sessionStorage.setItem("pendingMix", JSON.stringify(state()));
    } catch {
      status.textContent = "Storage unavailable.";
    }
  };
});
const saved = JSON.parse($("#initial").textContent);
choose(saved?.scene || "ella", saved?.levels);
if (form && $(".errorlist")) {
  try {
    choose(form.elements.scene.value, JSON.parse(form.elements.levels.value));
  } catch {
    choose("ella");
  }
  $("#save").showModal();
} else if (form && !saved) {
  try {
    const pending = JSON.parse(sessionStorage.getItem("pendingMix"));
    sessionStorage.removeItem("pendingMix");
    if (pending) {
      choose(pending.scene, pending.levels);
      $("#save").showModal();
    }
  } catch {
    choose("ella");
  }
}
