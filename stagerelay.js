/* Concert display remote, second route (Mat 12/9): plain HTTPS through ntfy.sh, for when the phone and the board can't
   reach each other over PeerJS/WebRTC (phone on cell data + school firewall blocking the TURN relay on port 3478).
   Board listens on <topic>-c (commands) and posts the state to <topic>-s; the phone does the opposite.
   ?peerfake=1 = BroadcastChannel stand-in for tests (no internet). Messages are small JSON strings (< 4 KB). */
window.STAGERELAY = (function () {
  "use strict";
  var FAKE = /[?&]peerfake=1\b/.test(location.search);
  var HOST = "https://ntfy.sh/";
  var SALT = "wl7q";                                   // keeps the topic from being just a 4-letter word
  function topic(code, kind) { return "ravenband-stage-v1-" + SALT + "-" + String(code).toLowerCase() + "-" + kind; }

  // subscribe: cb(obj) for every JSON message; onState("open"|"error") for the connection
  function sub(code, kind, cb, onState) {
    var t = topic(code, kind);
    if (FAKE) {
      var bc = new BroadcastChannel("relayfake-" + t);
      bc.onmessage = function (e) { try { cb(JSON.parse(e.data)); } catch (x) {} };
      setTimeout(function () { onState && onState("open"); }, 5);
      return { close: function () { bc.close(); } };
    }
    if (!window.EventSource) { onState && onState("error"); return { close: function () {} }; }
    var es = new EventSource(HOST + t + "/sse");
    es.onopen = function () { onState && onState("open"); };
    es.onerror = function () { onState && onState("error"); };          // EventSource keeps retrying on its own
    es.onmessage = function (e) {
      try { var m = JSON.parse(e.data); if (m && m.event === "message" && m.message) cb(JSON.parse(m.message)); } catch (x) {}
    };
    return { close: function () { es.close(); } };
  }
  function pub(code, kind, obj) {
    var t = topic(code, kind), body = JSON.stringify(obj);
    if (FAKE) { var bc = new BroadcastChannel("relayfake-" + t); bc.postMessage(body); bc.close(); return; }
    try { fetch(HOST + t, { method: "POST", body: body, cache: "no-store" }).catch(function () {}); } catch (e) {}
  }
  return { sub: sub, pub: pub, FAKE: FAKE };
})();
