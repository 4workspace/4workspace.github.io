(function () {
  "use strict";
  var root = document.documentElement;

  /* ---------- theme toggle ---------- */
  var toggle = document.querySelector(".theme-toggle");
  if (toggle) {
    toggle.addEventListener("click", function () {
      var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try { localStorage.setItem("theme", next); } catch (e) { /* storage unavailable */ }
    });
  }

  /* ---------- language switch: stay on the same section of the page ---------- */
  document.querySelectorAll(".lang a").forEach(function (a) {
    a.addEventListener("click", function (e) {
      if (a.hasAttribute("aria-current")) { e.preventDefault(); return; }
      var href = a.getAttribute("href");
      if (location.hash && href.indexOf("#") < 0) a.setAttribute("href", href + location.hash);
    });
  });

  /* ---------- playback speed (data-speed) ---------- */
  function setSpeed(v, s) {
    if (!(s > 0) || s === 1) return;
    v.defaultPlaybackRate = s;
    v.playbackRate = s;
  }
  document.querySelectorAll("video[data-speed]").forEach(function (v) {
    var s = parseFloat(v.getAttribute("data-speed"));
    setSpeed(v, s);
    v.addEventListener("loadedmetadata", function () { setSpeed(v, s); });
    v.addEventListener("play", function () { if (v.playbackRate !== s) setSpeed(v, s); });
  });

  /* ---------- hero video: muted autoplay loop, unless reduced motion ---------- */
  var heroFig = document.querySelector(".stage-hero.is-video");
  var heroVid = heroFig ? heroFig.querySelector("video") : null;
  var reduceMotion = !!(window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches);
  if (heroVid) {
    var sync = function () { heroFig.classList.toggle("is-paused", heroVid.paused); };
    heroVid.addEventListener("play", sync);
    heroVid.addEventListener("pause", sync);
    if (reduceMotion) {
      heroVid.removeAttribute("autoplay");
      heroVid.pause();
    } else {
      var p = heroVid.play();
      if (p && p.catch) p.catch(sync);
    }
    sync();
  }

  /* ---------- card / tile videos: preview on hover ---------- */
  document.querySelectorAll(".card video, .tile video").forEach(function (v) {
    var host = v.closest(".card, .tile");
    host.addEventListener("mouseenter", function () { v.play().catch(function () {}); });
    host.addEventListener("mouseleave", function () { v.pause(); });
  });

  /* ---------- lightbox ---------- */
  var dataEl = document.getElementById("media-data");
  var box = document.querySelector(".lightbox");
  if (!dataEl || !box) return;
  var items = JSON.parse(dataEl.textContent || "[]");
  if (!items.length) return;
  var stage = box.querySelector(".lb-stage");
  var cap = box.querySelector(".lb-cap");
  var count = box.querySelector(".lb-count");
  var index = 0;
  var opener = null;

  function render() {
    var m = items[index];
    stage.textContent = "";
    var el;
    if (m.type === "video") {
      el = document.createElement("video");
      el.src = m.src;
      el.controls = true;
      el.autoplay = true;
      el.playsInline = true;
      if (m.poster) el.poster = m.poster;
      if (m.speed && m.speed !== 1) {
        setSpeed(el, m.speed);
        el.addEventListener("loadedmetadata", function () { setSpeed(el, m.speed); });
      }
    } else {
      el = document.createElement("img");
      el.src = m.src;
      el.alt = m.caption || "";
      if (m.w) { el.width = m.w; el.height = m.h; }
    }
    stage.appendChild(el);
    cap.textContent = m.caption || "";
    count.textContent = (index + 1) + " / " + items.length;
    var multi = items.length > 1;
    box.querySelector(".lb-prev").hidden = !multi;
    box.querySelector(".lb-next").hidden = !multi;
  }

  var heroWasPlaying = false;

  function open(i, from) {
    index = i;
    opener = from || null;
    if (heroVid) { heroWasPlaying = !heroVid.paused; heroVid.pause(); }
    render();
    if (typeof box.showModal === "function") box.showModal(); else box.setAttribute("open", "");
    document.body.style.overflow = "hidden";
  }

  function close() {
    stage.textContent = "";
    if (box.open && typeof box.close === "function") box.close(); else box.removeAttribute("open");
  }

  function step(d) { index = (index + d + items.length) % items.length; render(); }

  box.addEventListener("close", function () {
    stage.textContent = "";
    document.body.style.overflow = "";
    if (heroVid && heroWasPlaying) { var r = heroVid.play(); if (r && r.catch) r.catch(function () {}); }
    if (opener) opener.focus();
  });
  box.querySelector(".lb-close").addEventListener("click", close);
  box.querySelector(".lb-prev").addEventListener("click", function () { step(-1); });
  box.querySelector(".lb-next").addEventListener("click", function () { step(1); });
  box.addEventListener("click", function (e) {
    if (e.target === box || e.target === stage) close();
  });
  box.addEventListener("keydown", function (e) {
    if (e.key === "ArrowLeft") step(-1);
    else if (e.key === "ArrowRight") step(1);
  });

  var startX = null;
  stage.addEventListener("touchstart", function (e) { startX = e.touches[0].clientX; }, { passive: true });
  stage.addEventListener("touchend", function (e) {
    if (startX === null) return;
    var dx = e.changedTouches[0].clientX - startX;
    if (Math.abs(dx) > 50) step(dx < 0 ? 1 : -1);
    startX = null;
  });

  document.querySelectorAll("[data-open]").forEach(function (el) {
    var i = parseInt(el.getAttribute("data-open"), 10);
    el.addEventListener("click", function () { open(i, el); });
    el.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(i, el); }
    });
  });
})();
