// Portrait ACK : outils d'animation communs aux deux films (copié dans chaque projet par tools/build.mjs).
// Tout est fonction du temps de la timeline : aucune horloge, aléatoire à graine fixe.
(function () {
  var K = (window.K = window.K || {});
  var NS = "http://www.w3.org/2000/svg";

  // aléatoire déterministe
  K.rng = function (seed) {
    var s = seed | 0;
    return function () {
      s = (s + 0x6d2b79f5) | 0;
      var r = Math.imul(s ^ (s >>> 15), 1 | s);
      r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r;
      return ((r ^ (r >>> 14)) >>> 0) / 4294967296;
    };
  };

  // horloge d'une scène : s.A("clé") = temps local (s) de l'ancre, définie dans tools/film.json
  K.scene = function (id) {
    var C = window.__CUES;
    var sc = C.sc[id];
    var o = { id: id, t0: sc.start, dur: sc.dur, act: sc.act || "", stamp: sc.stamp || "", film: C.film };
    o.has = function (k) {
      return C.anchors[k] !== undefined && C.anchors[k] !== null;
    };
    o.A = function (k, fb) {
      var v = C.anchors[k];
      if (v === undefined || v === null) return fb === undefined ? null : fb;
      return Math.max(0, Math.min(sc.dur, v - sc.start));
    };
    // fin de la phrase qui contient l'ancre (temps local)
    o.lineEnd = function (lineId) {
      var L = C.lines[lineId];
      return L ? L.end - sc.start : sc.dur;
    };
    // en-tête d'acte et tampon : textes de film.json ; l'en-tête apparaît en fondu au premier plan d'un acte
    o.header = function (tl, prefix) {
      var h = document.getElementById(prefix + "-hdr");
      var st = document.getElementById(prefix + "-stamp");
      if (h) h.textContent = o.act;
      if (st) {
        // « V^e » dans film.json : l'exposant garde sa minuscule sous les capitales du tampon (Vᵉ République)
        var parts = o.stamp.split("^e");
        st.textContent = parts[0];
        for (var i = 1; i < parts.length; i++) {
          var sup = document.createElement("sup");
          sup.textContent = "e";
          st.appendChild(sup);
          st.appendChild(document.createTextNode(parts[i]));
        }
      }
      if (sc.actNew && h) tl.fromTo(h, { opacity: 0, filter: "blur(6px)" }, { opacity: 1, filter: "blur(0px)", duration: 0.6, ease: "power2.out" }, 0.25);
      if (sc.stampNew && st) tl.fromTo(st, { opacity: 0, filter: "blur(6px)" }, { opacity: 1, filter: "blur(0px)", duration: 0.6, ease: "power2.out" }, 0.45);
    };
    return o;
  };

  // la timeline couvre toute la durée de la scène
  K.end = function (tl, s) {
    tl.set({}, {}, s.dur);
  };

  // carte d'information : le cadre se dépose en flou, puis les lignes se matérialisent l'une après l'autre
  K.card = function (tl, sel, t, opt) {
    opt = opt || {};
    var el = typeof sel === "string" ? document.querySelector(sel) : sel;
    if (!el) return;
    var kids = el.querySelectorAll(".k, .t, .s, .m, .x");
    if (!el.classList.contains("bare")) tl.fromTo(el, { opacity: 0, filter: "blur(8px)" }, { opacity: 1, filter: "blur(0px)", duration: 0.32, ease: "power2.out" }, t);
    else tl.set(el, { opacity: 1 }, t);
    for (var i = 0; i < kids.length; i++) {
      tl.fromTo(kids[i], { opacity: 0, filter: "blur(12px)" }, { opacity: 1, filter: "blur(0px)", duration: 0.36, ease: "power2.out" }, t + 0.06 + i * (opt.stagger || 0.09));
    }
    if (opt.out != null) K.out(tl, el, opt.out);
  };
  // fondu de sortie
  K.out = function (tl, sel, t, d) {
    tl.to(sel, { opacity: 0, filter: "blur(6px)", duration: d || 0.25, ease: "power2.in" }, t);
  };
  // apparition floue d'un élément quelconque
  K.blurIn = function (tl, sel, t, d, from) {
    tl.fromTo(sel, { opacity: 0, filter: "blur(" + (from || 10) + "px)" }, { opacity: 1, filter: "blur(0px)", duration: d || 0.35, ease: "power2.out" }, t);
  };

  // épingle + tireté + pastille ; line = <line> SVG dont (x1,y1) est l'épingle et (x2,y2) la pastille
  K.pin = function (tl, o, t) {
    if (o.pin) {
      tl.fromTo(o.pin, { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.3, ease: "back.out(2.2)" }, t);
      var halo = document.querySelector(o.pin + " i");
      if (halo) {
        tl.fromTo(halo, { scale: 0.4, opacity: 0.9 }, { scale: 1.6, opacity: 0, duration: 1.1, ease: "power1.out" }, t + 0.1);
        tl.fromTo(halo, { scale: 0.4, opacity: 0.9 }, { scale: 1.6, opacity: 0, duration: 1.1, ease: "power1.out" }, t + 1.3);
        tl.set(halo, { scale: 1, opacity: 0.7 }, t + 2.45);
      }
    }
    if (o.line) {
      var ln = document.querySelector(o.line);
      var x2 = +ln.getAttribute("x2"),
        y2 = +ln.getAttribute("y2");
      var x1 = +ln.getAttribute("x1"),
        y1 = +ln.getAttribute("y1");
      tl.fromTo(ln, { attr: { x2: x1, y2: y1 }, opacity: 1 }, { attr: { x2: x2, y2: y2 }, duration: 0.3, ease: "power2.out" }, t + 0.18);
    }
    if (o.chip) K.blurIn(tl, o.chip, t + 0.34, 0.26, 8);
  };

  // compteur : texte d'un nombre qui monte de a à b (format français, espace insécable : Oswald n'a pas l'espace fine)
  K.fmt = function (n) {
    return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, "\u00a0");
  };
  K.count = function (tl, sel, a, b, t, d, ease, fmt) {
    var el = typeof sel === "string" ? document.querySelector(sel) : sel;
    var o = { v: a };
    var f = fmt || K.fmt;
    el.textContent = f(a);
    tl.to(
      o,
      {
        v: b,
        duration: d,
        ease: ease || "power2.out",
        onUpdate: function () {
          el.textContent = f(o.v);
        },
      },
      t,
    );
  };

  // dérive lente d'un plan (caméra)
  K.drift = function (tl, sel, dur, o) {
    o = o || {};
    tl.fromTo(sel, { scale: o.s0 || 1, x: o.x0 || 0, y: o.y0 || 0 }, { scale: o.s1 || 1.04, x: o.x1 || 0, y: o.y1 || 0, duration: dur, ease: o.ease || "sine.inOut" }, o.t || 0);
  };

  // SVG
  K.svg = function (tag, attrs, parent) {
    var e = document.createElementNS(NS, tag);
    for (var k in attrs) if (Object.prototype.hasOwnProperty.call(attrs, k)) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  };
  K.path = function (pts, close) {
    var d = "";
    for (var i = 0; i < pts.length; i++) d += (i ? "L" : "M") + pts[i][0].toFixed(1) + " " + pts[i][1].toFixed(1);
    return d + (close ? "Z" : "");
  };

  // silhouette sans visage (de face, épaules et tête), centrée en (0,0) aux pieds ; h = hauteur
  K.person = function (parent, o) {
    o = o || {};
    // le groupe extérieur (id) reste sans transformation : GSAP peut le déplacer sans fausser l'échelle
    var outer = K.svg("g", { id: o.id || "" }, parent);
    var g = K.svg("g", { transform: "translate(" + (o.x || 0) + "," + (o.y || 0) + ") scale(" + (o.s || 1) + ")" }, outer);
    var c = o.color || "#0f1c26";
    var rim = o.rim || "#c9b47c";
    // jambes
    K.svg("path", { d: "M-34 -250 L-30 0 L-8 0 L-4 -170 L4 -170 L8 0 L30 0 L34 -250 Z", fill: o.legs || "#0b151d" }, g);
    // veste
    K.svg("path", { d: "M-72 -250 C-74 -330 -66 -392 -40 -410 L-14 -420 L14 -420 L40 -410 C66 -392 74 -330 72 -250 L58 -236 L-58 -236 Z", fill: c }, g);
    // col de chemise et cravate
    K.svg("path", { d: "M-14 -420 L0 -380 L14 -420 Z", fill: o.shirt || "#d9d4c7" }, g);
    K.svg("path", { d: "M-5 -404 L0 -330 L5 -404 Z", fill: o.tie || "#063d21" }, g);
    // cou et tête
    K.svg("rect", { x: -13, y: -446, width: 26, height: 30, rx: 8, fill: o.skin || "#2a1d17" }, g);
    K.svg("ellipse", { cx: 0, cy: -478, rx: 34, ry: 40, fill: o.skin || "#2a1d17" }, g);
    // liseré de lumière (contre-jour)
    if (rim !== "none") {
      K.svg("path", { d: "M34 -478 C34 -500 22 -516 4 -518", fill: "none", stroke: rim, "stroke-width": 3, "stroke-linecap": "round", opacity: 0.85 }, g);
      K.svg("path", { d: "M40 -410 C66 -392 74 -330 72 -250", fill: "none", stroke: rim, "stroke-width": 3, "stroke-linecap": "round", opacity: 0.7 }, g);
    }
    // cheveux courts grisonnants
    if (o.hair) K.svg("path", { d: "M-33 -486 C-34 -512 -18 -520 0 -520 C18 -520 34 -512 33 -486 C26 -500 14 -506 0 -506 C-14 -506 -26 -500 -33 -486 Z", fill: o.hair }, g);
    return outer;
  };

  // la silhouette du président (sans visage) : costume bleu nuit, cravate bleue, cheveux courts grisonnants
  K.ACK = { color: "#1d2a44", tie: "#3a5aa8", shirt: "#e9e6df", skin: "#2e1f17", hair: "#8f8b84", rim: "#c9b47c" };
  K.ack = function (parent, o) {
    var p = {};
    for (var k in K.ACK) p[k] = K.ACK[k];
    for (var q in o) p[q] = o[q];
    return K.person(parent, p);
  };

  // petite silhouette (foule) : tête + buste, hauteur ≈ 26 × s
  K.mini = function (parent, x, y, s, fill) {
    var g = K.svg("g", { transform: "translate(" + x.toFixed(1) + "," + y.toFixed(1) + ") scale(" + s + ")" }, parent);
    K.svg("circle", { cx: 0, cy: -19, r: 5.2, fill: fill }, g);
    K.svg("path", { d: "M-8 0 C-8 -8 -6 -12 0 -12.5 C6 -12 8 -8 8 0 Z", fill: fill }, g);
    return g;
  };
})();
