"use client";

import { useEffect, useRef } from "react";
import type { MotionValue } from "framer-motion";
import { DOT_COUNT, GABON_DOTS, LIBREVILLE, MAP_PITCH } from "@/lib/gabon-dots";

type Mode = "recit" | "adhesion";

interface DotFieldProps {
  mode: Mode;
  /** Avancement du récit, de 0 (carte) à 3 (secteurs). Mode « recit » seulement. */
  progress?: MotionValue<number>;
  /** Chaque changement de valeur relance l'onde depuis le nouveau point. Mode « adhesion ». */
  pulse?: number;
  className?: string;
}

const COLS = 50;
const ROWS = DOT_COUNT / COLS;
const SECTORS = 18;
const GOLDEN_ANGLE = Math.PI * (3 - Math.sqrt(5));

const GREEN_DIM = [38, 92, 60];
const KHAKI = [214, 212, 160];
const WHITE = [255, 255, 255];
const SHADES = 12;

const mix = (a: number[], b: number[], t: number) =>
  `rgb(${a.map((v, i) => Math.round(v + (b[i] - v) * t)).join(",")})`;
const SHADE_TABLE = Array.from({ length: SHADES + 1 }, (_, i) => mix(GREEN_DIM, KHAKI, i / SHADES));

const clamp01 = (v: number) => Math.min(1, Math.max(0, v));
const easeInOut = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const easeOut = (t: number) => 1 - Math.pow(1 - t, 3);

// Générateur déterministe : les trajectoires sont les mêmes à chaque visite.
const rand = (() => {
  let s = 1959;
  return () => ((s = (s * 16807) % 2147483647) / 2147483647);
})();

/**
 * Chaque point garde son identité d'un dessin à l'autre. On les range d'ouest
 * en est pour que les déplacements restent courts et lisibles.
 */
const DOTS = (() => {
  const byX = GABON_DOTS.map((_, i) => i).sort((a, b) => GABON_DOTS[a][0] - GABON_DOTS[b][0]);
  const dots = GABON_DOTS.map(([x, y]) => ({
    x,
    y,
    col: 0,
    row: 0,
    sector: 0,
    rank: 0,
    far: Math.hypot(x - LIBREVILLE[0], y - LIBREVILLE[1]),
    jitter: rand(),
    bend: (rand() - 0.5) * 2,
  }));
  for (let c = 0; c < COLS; c++) {
    byX
      .slice(c * ROWS, (c + 1) * ROWS)
      .sort((a, b) => dots[a].y - dots[b].y)
      .forEach((i, r) => {
        dots[i].col = c;
        dots[i].row = r;
      });
  }
  const bound = (j: number) => Math.round((j * DOT_COUNT) / SECTORS);
  for (let g = 0; g < 6; g++) {
    const group = byX.slice(bound(g * 3), bound(g * 3 + 3)).sort((a, b) => dots[a].y - dots[b].y);
    let n = 0;
    for (let k = 0; k < 3; k++) {
      const size = bound(g * 3 + k + 1) - bound(g * 3 + k);
      for (let r = 0; r < size; r++, n++) {
        dots[group[n]].sector = k * 6 + g;
        dots[group[n]].rank = r;
      }
    }
  }
  return dots;
})();

const FARTHEST = Math.max(...DOTS.map((d) => d.far));

/** Le point laissé libre pour le futur adhérent, au cœur du pays. */
const FREE_DOT = DOTS.reduce(
  (best, d, i) => (Math.hypot(d.x + 0.02, d.y + 0.02) < Math.hypot(DOTS[best].x + 0.02, DOTS[best].y + 0.02) ? i : best),
  0,
);

interface Layout {
  x: Float32Array;
  y: Float32Array;
  r: number;
  lit: (i: number) => number;
}

