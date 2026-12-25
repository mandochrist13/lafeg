"""Tissu du drapeau (plan n10) : compile n10_tissu.c, simule, écrit lib/n10/<nom>.npz (P : positions par image, repère du drapeau) et <nom>.pc2.
Usage : venv/bin/python plans/n10_tissu.py <nom> [clé=valeur …]"""
import sys, os, ctypes as C, numpy as np, time, struct, subprocess
H0 = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(H0, "..", "lib", "n10"); nom = sys.argv[1]; K = dict(a.split("=") for a in sys.argv[2:]); k = lambda n, d: type(d)(K.get(n, d))
so = os.path.join(LIB, "tissu.so"); src = os.path.join(H0, "n10_tissu.c")
if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(src): subprocess.check_call(["gcc", "-O3", "-march=native", "-ffast-math", "-shared", "-fPIC", "-o", so, src, "-lm"])
NF = 153; L, H, NX, NZ = k("L", 10.0), k("H", 7.5), k("nx", 128), k("nz", 96); TS = k("ts", .85); PRE = k("pre", 170)
F = ["nx", "nz", "sub", "iters", "nf", "ntau", "nv", "coll"]; G = ["L", "H", "m", "g", "cn", "ct", "rho", "uc", "dtf", "tau0", "dtau", "turb", "tcell", "kst", "ksh", "kb", "visc", "tilt", "zmin", "rk", "x0k", "damp", "rc"]
class P(C.Structure): _fields_ = [(n, C.c_int) for n in F]+[(n, C.c_float) for n in G]
W, HN = NX+1, NZ+1; N = W*HN; hx, hz = L/NX, H/NZ; seed = k("seed", 3); rng = np.random.default_rng(seed)
# --- le vent en fonction du temps (secondes du plan, ralenties par TS)
dtau = .02; T0 = -(PRE/24*TS)-6; tau = np.arange(T0, NF/24*TS+2, dtau); film = tau/TS
def courbe(cles): c = np.array(cles, float); x = np.interp(film, c[:, 0], c[:, 1]); n = int(.25/dtau); w = np.hanning(2*n+1); return np.convolve(np.pad(x, n, mode="edge"), w/w.sum(), "valid")
def bande(f0, bw, s):                                                    # bruit étroit autour de f0 (Hz), écart type 1
    r = np.random.default_rng(s); n = len(tau); f = np.fft.rfftfreq(n, dtau); a = np.exp(-.5*((f-f0)/(bw*f0))**2)*np.exp(1j*r.random(len(f))*2*np.pi); x = np.fft.irfft(a, n); return x/x.std()
