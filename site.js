// Small helpers for the OwnCount site. Everything works without JavaScript; this only adds comfort.
(function () {
  var narrow = window.matchMedia ? window.matchMedia("(max-width: 1060px)").matches : false;

  // Phone menu
  var btn = document.querySelector(".menu-btn"), nav = document.getElementById("site-menu");
  if (btn && nav) {
    btn.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    });
    nav.addEventListener("click", function (e) {
      if (e.target.closest("a")) { nav.classList.remove("open"); btn.setAttribute("aria-expanded", "false"); }
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("open")) { nav.classList.remove("open"); btn.setAttribute("aria-expanded", "false"); btn.focus(); }
    });
  }

  // On narrow screens the guide lists start folded, so the text comes first
  if (narrow) {
    document.querySelectorAll(".docs-nav details, .manual-toc details").forEach(function (d) { d.removeAttribute("open"); });
  }
  // Widening the window (or turning a tablet) opens the lists again, since wide screens have no Show button
  if (window.matchMedia) {
    var mq = window.matchMedia("(max-width: 1060px)");
    var reopen = function () { if (!mq.matches) document.querySelectorAll(".docs-nav details, .manual-toc details").forEach(function (d) { d.setAttribute("open", ""); }); };
    if (mq.addEventListener) mq.addEventListener("change", reopen); else if (mq.addListener) mq.addListener(reopen);
    window.addEventListener("resize", reopen);
  }
  // On wide screens the user guide's contents can't be folded
  document.querySelectorAll(".manual-toc summary").forEach(function (s) {
    s.addEventListener("click", function (e) { if (!window.matchMedia("(max-width: 1060px)").matches) e.preventDefault(); });
  });
  // Picking a section on a phone folds the contents again
  document.querySelectorAll(".manual-toc a").forEach(function (a) {
    a.addEventListener("click", function () {
      var d = a.closest("details");
      if (d && window.matchMedia("(max-width: 1060px)").matches) d.removeAttribute("open");
    });
  });

  // Print or save as PDF
  document.querySelectorAll("[data-print]").forEach(function (b) {
    b.addEventListener("click", function () { window.print(); });
  });

  // User guide: highlight the section being read in the contents
  var links = {};
  document.querySelectorAll(".manual-toc a[href^='#']").forEach(function (a) { links[a.getAttribute("href").slice(1)] = a; });
  var heads = Array.prototype.filter.call(document.querySelectorAll(".sheet h2[id], .sheet h3[id]"), function (h) { return links[h.id]; });
  if (heads.length && "IntersectionObserver" in window) {
    var current = null;
    function mark(id) {
      if (current === id) return;
      if (current && links[current]) links[current].classList.remove("active");
      current = id;
      var a = links[id];
      a.classList.add("active");
      var box = document.querySelector(".manual-toc");
      if (box && box.scrollHeight > box.clientHeight) {
        var top = a.offsetTop - box.clientHeight / 2;
        box.scrollTo({ top: top < 0 ? 0 : top });
      }
    }
    var io = new IntersectionObserver(function () {
      var best = null;
      heads.forEach(function (h) { if (h.getBoundingClientRect().top < 140) best = h; });
      mark((best || heads[0]).id);
    }, { rootMargin: "-80px 0px -60% 0px", threshold: [0, 1] });
    heads.forEach(function (h) { io.observe(h); });
  }
})();