function buildLayouts(w: number, h: number, mode: Mode): Layout[] {
  const wide = w >= 1024;
  const pad = wide ? Math.max(40, (w - 1320) / 2) : 24;
  const make = (r: number, pos: (i: number) => [number, number], lit: Layout["lit"]): Layout => {
    const x = new Float32Array(DOT_COUNT);
    const y = new Float32Array(DOT_COUNT);
    for (let i = 0; i < DOT_COUNT; i++) [x[i], y[i]] = pos(i);
    return { x, y, r, lit };
  };

  if (mode === "adhesion") {
    const size = Math.min(w, h) * 0.94;
    return [make(MAP_PITCH * size * 0.36, (i) => [w / 2 + DOTS[i].x * size, h / 2 + DOTS[i].y * size], () => 0.55)];
  }

  const size = wide ? Math.min(h * 0.76, w * 0.46) : Math.min(w * 0.8, h * 0.4);
  const cx = wide ? w - pad - size / 2 : w / 2;
  const cy = wide ? h * 0.54 : 84 + size / 2;
  const map = make(MAP_PITCH * size * 0.36, (i) => [cx + DOTS[i].x * size, cy + DOTS[i].y * size], () => 1);

  // Trame de 50 × 22 points : 2 % de l'effectif par colonne.
  const pitch = Math.min((w - pad * 2) / COLS, (h * (wide ? 0.5 : 0.36)) / ROWS);
  // Les colonnes s'écartent un peu pour que la trame occupe toute la largeur du texte.
  const pitchX = Math.min((w - pad * 2) / COLS, pitch * 1.35);
  const top = wide ? h - 56 - pitch * ROWS : 104;
  const grid = (share: number) =>
    make(
      pitch * 0.34,
      (i) => [pad + (DOTS[i].col + 0.5) * pitchX, top + (DOTS[i].row + 0.5) * pitch],
      (i) => (DOTS[i].col < share * COLS ? 1 : 0),
    );

  const cellW = (w - pad * 2) / 6;
  const cellH = wide ? (h * 0.52) / 3 : Math.min(cellW * 1.15, (h * 0.38) / 3);
  const spread = (Math.min(cellW, cellH) * 0.44) / Math.sqrt(DOT_COUNT / SECTORS);
  const sTop = wide ? h - 48 - cellH * 3 : 100;
  const sectors = make(
    spread * 0.62,
    (i) => {
      const { sector, rank } = DOTS[i];
      const rad = spread * Math.sqrt(rank + 0.5);
      const a = rank * GOLDEN_ANGLE;
      // Sur grand écran, les groupes s'alignent sur la marge gauche du texte.
      const col = sector % 6;
      const x0 = pad + Math.min(cellW, cellH) * 0.46;
      const x1 = w - pad - Math.min(cellW, cellH) * 0.46;
      return [
        x0 + ((x1 - x0) * col) / 5 + Math.cos(a) * rad,
        sTop + (Math.floor(sector / 6) + 0.5) * cellH + Math.sin(a) * rad,
      ];
    },
    () => 1,
  );

  return [map, grid(0.8), grid(0.9), sectors];
}

