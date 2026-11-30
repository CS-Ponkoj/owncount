// On narrow screens the guide list starts folded, so the article comes first. Without JS it stays open.
(function () {
  var d = document.querySelector(".docs-nav details");
  if (d && window.matchMedia && window.matchMedia("(max-width: 960px)").matches) d.removeAttribute("open");
})();

// The one animation on the site: the home page's "Today's closing" card closes its locations one by one.
// Without JavaScript, or with reduced motion, the card simply shows the finished day.
(function () {
  var card = document.querySelector("[data-closing]");
  if (!card || !window.matchMedia || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  var rows = card.querySelectorAll(".rows li");
  var bars = card.querySelectorAll(".bar span");
  var count = card.querySelector("[data-count]");
  var done = [];
  rows.forEach(function (li, i) {
    var pill = li.querySelector(".pill");
    done.push({ pill: pill, text: pill.textContent });
    pill.className = "pill wait";
    pill.textContent = "Not started";
  });
  bars.forEach(function (b) { b.classList.remove("on"); });
  count.textContent = "0";
  card.classList.add("play");

  function closeOne(i) {
    if (i >= rows.length) { card.classList.add("shown"); return; }
    bars[i].classList.add("on");
    done[i].pill.className = "pill done";
    done[i].pill.textContent = done[i].text;
    count.textContent = String(i + 1);
    setTimeout(function () { closeOne(i + 1); }, 520);
  }
  function start() { setTimeout(function () { closeOne(0); }, 450); }

  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      if (entries[0].isIntersecting) { io.disconnect(); start(); }
    }, { threshold: 0.5 });
    io.observe(card);
  } else { start(); }
})();
