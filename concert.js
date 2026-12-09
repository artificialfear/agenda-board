/* ===================== CONCERT DAY SCREEN (2.41.0, Mat 12/9) =====================
   On a concert date (Board Settings "Concert dates", the same row the welcome banner uses) every band class sees a
   Concert Day screen in place of its agenda slide, all class long:
   - left: tonight's times for every band (this class's band in gold), where, what to wear, what to bring
   - right: Mat's concert-day rule (no questions for Mr. G; ask yourself the five questions first, "ask three" peers)
   Pack-up, closing scores, class jobs, the timer and 💺 Seats still open on top of it (they sit higher).
   📋 Agenda (bottom-left) flips this class back to its agenda slide; 🎺 Concert brings the Concert Day screen back.
   That choice is in memory only and lasts until the class changes.
   Not on the Club slide or the welcome screen (the welcome screen has its own "TODAY: …" banner from season.js).
   Board Settings rows (blank = that part is left out):
     "Concert times"   Band | arrive | perform, one band per line or separated by ;
                       e.g. 6th Grade Bands | 5:30 PM | 6:00 PM; 7th Grade Band | 6:15 PM | 6:30 PM; 8th Grade Band | 6:45 PM | 7:00 PM
     "Concert place"   e.g. STEM Gym · enter through J Hall (by the gym)
     "Concert attire"  e.g. Band polo · black pants or skirt · black belt · black shoes and socks
     "Concert bring"   e.g. Instrument, accessories and your music
     "Concert screen"  Off = no Concert Day screen (the welcome banner stays). Blank/On = on.
   Uses window.__board (index.html) and window.__agendaBoard.shown(). */
