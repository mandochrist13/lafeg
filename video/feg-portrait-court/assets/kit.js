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
    var o = { id: id, t0: sc.start, dur: sc.dur, xin: sc.xin || 0, tail: sc.tail || 0, act: sc.act || "", stamp: sc.stamp || "", film: C.film };
    // le cadre de la scène (la racine du gabarit, montée sans id dans l'hôte #sc-<id>) : masques et caméra de transition
    var host = document.getElementById("sc-" + id);
    o.root = host ? host.firstElementChild : null;
    // chaque scène est son propre plan (contexte d'empilement) : pendant un chevauchement, les cartes
    // (z-index) de la scène qui sort ne passent jamais au-dessus de la scène qui entre
    if (o.root) o.root.style.isolation = "isolate";
    // voisines (ordre des scènes du film) et sortie « par-dessus » (xover de la suivante)
    var ids = Object.keys(C.sc),
      ix = ids.indexOf(id);
    o.prev = ix > 0 ? ids[ix - 1] : null;
    o.next = ix < ids.length - 1 ? ids[ix + 1] : null;
    o.over = !!sc.over;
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
    tl.set({}, {}, s.dur + (s.tail || 0));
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
    // oreilles, crâne rasé qui accroche la lumière, barbiche blanche, lunettes rondes (le président)
    if (o.ears) {
      K.svg("ellipse", { cx: -34, cy: -476, rx: 6, ry: 10, fill: o.skin || "#2a1d17" }, g);
      K.svg("ellipse", { cx: 34, cy: -476, rx: 6, ry: 10, fill: o.skin || "#2a1d17" }, g);
    }
    if (o.shine) K.svg("path", { d: "M-22 -505 C-14 -514 0 -517 12 -514", fill: "none", stroke: o.shine, "stroke-width": 4, "stroke-linecap": "round", opacity: 0.55 }, g);
    if (o.beard) {
      K.svg("path", { d: "M-13 -458 C-12 -446 -7 -439 0 -438 C7 -439 12 -446 13 -458 C8 -452 -8 -452 -13 -458 Z", fill: o.beard }, g);
      K.svg("path", { d: "M-9 -464 C-4 -467 4 -467 9 -464", fill: "none", stroke: o.beard, "stroke-width": 3, "stroke-linecap": "round" }, g);
    }
    if (o.glasses) {
      var gs = { fill: "rgba(200,215,245,0.14)", stroke: o.glasses, "stroke-width": 3.6 };
      K.svg("circle", Object.assign({ cx: -13, cy: -482, r: 10 }, gs), g);
      K.svg("circle", Object.assign({ cx: 13, cy: -482, r: 10 }, gs), g);
      K.svg("path", { d: "M-3 -484 L3 -484 M-23 -484 L-33 -486 M23 -484 L33 -486", fill: "none", stroke: o.glasses, "stroke-width": 2.6, "stroke-linecap": "round" }, g);
    }
    if (o.pin) K.svg("rect", { x: -36, y: -392, width: 8, height: 7, rx: 1.5, fill: o.pin }, g);
    return outer;
  };

  // le président (v2, d'après sa photo officielle) : costume bleu marine, cravate bleue, épinglette bleue,
  // crâne rasé, barbiche blanche, lunettes rondes à monture bleue
  K.ACK = { color: "#283259", tie: "#4a68b8", shirt: "#eeebe4", skin: "#6a4532", hair: null, rim: "#c9b47c", ears: true, shine: "#b08a6e", beard: "#e4e0d8", glasses: "#8fb0f0", pin: "#5b80e0" };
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
  // ---------------------------------------------------------------------------------------------
  // Transitions (v2, d'après Cinetic Studio : une matière réelle d'un plan devient le passage vers l'autre).
  // Les masques découpent le cadre de la scène qui entre (S.root) pendant ses xin premières secondes ;
  // la scène précédente continue dessous (sa traîne). Tout est piloté par la timeline : un objet proxy
  // + onUpdate, l'état final rend le cadre entier (clip-path: none).
  K.tx = {};
  // el : S.root (une scène) ou n'importe quel élément ; keep = garder le masque final (fermeture)
  function clipOn(tl, el, t, d, ease, draw, keep) {
    if (!el) return;
    var st = { p: 0 };
    var f = function () {
      el.style.clipPath = st.p >= 1 && !keep ? "none" : draw(Math.min(1, st.p));
    };
    if (!keep) f();
    tl.fromTo(st, { p: 0 }, { p: 1, duration: d, ease: ease || "none", onUpdate: f, immediateRender: !keep }, t || 0);
  }
  function clipTween(tl, S, t, d, ease, draw) {
    clipOn(tl, S.root, t, d, ease, draw, false);
  }
  K.tx.clip = clipOn;
  var EZ = {
    io: function (x) {
      return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
    },
    out: function (x) {
      return 1 - Math.pow(1 - x, 3);
    },
    inn: function (x) {
      return x * x * x;
    },
  };
  K.tx.ease = EZ;
  // cercle qui s'ouvre depuis un point réel (porte, épingle, projecteur)
  K.tx.iris = function (tl, S, o) {
    var R = o.r1 || Math.hypot(Math.max(o.x, 1920 - o.x), Math.max(o.y, 1080 - o.y)) + 8;
    var r0 = o.r0 || 0;
    clipTween(tl, S, o.t, o.d || S.xin || 0.5, o.ease || "power2.inOut", function (p) {
      return "circle(" + (r0 + (R - r0) * p).toFixed(1) + "px at " + o.x + "px " + o.y + "px)";
    });
  };
  // couture : le plan s'ouvre depuis une ligne (horizon, axe du temps)
  K.tx.seam = function (tl, S, o) {
    clipTween(tl, S, o.t, o.d || S.xin || 0.5, o.ease || "power3.inOut", function (p) {
      if (o.x != null) return "inset(0px " + ((1920 - o.x) * (1 - p)).toFixed(1) + "px 0px " + (o.x * (1 - p)).toFixed(1) + "px)";
      var top = o.y * (1 - p),
        bot = (1080 - o.y) * (1 - (o.down != null ? o.down : p));
      return "inset(" + top.toFixed(1) + "px 0px " + bot.toFixed(1) + "px 0px)";
    });
  };
  // polygone réel (arche, rideau, carte) agrandi depuis (cx, cy) de s0 à s1
  K.tx.shape = function (tl, S, o) {
    var s0 = o.s0 != null ? o.s0 : 0.02,
      s1 = o.s1 || 8;
    clipTween(tl, S, o.t, o.d || S.xin || 0.5, o.ease || "power3.in", function (p) {
      var k = s0 + (s1 - s0) * p;
      return (
        "polygon(" +
        o.pts
          .map(function (q) {
            return (o.cx + (q[0] - o.cx) * k).toFixed(1) + "px " + (o.cy + (q[1] - o.cy) * k).toFixed(1) + "px";
          })
          .join(",") +
        ")"
      );
    });
  };
  // bandes : n colonnes (axis "y", elles descendent ou montent) ou n rangées (axis "x", elles balaient)
  // qui partent à tour de rôle (lag = part de la durée qui sépare la première de la dernière)
  K.tx.bands = function (tl, S, o) {
    var n = o.n || 6,
      lag = o.lag != null ? o.lag : 0.4,
      order = o.order || null,
      axis = o.axis || "y",
      dir = o.dir || 1,
      W = 1920,
      H = 1080;
    clipTween(tl, S, o.t, o.d || S.xin || 0.6, "none", function (p) {
      var pts = [];
      for (var i = 0; i < n; i++) {
        var k = order ? order[i] : i / Math.max(1, n - 1);
        var q = Math.min(1, Math.max(0, (p - k * lag) / (1 - lag)));
        q = EZ.io(q);
        if (axis === "y") {
          var x0 = (W * i) / n,
            x1 = (W * (i + 1)) / n + (i < n - 1 ? 1 : 0);
          var h = H * q;
          var yEdge = dir > 0 ? 0 : H,
            yIn = dir > 0 ? h : H - h;
          pts.push([x0, yEdge], [x0, yIn], [x1, yIn], [x1, yEdge]);
        } else {
          var y0 = (H * i) / n,
            y1 = (H * (i + 1)) / n + (i < n - 1 ? 1 : 0);
          var w = W * q;
          var xEdge = dir > 0 ? 0 : W,
            xIn = dir > 0 ? w : W - w;
          pts.push([xEdge, y0], [xIn, y0], [xIn, y1], [xEdge, y1]);
        }
      }
      return (
        "polygon(" +
        pts
          .map(function (q) {
            return q[0].toFixed(1) + "px " + q[1].toFixed(1) + "px";
          })
          .join(",") +
        ")"
      );
    });
  };
  // caméra sur le cadre entier : la scène fonce vers un point (sortie) ou en revient (entrée)
  K.tx.push = function (tl, S, o) {
    if (!S.root) return;
    var d = o.d || 0.45,
      t = o.t != null ? o.t : S.dur - d * (o.lead != null ? o.lead : 0.6);
    tl.fromTo(
      S.root,
      { scale: 1, x: 0, y: 0, transformOrigin: o.x + "px " + o.y + "px", filter: "blur(0px)" },
      { scale: o.s || 5, x: o.dx || 0, y: o.dy || 0, transformOrigin: o.x + "px " + o.y + "px", filter: "blur(" + (o.blur != null ? o.blur : 4) + "px)", duration: d, ease: o.ease || "power3.in", immediateRender: false },
      t,
    );
  };
  K.tx.pull = function (tl, S, o) {
    if (!S.root) return;
    var d = o.d || 0.6;
    tl.fromTo(
      S.root,
      { scale: o.s0 || 3, x: o.dx || 0, y: o.dy || 0, transformOrigin: o.x + "px " + o.y + "px", filter: "blur(" + (o.blur != null ? o.blur : 6) + "px)" },
      { scale: 1, x: 0, y: 0, transformOrigin: o.x + "px " + o.y + "px", filter: "blur(0px)", duration: d, ease: o.ease || "power3.out" },
      o.t || 0,
    );
  };
  // filé horizontal : le plan part (ou arrive) en glissant très vite, flou de bougé horizontal
  // (filtre SVG propre à la scène : #<id>-mb)
  K.tx.mblur = function (S) {
    if (!S.root) return null;
    var id = S.id + "-mb";
    if (!document.getElementById(id)) {
      var svg = K.svg("svg", { width: 0, height: 0, style: "position:absolute;left:0;top:0", "data-layout-ignore": "" }, S.root);
      var f = K.svg("filter", { id: id, x: "-30%", y: "0%", width: "160%", height: "100%", "color-interpolation-filters": "sRGB" }, svg);
      K.svg("feGaussianBlur", { id: id + "-g", stdDeviation: "0 0" }, f);
    }
    return id;
  };
  // axis "y" : filé vertical (panoramique bas/haut) ; dy > 0 = le plan part vers le bas
  K.tx.whip = function (tl, S, o) {
    var id = K.tx.mblur(S);
    if (!id) return;
    var d = o.d || 0.35,
      out = o.out !== false,
      t = o.t != null ? o.t : out ? S.dur - d * 0.7 : 0,
      vy = o.axis === "y",
      k = vy ? "y" : "x",
      dx = (vy ? o.dy : o.dx) || 1400,
      b = o.blur || 60,
      sd = function (v) {
        return vy ? "0 " + v : v + " 0";
      };
    if (vy) document.getElementById(id).setAttribute("y", "-30%"), document.getElementById(id).setAttribute("height", "160%"), document.getElementById(id).setAttribute("x", "0%"), document.getElementById(id).setAttribute("width", "100%");
    tl.set(S.root, { filter: "url(#" + id + ")" }, t);
    var a = {},
      b0 = {};
    if (out) {
      a[k] = 0;
      b0[k] = dx;
      b0.duration = d;
      b0.ease = "power3.in";
      b0.immediateRender = false;
      tl.fromTo(S.root, a, b0, t);
      tl.fromTo("#" + id + "-g", { attr: { stdDeviation: sd(0) } }, { attr: { stdDeviation: sd(b) }, duration: d, ease: "power2.in", immediateRender: false }, t);
    } else {
      a[k] = -dx;
      b0[k] = 0;
      b0.duration = d;
      b0.ease = "power3.out";
      tl.fromTo(S.root, a, b0, t);
      tl.fromTo("#" + id + "-g", { attr: { stdDeviation: sd(b) } }, { attr: { stdDeviation: sd(0) }, duration: d, ease: "power2.out" }, t);
      tl.set(S.root, { filter: "none" }, t + d);
    }
  };
  // bascule de caméra : les deux plans forment une seule bande qui défile (le sol sous la route, le mur
  // au-dessus du sol…). Sortie : pendant la traîne ; entrée : pendant xin. dir 1 = la caméra descend.
  K.tx.tilt = function (tl, S, o) {
    if (!S.root) return;
    var out = o.out !== false,
      d = o.d || (out ? S.tail : S.xin) || 0.5,
      H = o.h || 1080,
      dir = o.dir || 1,
      t = o.t != null ? o.t : out ? S.dur : 0,
      ease = o.ease || "power2.inOut";
    if (out) tl.fromTo(S.root, { y: 0 }, { y: -dir * H, duration: d, ease: ease, immediateRender: false }, t);
    else tl.fromTo(S.root, { y: dir * H }, { y: 0, duration: d, ease: ease }, t);
  };
  // la scène qui sort (au-dessus, xover) se réduit en vignette bordée qui se pose sur (x, y) puis s'efface
  K.tx.shrink = function (tl, S, o) {
    if (!S.root) return;
    var d = o.d || S.tail || 0.7,
      t = o.t != null ? o.t : S.dur,
      s = o.s || 0.12,
      bw = (o.border || 6) / s,
      org = o.x + "px " + o.y + "px";
    tl.fromTo(
      S.root,
      { scale: 1, transformOrigin: org, borderRadius: "0px", boxShadow: "0 0 0 " + bw.toFixed(1) + "px rgba(244,239,230,1), 0 " + (24 / s).toFixed(0) + "px " + (60 / s).toFixed(0) + "px rgba(0,0,0,0.55)" },
      { scale: s, transformOrigin: org, borderRadius: ((o.r || 12) / s).toFixed(0) + "px", duration: d * 0.72, ease: o.ease || "power3.inOut", immediateRender: false },
      t,
    );
    tl.to(S.root, { scale: s * 0.35, opacity: 0, duration: d * 0.28, ease: "power2.in" }, t + d * 0.72);
  };
  // l'ouverture de l'arche de la Holding (centre 960, 860 ; intrados 232 ; piédroits jusqu'au sol 958),
  // à l'échelle sd de la dérive du plan (origine : centre du cadre)
  K.tx.archPts = function (sd) {
    var pts = [
      [728, 958],
      [728, 860],
    ];
    for (var i = 1; i < 24; i++) {
      var a = Math.PI * (1 - i / 24);
      pts.push([960 + 232 * Math.cos(a), 860 - 232 * Math.sin(a)]);
    }
    pts.push([1192, 860], [1192, 958]);
    sd = sd || 1;
    return pts.map(function (q) {
      return [960 + (q[0] - 960) * sd, 540 + (q[1] - 540) * sd];
    });
  };
  // fermeture à l'iris sur la scène elle-même (avant sa fin) : le cercle se resserre de r0 à r1
  // en glissant de (x, y) vers (x1, y1)
  K.tx.irisOut = function (tl, S, o) {
    var d = o.d || 0.5,
      t = o.t != null ? o.t : S.dur - d,
      R = o.r0 || Math.hypot(Math.max(o.x, 1920 - o.x), Math.max(o.y, 1080 - o.y)) + 8,
      r1 = o.r1 != null ? o.r1 : 0,
      x1 = o.x1 != null ? o.x1 : o.x,
      y1 = o.y1 != null ? o.y1 : o.y;
    clipOn(
      tl,
      S.root,
      t,
      d,
      o.ease || "power3.in",
      function (p) {
        var q = EZ.io(p);
        return "circle(" + (R + (r1 - R) * p).toFixed(1) + "px at " + (o.x + (x1 - o.x) * q).toFixed(1) + "px " + (o.y + (y1 - o.y) * q).toFixed(1) + "px)";
      },
      true,
    );
  };
})();