U1, U2 = k("u1", 4.6), k("u2", 9.0); T1, T2 = k("t1", 3.5), k("t2", 4.1)
U = courbe([(-99, U1), (T1, U1), (T2, U2*1.10), (T2+.7, U2), (99, U2)])*(1+k("ub", .10)*bande(.45, .5, seed+1))
Y = courbe([(-99, k("y1", .30)), (T1, k("y1", .30)), (T2, k("y2", .42)), (99, k("y2", .42))])*bande(k("f0", 1.25), k("bw", .30), seed+2)*1.0
D = np.radians(k("dir", 0.0))+np.radians(k("db", 5.0))*bande(.30, .5, seed+3)
# --- turbulence : trois composantes, volume périodique
n3 = 48; tc = k("tcell", .55); kk = np.fft.fftfreq(n3)*n3; kz_ = np.fft.rfftfreq(n3)*n3; KK = np.sqrt(kk[:, None, None]**2+kk[None, :, None]**2+kz_[None, None, :]**2); k0 = n3*tc/k("lt", 4.0)
amp = np.where(KK > 0, (KK/k0)**2/(1+(KK/k0)**2)**(17/6/1.0), 0)*np.exp(-(KK/(n3*.28))**2); vol = np.stack([np.fft.irfftn(np.fft.rfftn(rng.normal(size=(n3,)*3))*amp, s=(n3,)*3, axes=(0, 1, 2)) for _ in range(3)], -1); vol = (vol/vol.std((0, 1, 2))*np.array([.6, 1.0, .55])).astype(np.float32)
# --- longueurs au repos : coutures et ourlets un rien plus courts (fronces), tissu un peu irrégulier
lx, lz = np.full((HN, W), hx, np.float32), np.full((HN, W), hz, np.float32); fr = k("fronce", .010)
for j in (0, 1, NZ-1, NZ): lx[j] *= 1-fr*.8
for q in (NZ//3, 2*NZ//3): lx[q-0:q+1] *= 1-fr*.8
lz[:, NX-1:] *= 1-fr*.9
def flou(s, r): x = np.random.default_rng(s).normal(size=(HN, W)); import cv2; x = cv2.GaussianBlur(x, (0, 0), r); return (x/x.std()).astype(np.float32)
lx *= 1+k("irr", .003)*flou(seed+5, 5); lz *= 1+k("irr", .003)*flou(seed+6, 5)
pin = np.zeros((HN, W), np.uint8); na = k("attaches", 7); pin[np.round(np.linspace(0, NZ, na)).astype(int), 0] = 1
p = P(NX, NZ, k("sub", 36), k("it", 2), NF, len(tau), N, k("coll", 4), L, H, k("m", .85), 9.81*k("poids", .28)/k("m", .85), k("cn", 1.7), k("ct", .055), 1.2, k("uc", 6.0), TS/24, T0, dtau, k("turb", .22), tc, k("kst", 3e4), k("ksh", 700.), k("kb", .02), k("visc", .06), k("tilt", .025), k("zmin", -99.), 0, k("front", .45), k("damp", .05), k("rc", .058))
X, Z = np.meshgrid(np.linspace(0, L, W), np.linspace(-H/2, H/2, HN)); sag = np.radians(k("chute", 35)); x = np.stack([X*np.cos(sag), .15*np.sin(X*1.2), Z-X*np.sin(sag)*.9], -1).astype(np.float32).copy(); v = np.zeros_like(x); out = np.empty((NF, N, 3), np.float32)
f = lambda a, t=np.float32: np.ascontiguousarray(a, t).ctypes.data_as(C.c_void_p); keep = [np.ascontiguousarray(a, np.float32) for a in (U, D, Y, vol, lx, lz)]
t0 = time.time(); lib = C.CDLL(so); hits = lib.simule(C.byref(p), f(keep[0]), f(keep[1]), f(keep[2]), f(keep[3]), n3, f(keep[4]), f(keep[5]), f(pin, np.uint8), x.ctypes.data_as(C.c_void_p), v.ctypes.data_as(C.c_void_p), out.ctypes.data_as(C.c_void_p), PRE)
if not np.isfinite(out).all(): raise SystemExit("simulation instable")
np.savez_compressed(os.path.join(LIB, nom+".npz"), P=out.astype(np.float32), nx=NX, nz=NZ, L=L, H=H)
with open(os.path.join(LIB, nom+".pc2"), "wb") as g: g.write(struct.pack("<12siiffi", b"POINTCACHE2\0", 1, N, 1.0, 1.0, NF)); g.write(out.astype("<f4").tobytes())
G_ = out.reshape(NF, HN, W, 3); b = G_[:, :, -1]; e = np.linalg.norm(np.diff(G_, axis=2), axis=-1).mean((1, 2))/hx
print("%.0f s ; contacts %dk ; allongement %.3f ; battant toutes les 12 images : portée %s ; hauteur %s ; travers %s ; vitesse max %.1f m/s" % (time.time()-t0, hits, e.max(), np.round(np.hypot(b[::12, :, 0], b[::12, :, 1]).mean(1), 1).tolist(), np.round(b[::12, :, 2].mean(1), 1).tolist(), np.round(b[::12, :, 1].mean(1), 1).tolist(), np.linalg.norm(np.diff(out, axis=0), axis=-1).max()*24))