export default function DotField({ mode, progress, pulse = 0, className }: DotFieldProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const pulseRef = useRef<() => void>(() => {});

  useEffect(() => {
    if (pulse > 0) pulseRef.current();
  }, [pulse]);

  useEffect(() => {
    const canvas = canvasRef.current;
    const ctx = canvas?.getContext("2d");
    if (!canvas || !ctx) return;

    const calm = window.matchMedia("(prefers-reduced-motion: reduce)");
    let w = 0;
    let h = 0;
    let layouts: Layout[] = [];
    let frame = 0;
    let visible = false;
    let bornAt: number | null = null;
    let waveAt = -1e9;
    let p = progress?.get() ?? 0;
    const pointer = { x: -9999, y: -9999, on: 0 };
    const push = new Float32Array(DOT_COUNT * 2);

    const resize = () => {
      const box = canvas.getBoundingClientRect();
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      w = box.width;
      h = box.height;
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      layouts = buildLayouts(w, h, mode);
      if (visible) request();
    };

    const buckets: number[][] = Array.from({ length: SHADES + 1 }, () => []);

    const draw = (now: number) => {
      frame = 0;
      if (!visible || !layouts.length) return;
      if (bornAt === null) bornAt = now;
      const still = calm.matches;
      const age = still ? 1e9 : now - bornAt;

      const goal = progress?.get() ?? 0;
      p = still ? Math.round(goal) : p + (goal - p) * 0.14;
      const seg = Math.min(layouts.length - 1, Math.floor(p));
      const from = layouts[seg];
      const to = layouts[Math.min(seg + 1, layouts.length - 1)];
      const local = clamp01((p - seg - 0.18) / 0.64);

      const origin = mode === "recit" ? LIBREVILLE : ([DOTS[FREE_DOT].x, DOTS[FREE_DOT].y] as const);
      const mapLayout = layouts[0];
      const scale = Math.abs(mapLayout.x[0] - mapLayout.x[DOT_COUNT - 1]) / Math.abs(DOTS[0].x - DOTS[DOT_COUNT - 1].x) || 1;
      const ox = mapLayout.x[0] + (origin[0] - DOTS[0].x) * scale;
      const oy = mapLayout.y[0] + (origin[1] - DOTS[0].y) * scale;

      // Une onde repart de Libreville toutes les six secondes tant que la carte est affichée.
      if (!still && mode === "recit" && age > 3200 && now - waveAt > 6000 && p < 0.1) waveAt = now;
      const wave = ((now - waveAt) / 2200) * FARTHEST * 1.25;
      const waveOn = !still && now - waveAt < 2200 ? 1 - p / 0.3 : 0;

      pointer.on += ((pointer.x > -999 ? 1 : 0) - pointer.on) * 0.1;
      const reach = Math.min(110, w * 0.12);

      ctx.clearRect(0, 0, w, h);
      for (const b of buckets) b.length = 0;

      for (let i = 0; i < DOT_COUNT; i++) {
        if (mode === "adhesion" && i === FREE_DOT) continue;
        const d = DOTS[i];
        const delay = (d.col / COLS) * 0.45 + d.jitter * 0.15;
        const t = from === to ? 0 : easeInOut(clamp01((local * 1.6 - delay) / 1));
        const arc = Math.sin(t * Math.PI) * d.bend * 46;
        let x = from.x[i] + (to.x[i] - from.x[i]) * t + arc * 0.5;
        let y = from.y[i] + (to.y[i] - from.y[i]) * t + arc;
        let r = from.r + (to.r - from.r) * t;
        let lit = from.lit(i) + (to.lit(i) - from.lit(i)) * t;

        const grow = easeOut(clamp01((age - 150 - (d.far / FARTHEST) * 1100) / 900));
        if (grow < 1) {
          x = ox + (x - ox) * (0.35 + 0.65 * grow);
          y = oy + (y - oy) * (0.35 + 0.65 * grow);
          r *= grow;
        }

        if (waveOn > 0) {
          const dist = mode === "recit" ? d.far : Math.hypot(d.x - origin[0], d.y - origin[1]);
          const near = clamp01(1 - Math.abs(dist - wave) / 0.09) * waveOn;
          r *= 1 + near * 0.35;
          lit = lit + (1 - lit) * near;
        }

        if (!still) {
          const dx = x - pointer.x;
          const dy = y - pointer.y;
          const gap = Math.hypot(dx, dy) || 1;
          const force = gap < reach ? Math.pow(1 - gap / reach, 2) * 34 * pointer.on : 0;
          push[i * 2] += ((dx / gap) * force - push[i * 2]) * 0.16;
          push[i * 2 + 1] += ((dy / gap) * force - push[i * 2 + 1]) * 0.16;
          x += push[i * 2];
          y += push[i * 2 + 1];
        }

        if (r > 0.1) buckets[Math.round(clamp01(lit) * SHADES)].push(x, y, r);
      }

      for (let s = 0; s <= SHADES; s++) {
        const b = buckets[s];
        if (!b.length) continue;
        ctx.fillStyle = SHADE_TABLE[s];
        ctx.beginPath();
        for (let k = 0; k < b.length; k += 3) {
          ctx.moveTo(b[k] + b[k + 2], b[k + 1]);
          ctx.arc(b[k], b[k + 1], b[k + 2], 0, Math.PI * 2);
        }
        ctx.fill();
      }

      if (mode === "adhesion") {
        // Le nouveau point arrive de la gauche, côté texte, et prend sa place.
        const t = easeInOut(clamp01((age - 1700) / 1300));
        const tx = mapLayout.x[FREE_DOT];
        const ty = mapLayout.y[FREE_DOT];
        const sx = w * 0.02;
        const sy = h * 0.92;
        const x = sx + (tx - sx) * t;
        const y = sy + (ty - sy) * t - Math.sin(t * Math.PI) * h * 0.18;
        const r = mapLayout.r * (3.2 - 1.2 * t);
        if (t === 1 && waveAt < 0 && !still) waveAt = now;
        ctx.fillStyle = mix(WHITE, WHITE, 1);
        ctx.globalAlpha = clamp01((age - 1400) / 300);
        ctx.beginPath();
        ctx.arc(x, y, r, 0, Math.PI * 2);
        ctx.fill();
        ctx.globalAlpha = 1;
      }

      // En mode calme, on ne redessine que si l'étape change.
      if (!still) request();
    };

    const request = () => {
      if (!frame) frame = requestAnimationFrame(draw);
    };

    pulseRef.current = () => {
      waveAt = performance.now();
      request();
    };

    const onMove = (e: PointerEvent) => {
      if (e.pointerType !== "mouse") return;
      const box = canvas.getBoundingClientRect();
      pointer.x = e.clientX - box.left;
      pointer.y = e.clientY - box.top;
    };
    const onLeave = () => {
      pointer.x = pointer.y = -9999;
    };

    const host = canvas.parentElement ?? canvas;
    const sizes = new ResizeObserver(resize);
    const views = new IntersectionObserver(
      ([entry]) => {
        visible = entry.isIntersecting;
        if (visible) request();
      },
      { threshold: mode === "adhesion" ? 0.35 : 0 },
    );
    sizes.observe(canvas);
    views.observe(canvas);
    host.addEventListener("pointermove", onMove);
    host.addEventListener("pointerleave", onLeave);
    const stop = progress?.on("change", () => calm.matches && request());

    return () => {
      cancelAnimationFrame(frame);
      sizes.disconnect();
      views.disconnect();
      host.removeEventListener("pointermove", onMove);
      host.removeEventListener("pointerleave", onLeave);
      stop?.();
    };
  }, [mode, progress]);

  return <canvas ref={canvasRef} aria-hidden="true" className={className} />;
}
