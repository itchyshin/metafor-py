/* pydata-like.js : phone menu, "More" menu, Ctrl+K search, copy buttons on code blocks,
   section-nav fold on narrow screens, "On this page" highlight.
   The light/dark toggle itself is inline on the button (same key "mf-theme" as the pkgport theme). */
(function () {
  "use strict";
  var narrow = window.matchMedia ? window.matchMedia("(max-width: 59.99rem)") : { matches: false };

  // phone menu
  var header = document.querySelector(".navbar");
  var btn = document.querySelector(".nav-menu");
  if (header && btn) {
    btn.addEventListener("click", function () {
      var open = header.classList.toggle("menu-open");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      btn.setAttribute("aria-label", open ? "Close the site menu" : "Open the site menu");
    });
  }

  // "More" menu in the navbar
  var more = document.querySelector(".nav-more");
  if (more) {
    var mb = more.querySelector(".nav-more-btn");
    var setMore = function (open) { more.classList.toggle("open", open); mb.setAttribute("aria-expanded", open ? "true" : "false"); };
    mb.addEventListener("click", function (e) { e.stopPropagation(); setMore(!more.classList.contains("open")); });
    document.addEventListener("click", function (e) { if (!more.contains(e.target)) { setMore(false); } });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && more.classList.contains("open")) { setMore(false); mb.focus(); } });
  }

  // Ctrl+K / Cmd+K focuses the search box
  var q = document.getElementById("nav-search");
  if (q) {
    var kbd = document.querySelector(".search-kbd");
    if (kbd && /Mac|iPhone|iPad/.test(navigator.platform || "")) { kbd.textContent = "⌘K"; }
    document.addEventListener("keydown", function (e) {
      if ((e.ctrlKey || e.metaKey) && (e.key === "k" || e.key === "K")) { e.preventDefault(); q.focus(); q.select(); }
    });
  }

  // copy buttons on code blocks: highlighted blocks, signatures, tab panels, pre.code, and a plain <pre> (plot scripts).
  // Output blocks (pre.out) and docstrings carry a class and are left alone.  The button says "Copy" / "Copied";
  // when the clipboard call is refused the text is copied the old way, and the result is announced to screen readers.
  var live = null;
  function announce(msg) {
    if (!live) {
      live = document.createElement("span"); live.className = "visually-hidden"; live.setAttribute("role", "status"); live.setAttribute("aria-live", "polite");
      document.body.appendChild(live);
    }
    live.textContent = ""; setTimeout(function () { live.textContent = msg; }, 30);
  }
  function fallbackCopy(txt) {
    var ta = document.createElement("textarea");
    ta.value = txt; ta.setAttribute("readonly", ""); ta.style.position = "fixed"; ta.style.top = "-1000px";
    document.body.appendChild(ta); ta.select();
    var ok = false;
    try { ok = document.execCommand("copy"); } catch (e) {}
    document.body.removeChild(ta);
    return ok;
  }
  var blocks = document.querySelectorAll(".content div.highlight, .content pre.py-sig, .content .tabpanel > pre, .content pre.code, .content pre:not([class])");
  Array.prototype.forEach.call(blocks, function (el) {
    var pre = el.tagName === "PRE" ? el : el.querySelector("pre");
    if (!pre || el.querySelector(":scope > .copybtn")) { return; }
    if (el.tagName === "PRE" && (el.parentNode.classList.contains("copy-wrap") || (el.closest && el.closest("div.highlight")))) { return; }   // already has a button through its box
    var b = document.createElement("button");
    b.type = "button"; b.className = "copybtn"; b.setAttribute("aria-label", "Copy code"); b.title = "Copy code";
    b.innerHTML = '<svg aria-hidden="true" focusable="false" viewBox="0 0 16 16" width="14" height="14"><rect x="5.5" y="5.5" width="8" height="9" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M10.5 3.5V3a1.5 1.5 0 0 0-1.5-1.5H4A1.5 1.5 0 0 0 2.5 3v6.5A1.5 1.5 0 0 0 4 11h1.5" fill="none" stroke="currentColor" stroke-width="1.4"/></svg><span class="copybtn-text" aria-hidden="true">Copy</span>';
    var label = b.querySelector(".copybtn-text"), timer = null;
    function say(msg, cls) {
      b.classList.remove("copied", "failed"); b.classList.add(cls);
      label.textContent = msg; b.setAttribute("aria-label", msg); b.title = msg;
      announce(msg);
      clearTimeout(timer);
      timer = setTimeout(function () {
        b.classList.remove("copied", "failed"); label.textContent = "Copy"; b.setAttribute("aria-label", "Copy code"); b.title = "Copy code";
      }, 1800);
    }
    b.addEventListener("click", function () {
      var txt = pre.innerText.replace(/\n$/, "");
      var ok = function () { say("Copied", "copied"); };
      var no = function () { if (fallbackCopy(txt)) { ok(); } else { say("Not copied: select the text", "failed"); } };
      if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(txt).then(ok, no); } else { no(); }
    });
    // a <pre> cannot hold the button without it scrolling away, so wrap it
    var host = el;
    if (el.tagName === "PRE") {
      host = document.createElement("div");
      host.className = "copy-wrap";
      el.parentNode.insertBefore(host, el);
      host.appendChild(el);
    }
    host.classList.add("has-copy");
    host.appendChild(b);
  });

  // section navigation: open on wide screens, folded on narrow ones; not foldable on wide screens
  var sec = document.querySelector(".sec-nav");
  if (sec) {
    if (narrow.matches) { sec.open = false; }
    sec.querySelector("summary").addEventListener("click", function (e) {
      if (!narrow.matches) { e.preventDefault(); }
    });
    var cur = sec.querySelector("li li a.current, li li.current > a");
    if (cur && !narrow.matches) {
      var side = document.querySelector(".bd-sidebar");
      if (side && cur.offsetTop > side.clientHeight * 0.7) { side.scrollTop = cur.offsetTop - side.clientHeight / 3; }
    }
  }

  // "On this page": mark the section currently in view
  var links = Array.prototype.slice.call(document.querySelectorAll(".toc a[href^='#']"));
  if (!links.length || !window.requestAnimationFrame) { return; }
  var byId = {};
  links.forEach(function (a) { byId[decodeURIComponent(a.getAttribute("href").slice(1))] = a; });
  var targets = Object.keys(byId).map(function (id) { return document.getElementById(id); }).filter(Boolean);
  var ticking = false;
  function mark() {
    ticking = false;
    var best = targets[0];
    for (var i = 0; i < targets.length; i++) { if (targets[i].getBoundingClientRect().top <= 96) { best = targets[i]; } }
    links.forEach(function (a) { a.classList.remove("active"); a.removeAttribute("aria-current"); });
    if (best) { byId[best.id].classList.add("active"); byId[best.id].setAttribute("aria-current", "location"); }
  }
  window.addEventListener("scroll", function () { if (!ticking) { ticking = true; window.requestAnimationFrame(mark); } }, { passive: true });
  mark();
})();