(function () {
  "use strict";
  var B = window.__board;
  if (!B) return;

  // Which grade's row to light up for each block (row label must contain the grade, e.g. "7th Grade Band").
  var BLOCK_GRADE = { "1st": "8th", "2nd": "", "3rd": "7th", "4th": "7th", "5th": "", "6th": "6th", "7th": "6th" };
  var RULE = {
    head: "Concert Day Rule: No Questions for Mr. G",
    sub: "Ask three before me!",
    lead: "Before you ask me a question, ask yourself:",
    items: [
      "Is it an <b>emergency</b>?",
      "Have I asked <b>three of my peers</b> first?",
      "Have I looked in my <b>binder, book, or Band Handbook</b> for the answer?",
      "Have I looked through my <b>emails from Mr. G</b> for the answer?",
      "Is this a <b>“what if”</b> question? (I do not accept these questions.)"
    ],
    end: "After this, and <b>ONLY</b> after this, you may ask me a question."
  };

  var el = document.getElementById("concert"), btn = document.getElementById("btnConcert");
  if (!el || !btn) return;
  var hidden = null;          // block whose Concert Day screen was flipped to the agenda slide (memory only)
  var painted = "";

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; });
  }

  // "12/9 Winter Concert; 3/12/2027 Spring Concert" → today's label, or null
  function todayLabel(d, text) {
    var parts = String(text || "").split(/[;\n]+/);
    for (var i = 0; i < parts.length; i++) {
      var m = parts[i].trim().match(/^(\d{1,2})\/(\d{1,2})(?:\/(\d{2,4}))?\s*(.*)$/);
      if (!m) continue;
      var y = m[3] ? (+m[3] < 100 ? 2000 + (+m[3]) : +m[3]) : null;
      if (+m[1] === d.getMonth() + 1 && +m[2] === d.getDate() && (y === null || y === d.getFullYear())) return m[4].trim() || "Band Concert";
    }
    return null;
  }

  // "6th Grade Bands | 5:30 PM | 6:00 PM; ..." → [{band, arrive, perform}]
  function parseTimes(text) {
    return String(text || "").split(/[;\n]+/).map(function (r) {
      var c = r.split("|").map(function (x) { return x.trim(); });
      return { band: c[0] || "", arrive: c[1] || "", perform: c[2] || "" };
    }).filter(function (r) { return r.band; });
  }

  function info() {
    var s = B.settings(), d = B.now();
    var label = todayLabel(d, s.concerts);
    if (!label || /^off$/i.test(String(s.concertScreen || "").trim())) return null;
    return { label: label, times: parseTimes(s.concertTimes), place: s.concertPlace || "", attire: s.concertAttire || "",
             bring: s.concertBring || "" };
  }

  // The class block on screen (not Club, not welcome), or null
  function classOnScreen() {
    var sh = B.shown();
    return sh && sh.key && sh.key !== "welcome" && !sh.club ? sh.key : null;
  }

  function paint(c, blk) {
    var g = BLOCK_GRADE[blk] || "";
    var key = JSON.stringify([c, blk]);
    if (key === painted) return;
    painted = key;
    var rows = c.times.map(function (r) {
      var mine = g && r.band.toLowerCase().indexOf(g) >= 0;
      return "<tr" + (mine ? ' class="mine"' : "") + "><td>" + esc(r.band) + (mine ? ' <span class="c-you">YOU</span>' : "") +
        "</td><td>" + esc(r.arrive) + "</td><td>" + esc(r.perform) + "</td></tr>";
    }).join("");
    var line = function (icon, lab, val) {
      return val ? '<div class="c-line"><span class="c-ic">' + icon + '</span><span class="c-lab">' + lab + "</span><span>" + esc(val) + "</span></div>" : "";
    };
    el.innerHTML =
      '<div class="c-head"><img src="assets/raven-logo.png?v=1.1.0" alt=""><div><div class="c-kick">CONCERT DAY · TONIGHT</div>' +
      '<div class="c-title">' + esc(c.label) + "</div></div></div>" +
      '<div class="c-body">' +
        '<div class="c-card c-info">' +
          (rows ? '<div class="c-h">⏰ Tonight’s Times</div><table class="c-times"><thead><tr><th>Band</th><th>Arrive</th><th>Perform</th></tr></thead><tbody>' +
                  rows + "</tbody></table>" : "") +
          line("📍", "Where", c.place) + line("👕", "Wear", c.attire) + line("🎒", "Bring", c.bring) +
        "</div>" +
        '<div class="c-card c-rule"><div class="c-h">🚫 ' + esc(RULE.head) + '</div><div class="c-sub">' + esc(RULE.sub) + "</div>" +
          '<div class="c-lead">' + esc(RULE.lead) + "</div><ol>" + RULE.items.map(function (t) { return "<li>" + t + "</li>"; }).join("") + "</ol>" +
          '<div class="c-end">' + RULE.end + "</div>" +
        "</div>" +
      "</div>";
  }

  function sync() {
    var c = info(), blk = classOnScreen();
    if (hidden && hidden !== blk) hidden = null;                    // a new class starts on the Concert Day screen again
    var can = !!(c && blk), on = can && hidden !== blk;
    if (on) paint(c, blk);
    el.classList.toggle("open", on);
    document.body.classList.toggle("on-concert", on);
    document.body.classList.toggle("has-concert", can);
    btn.textContent = on ? "📋 Agenda" : "🎺 Concert";
    btn.setAttribute("aria-label", on ? "Show this class's agenda slide" : "Show the Concert Day screen");
  }

  btn.onclick = function () {
    var blk = classOnScreen();
    hidden = hidden === blk ? null : blk;
    sync();
    if (!hidden && window.slideJobsSync) window.slideJobsSync();
  };

  window.concertSync = sync;
  window.__concert = {
    state: function () {
      return { open: el.classList.contains("open"), can: document.body.classList.contains("has-concert"), hidden: hidden,
               btn: btn.textContent, text: el.textContent, mine: (el.querySelector("tr.mine td") || {}).textContent || "" };
    },
    todayLabel: todayLabel, parseTimes: parseTimes
  };
  sync();
  setInterval(sync, 5000);
})();
