// Portrait ACK : objets dessinés communs (camion-citerne, chantier, forêt). Illustration plate, ombres franches.
(function () {
  var K = window.K;
  function g(parent, attrs) {
    return K.svg("g", attrs || {}, parent);
  }
  function r(p, x, y, w, h, f, rx) {
    return K.svg("rect", { x: x, y: y, width: w, height: h, fill: f, rx: rx || 0 }, p);
  }
  function path(p, d, f, extra) {
    var a = { d: d, fill: f };
    for (var k in extra || {}) a[k] = extra[k];
    return K.svg("path", a, p);
  }

  // Camion-citerne vu de profil, tourné vers la droite ; (0,0) = sol sous le milieu du camion.
  // Renvoie { root, wheels: [ids], cx: [centres x], wy } ; les roues tournent autour de svgOrigin.
  K.truck = function (parent, o) {
    o = o || {};
    var id = o.id || "trk";
    var root = g(parent, { id: id });
    var t = g(root, { transform: "translate(" + (o.x || 0) + "," + (o.y || 0) + ") scale(" + (o.s || 1) + ")" });
    // ombre au sol
    K.svg("ellipse", { cx: 0, cy: 2, rx: 300, ry: 12, fill: "#000", opacity: 0.25 }, t);
    // châssis
    r(t, -268, -82, 548, 22, "#1b232b", 3);
    // citerne
    r(t, -262, -214, 406, 136, "#cfc8b8", 62);
    r(t, -262, -214, 406, 52, "#e3ddcf", 62);
    r(t, -240, -120, 362, 14, "#26323d", 4);
    // passerelle et trous d'homme
    r(t, -220, -226, 320, 6, "#7d858c", 2);
    [-170, -60, 50].forEach(function (x) {
      r(t, x, -232, 34, 12, "#8f979e", 3);
    });
    // plaque orange (matières dangereuses), à l'arrière
    r(t, -250, -168, 34, 28, "#e8782a", 2);
    K.svg("line", { x1: -250, y1: -154, x2: -216, y2: -154, stroke: "#1b232b", "stroke-width": 2 }, t);
    // inscription
    var lab = K.svg("text", { x: -58, y: -142, "text-anchor": "middle", fill: "#23303a", "font-family": "Oswald", "font-weight": 600, "font-size": 34, "letter-spacing": "2", "data-layout-ignore": "" }, t);
    lab.textContent = o.label || "MIKA TRANSPORTS";
    // cabine
    path(t, "M158 -82 L158 -196 C158 -206 166 -212 176 -212 L232 -212 C246 -212 254 -206 260 -194 L286 -136 L290 -82 Z", "#ece6d6");
    path(t, "M226 -200 L246 -200 C252 -200 256 -196 259 -190 L278 -146 L226 -146 Z", "#22313d");
    path(t, "M232 -196 L244 -196 L262 -152 L252 -152 Z", "#4c6474", { opacity: 0.8 });
    r(t, 172, -200, 44, 50, "#22313d", 4);
    K.svg("line", { x1: 220, y1: -140, x2: 220, y2: -86, stroke: "#bdb6a6", "stroke-width": 2 }, t);
    r(t, 278, -104, 16, 22, "#c9c2b2", 2);
    r(t, 282, -122, 10, 12, "#ffd98a", 2);
    // passages de roue (derrière les roues)
    [-196, -126, 214].forEach(function (cx) {
      path(t, "M" + (cx - 44) + " -36 A44 44 0 0 1 " + (cx + 44) + " -36 Z", "#1b232b");
    });
    // roues
    var wheels = [],
      cxs = [-196, -126, 214];
    cxs.forEach(function (cx, i) {
      // la roue est dessinée autour de (0,0) dans un groupe placé au moyeu : elle tourne sur transformOrigin 50% 50%
      var wid = id + "-w" + i;
      var w = g(g(t, { transform: "translate(" + cx + ",-36)" }), { id: wid });
      K.svg("circle", { cx: 0, cy: 0, r: 36, fill: "#161c21" }, w);
      K.svg("circle", { cx: 0, cy: 0, r: 17, fill: "#8a939a" }, w);
      K.svg("rect", { x: -3, y: -16, width: 6, height: 32, fill: "#5a636a" }, w);
      K.svg("rect", { x: -16, y: -3, width: 32, height: 6, fill: "#5a636a" }, w);
      wheels.push(wid);
    });
    return { root: root, wheels: wheels, cx: cxs, wy: -36, s: o.s || 1, x: o.x || 0, y: o.y || 0 };
  };

  // Chantier : grue à tour, immeuble en construction, réservoir d'hydrocarbures ; (0,0) = pied de la grue au sol.
  // Le panneau suspendu au crochet est le groupe id + "-sign" (à animer en y), le chariot id + "-trolley".
  K.yard = function (parent, o) {
    o = o || {};
    var id = o.id || "yd";
    var root = g(parent, { id: id });
    var t = g(root, { transform: "translate(" + (o.x || 0) + "," + (o.y || 0) + ") scale(" + (o.s || 1) + ")" });
    var Y = "#d9a93a",
      YD = "#b38627";
    // réservoir d'hydrocarbures (à gauche)
    var tank = g(t, { id: id + "-tank" });
    r(tank, -560, -230, 260, 230, "#d8d1c1");
    r(tank, -560, -230, 130, 230, "#e6e0d2");
    path(tank, "M-560 -230 C-520 -262 -340 -262 -300 -230 Z", "#c9c2b2");
    r(tank, -560, -150, 260, 10, "#b5532c");
    r(tank, -300, -60, 120, 14, "#7d858c", 3);
    // immeuble en construction (à droite) : dalles et poteaux
    var b = g(t, { id: id + "-bld" });
    for (var f = 0; f < 5; f++) {
      var yy = -f * 110;
      r(b, 180, yy - 18, 420, 18, "#9aa1a6");
      [196, 330, 466, 580].forEach(function (x) {
        if (f < 4) r(b, x, yy - 110, 16, 92, "#7e868c");
      });
    }
    r(b, 180, -478, 420, 18, "#9aa1a6");
    // échafaudage
    for (var s = 0; s < 4; s++) K.svg("line", { x1: 612, y1: -s * 110, x2: 612, y2: -s * 110 - 110, stroke: "#6c757b", "stroke-width": 4 }, b);
    // grue à tour : mât en treillis
    var c = g(t, { id: id + "-crane" });
    r(c, -24, -700, 48, 700, "none");
    K.svg("rect", { x: -22, y: -700, width: 44, height: 700, fill: "none", stroke: Y, "stroke-width": 6 }, c);
    for (var k = 0; k < 14; k++) {
      var y0 = -k * 50;
      K.svg("line", { x1: -22, y1: y0, x2: 22, y2: y0 - 50, stroke: Y, "stroke-width": 4 }, c);
      K.svg("line", { x1: -22, y1: y0 - 50, x2: 22, y2: y0 - 50, stroke: YD, "stroke-width": 3 }, c);
    }
    // flèche, contre-flèche, cabine, contrepoids
    r(c, -230, -720, 820, 26, Y);
    for (var j = 0; j < 20; j++) K.svg("line", { x1: -230 + j * 41, y1: -694, x2: -230 + j * 41 + 41, y2: -720, stroke: YD, "stroke-width": 3 }, c);
    r(c, -230, -694, 90, 70, "#7d858c");
    r(c, 22, -694, 60, 44, "#ece6d6", 4);
    r(c, 30, -688, 44, 22, "#22313d", 2);
    path(c, "M-14 -720 L0 -800 L14 -720 Z", Y);
    K.svg("line", { x1: 0, y1: -800, x2: 580, y2: -720, stroke: "#8f979e", "stroke-width": 2 }, c);
    K.svg("line", { x1: 0, y1: -800, x2: -220, y2: -720, stroke: "#8f979e", "stroke-width": 2 }, c);
    // chariot, câble, crochet et panneau
    var tr = g(c, { id: id + "-trolley" });
    r(tr, 380, -696, 40, 14, "#5a636a", 2);
    var sg = g(tr, { id: id + "-sign" });
    K.svg("line", { x1: 400, y1: -682, x2: 400, y2: -400, stroke: "#8f979e", "stroke-width": 3 }, sg);
    K.svg("line", { x1: 400, y1: -400, x2: 300, y2: -340, stroke: "#8f979e", "stroke-width": 2 }, sg);
    K.svg("line", { x1: 400, y1: -400, x2: 500, y2: -340, stroke: "#8f979e", "stroke-width": 2 }, sg);
    r(sg, 220, -340, 360, 92, "#1b232b", 6);
    r(sg, 220, -340, 8, 92, "#d9c48a");
    if (o.logo) {
      // (v2) le vrai logo de la société (version blanche, 1541 × 672) sur le panneau sombre
      K.svg("image", { href: o.logo, x: 404 - 84 * 2.293 / 2, y: -336, width: (84 * 2.293).toFixed(1), height: 84, preserveAspectRatio: "xMidYMid meet" }, sg);
    } else {
      var tx = K.svg("text", { x: 404, y: -280, "text-anchor": "middle", fill: "#f4efe6", "font-family": "Oswald", "font-weight": 700, "font-size": 44, "letter-spacing": "3", "data-layout-ignore": "" }, sg);
      tx.textContent = o.sign || "MIKA SERVICES";
    }
    // clôture de chantier
    for (var q = -620; q < 700; q += 60) r(t, q, -46, 52, 46, q % 120 === 0 ? "#e8782a" : "#ece6d6", 2);
    return { root: root, tank: [-430, -150], bld: [390, -300] };
  };

  // ---------------------------------------------------------------------------------------------
  // CARTES (données : geo/SOURCES.md — © les contributeurs d'OpenStreetMap, Natural Earth)

  // caméra de carte : le point (x, y) de la carte s'affiche au point F de l'écran, à l'échelle s.
  // Les déplacements interpolent l'échelle en log et le centre en 1/s : zoom « droit », sans détour.
  // Chaque déplacement a un départ et une arrivée fixes (enchaîner : départ = arrivée du précédent).
  K.mapCam = function (g, F, start) {
    var c = { x: start ? start.x : F[0], y: start ? start.y : F[1], s: start ? start.s : 1, hooks: [] };
    c.apply = function () {
      g.setAttribute("transform", "translate(" + F[0] + "," + F[1] + ") scale(" + c.s.toFixed(5) + ") translate(" + (-c.x).toFixed(3) + "," + (-c.y).toFixed(3) + ")");
      for (var i = 0; i < c.hooks.length; i++) c.hooks[i]();
    };
    c.proj = function (x, y) {
      return [F[0] + (x - c.x) * c.s, F[1] + (y - c.y) * c.s];
    };
    c.at = function (x, y) {
      // garde un élément de l'écran collé au point (x, y) de la carte
      return function (el) {
        c.hooks.push(function () {
          var p = c.proj(x, y);
          el.setAttribute("transform", "translate(" + p[0].toFixed(2) + "," + p[1].toFixed(2) + ")");
        });
      };
    };
    c.html = function (el, x, y, dx, dy) {
      // élément HTML (left/top à 0) collé au point (x, y) de la carte, décalé de (dx, dy) ;
      // on n'anime jamais sa transformation avec GSAP (seulement opacité et flou)
      el.style.left = "0px";
      el.style.top = "0px";
      c.hooks.push(function () {
        var p = c.proj(x, y);
        el.style.transform = "translate(" + (p[0] + (dx || 0)).toFixed(1) + "px," + (p[1] + (dy || 0)).toFixed(1) + "px)";
      });
    };
    c.move = function (tl, a, b, t, d, ease) {
      var p = { u: 0 };
      tl.fromTo(
        p,
        { u: 0 },
        {
          u: 1,
          duration: d,
          ease: ease || "power2.inOut",
          immediateRender: false,
          onUpdate: function () {
            var u = p.u;
            c.s = Math.exp(Math.log(a.s) + (Math.log(b.s) - Math.log(a.s)) * u);
            var k = Math.abs(a.s - b.s) < 1e-6 ? u : (1 / a.s - 1 / c.s) / (1 / a.s - 1 / b.s);
            c.x = a.x + (b.x - a.x) * k;
            c.y = a.y + (b.y - a.y) * k;
            c.apply();
          }
        },
        t
      );
    };
    return c;
  };

  // la carte du Gabon (window.GEO_GA) : océan, voisins, Gabon, frontières, fleuves, lacs
  K.gabonMap = function (parent, o) {
    o = o || {};
    var G = window.GEO_GA;
    var root = g(parent, { id: o.id || "" });
    var ns = { "vector-effect": "non-scaling-stroke" };
    function st(a) {
      for (var k in ns) a[k] = ns[k];
      return a;
    }
    K.svg("rect", { x: -4000, y: -4000, width: 10000, height: 10000, fill: o.sea || "#567476" }, root);
    for (var n in G.neighbors) K.svg("path", { d: G.neighbors[n], fill: o.nb || "#e0cdb0" }, root);
    K.svg("path", { d: G.gabon, fill: o.land || "#efdec4", "fill-rule": "evenodd" }, root);
    if (G.komo_estuary) K.svg("path", { d: G.komo_estuary, fill: o.sea || "#567476" }, root);
    for (var l in G.lakes) K.svg("path", { d: G.lakes[l], fill: o.water || o.sea || "#567476" }, root);
    var riv = g(root, { id: (o.id || "gm") + "-rivers" });
    ["Ogooué", "Ngounié", "Komo"].forEach(function (r) {
      if (G.rivers[r]) K.svg("path", st({ d: G.rivers[r], fill: "none", stroke: o.river || "#567476", "stroke-width": o.riverW || 2.2, "stroke-linejoin": "round", "stroke-linecap": "round" }), riv);
    });
    var bd = g(root, { id: (o.id || "gm") + "-borders" });
    for (var b in G.borders) K.svg("path", st({ d: G.borders[b], fill: "none", stroke: b.indexOf("Gabon") === 0 ? o.border || "#8c7a60" : o.border2 || "#b8a688", "stroke-width": b.indexOf("Gabon") === 0 ? 1.6 : 1, "stroke-linejoin": "round" }), bd);
    return root;
  };

  // la carte de Libreville (window.GEO_LBV) : terre, routes (3 classes), aéroport
  K.lbvMap = function (parent, o) {
    o = o || {};
    var L = window.GEO_LBV;
    var root = g(parent, { id: o.id || "" });
    if (o.sea) K.svg("rect", { x: -4000, y: -4000, width: 10000, height: 10000, fill: o.sea }, root);
    K.svg("path", { d: L.land, fill: o.land || "#182a38", "fill-rule": "evenodd" }, root);
    if (L.airport && L.airport.aerodrome_area) K.svg("path", { d: L.airport.aerodrome_area, fill: o.aero || "#1d3142" }, root);
    var rd = g(root, { id: (o.id || "lm") + "-roads" });
    K.svg("path", { d: L.roads.tertiary, fill: "none", stroke: o.road3 || "#213749", "stroke-width": 1, "vector-effect": "non-scaling-stroke" }, rd);
    K.svg("path", { d: L.roads.secondary, fill: "none", stroke: o.road2 || "#284257", "stroke-width": 1.4, "vector-effect": "non-scaling-stroke" }, rd);
    K.svg("path", { d: L.roads.motorway_trunk_primary, fill: "none", stroke: o.road1 || "#33506a", "stroke-width": 2, "vector-effect": "non-scaling-stroke" }, rd);
    if (L.airport && L.airport.runway_16_34) K.svg("path", { d: L.airport.runway_16_34, fill: "none", stroke: o.runway || "#3d5870", "stroke-width": 4, "vector-effect": "non-scaling-stroke" }, root);
    return root;
  };

  // épingle de carte (dans un calque à l'échelle de l'écran) : pointe en (0, 0)
  K.mapPin = function (parent, id, color) {
    var o = K.svg("g", { id: id }, parent);
    var halo = K.svg("circle", { id: id + "-h", cx: 0, cy: 0, r: 8, fill: "none", stroke: color || "#d5532a", "stroke-width": 3, opacity: 0 }, o);
    var inner = K.svg("g", { id: id + "-i", opacity: 0 }, o);
    K.svg("ellipse", { cx: 0, cy: 2, rx: 10, ry: 4, fill: "#000", opacity: 0.35 }, inner);
    K.svg("path", { d: "M0 0 C-5 -12 -19 -22 -19 -36 A19 19 0 1 1 19 -36 C19 -22 5 -12 0 0 Z", fill: color || "#d5532a", stroke: "#0b1622", "stroke-width": 2 }, inner);
    K.svg("circle", { cx: 0, cy: -36, r: 7, fill: "#f4efe6" }, inner);
    return { root: o, halo: halo, inner: inner };
  };
  K.dropPin = function (tl, pin, t) {
    tl.fromTo(pin.inner, { y: -70, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: "bounce.out" }, t);
    tl.fromTo(pin.halo, { attr: { r: 6 }, opacity: 0.9 }, { attr: { r: 54 }, opacity: 0, duration: 1.0, ease: "power2.out", immediateRender: false }, t + 0.4);
  };
  K.pulsePin = function (tl, pin, t) {
    tl.fromTo(pin.halo, { attr: { r: 6 }, opacity: 0.9 }, { attr: { r: 54 }, opacity: 0, duration: 0.9, ease: "power2.out", immediateRender: false }, t);
  };

  // Bande de forêt (couronnes arrondies), répétée sur une largeur w ; seed fixe
  K.forest = function (parent, o) {
    var rnd = K.rng(o.seed || 7);
    var grp = g(parent, { id: o.id || "" });
    var d = "M0 " + o.y;
    var x = 0;
    while (x < o.w) {
      var rw = o.r * (0.7 + rnd() * 0.6);
      var h = o.h * (0.6 + rnd() * 0.55);
      d += " C" + (x + rw * 0.1).toFixed(1) + " " + (o.y - h).toFixed(1) + " " + (x + rw * 1.9).toFixed(1) + " " + (o.y - h).toFixed(1) + " " + (x + rw * 2).toFixed(1) + " " + o.y;
      x += rw * 2 * (0.75 + rnd() * 0.2);
      d += " L" + x.toFixed(1) + " " + o.y;
    }
    d += " L" + o.w + " " + (o.y + o.depth) + " L0 " + (o.y + o.depth) + " Z";
    K.svg("path", { d: d, fill: o.fill }, grp);
    return grp;
  };
})();
