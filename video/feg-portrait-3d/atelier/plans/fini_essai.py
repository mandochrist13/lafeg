import sys, time; sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/b3d/tools")
from finish import *
d = "epreuves/essai_foret/"; f = 60
t = time.time(); E = read_exr(d+"%04d.exr" % f); cam = load_cam(d+"cams.json", f); print({k: v.shape for k, v in E.items()}, "lecture %.1f s" % (time.time()-t))
s = read_exr(d+"soleil.exr"); m = json.load(open(d+"soleil.json")); print("carte soleil", {k: v.shape for k, v in s.items()})
SUN = {"depth": s["depth"], "matrix": np.array(m["matrix"], np.float32), "bias": .6}
hit = E["alpha"] > .5 if E["alpha"].min() < .5 else np.linalg.norm(E["pos"], axis=-1) > 1e-3
print("touché", hit.mean(), "rgb max", E["rgb"].max(), "médiane", np.median(E["rgb"]))
save_png("out/ef_brut.png", to_display(E["rgb"], exposure=1.0))
F = dict(density=.012, z0=-4, falloff=11, floor=12, color=(.20, .22, .27), sun_color=(.95, .52, .27), sun_dir=(-.62, .74, .20), g=.62, steps=48, far=2600, noise=dict(scale=75, amount=.75, flat=2.4, wind=(.05, 0, 0)))
t = time.time(); r = fog(E["rgb"], E["pos"], hit, cam, F, SUN, f, 2); print("brume %.1f s" % (time.time()-t))
r = bloom(r, .07); r = vignette(r, .2)
im = grain(to_display(r, exposure=1.2), f); save_png("out/ef_fini.png", frame_1080(im))
