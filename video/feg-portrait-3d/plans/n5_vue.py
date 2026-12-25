"""Repérage du plan n5 : masques de la carte, relief, puis aperçus lancés de rayons (numpy) depuis des caméras candidates."""
import sys, os, json, math, time
import numpy as np, cv2
cv2.setNumThreads(2)
B = "/tmp/claude-0/s/484716051818/scratchpad/b3d/"; LIB = B+"lib/"
LON0, LAT0 = 10.2316, -.6859
KX, KY = 111319.5*math.cos(math.radians(LAT0)), 110574.0
xy = lambda lo, la: ((np.asarray(lo, float)-LON0)*KX, (np.asarray(la, float)-LAT0)*KY)
E = json.load(open(LIB+"n5_osm/lamb.json"))["elements"]
R = np.vstack([np.hstack([cv2.imread(LIB+"n5_relief/t_13_%d_%d.png" % (x, y))[..., ::-1].astype(np.float32) for x in range(4322, 4336)]) for y in range(4106, 4119)]); SR = R[..., 0]*256+R[..., 1]+R[..., 2]/256-32768
def altitude(X, Y):
    lon, lat = X/KX+LON0, Y/KY+LAT0; n = 2**13; r = np.radians(lat); px, py = ((lon+180)/360*n-4322)*256-.5, ((1-np.arcsinh(np.tan(r))/math.pi)/2*n-4106)*256-.5
    return cv2.remap(SR, px.astype(np.float32), py.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def anneaux(ways):
    """assemble des chemins ouverts en anneaux."""
    W = [list(map(tuple, w)) for w in ways]; out = []
    while W:
        r = W.pop(0)
        while r[0] != r[-1]:
            for i, w in enumerate(W):
                if w[0] == r[-1]: r += w[1:]; W.pop(i); break
                if w[-1] == r[-1]: r += w[::-1][1:]; W.pop(i); break
                if w[-1] == r[0]: r = w[:-1]+r; W.pop(i); break
                if w[0] == r[0]: r = w[::-1][:-1]+r; W.pop(i); break
            else: break
        out.append(np.array(r))
    return out
def eaux():
    ext, trous = [], []
    for e in E:
        if e.get("tags", {}).get("natural") != "water": continue
        if e["type"] == "way": ext.append(np.stack(xy([q["lon"] for q in e["geometry"]], [q["lat"] for q in e["geometry"]]), -1)); continue
        g = {"outer": [], "inner": []}
        for m in e["members"]:
            if m.get("geometry"): g[m.get("role") or "outer"].append([(q["lon"], q["lat"]) for q in m["geometry"] if q])
        for k, l in (("outer", ext), ("inner", trous)):
            for a in anneaux(g[k]): l.append(np.stack(xy(a[:, 0], a[:, 1]), -1))
    return ext, trous
if __name__ == "__main__":
    ext, trous = eaux(); print("anneaux", len(ext), len(trous)); m = 8.0; X0, X1, Y0, Y1 = -9000, 11000, -9000, 9400; W, H = int((X1-X0)/m), int((Y1-Y0)/m)
    P = lambda p: np.round(np.stack([(p[:, 0]-X0)/m-.5, (Y1-p[:, 1])/m-.5], -1)*16).astype(np.int32)
    eau = np.zeros((H, W), np.uint8)
    for p in ext: cv2.fillPoly(eau, [P(p)], 255, cv2.LINE_8, 4)
    for p in trous: cv2.fillPoly(eau, [P(p)], 0, cv2.LINE_8, 4)
    X, Y = np.meshgrid(X0+(np.arange(W)+.5)*m, Y1-(np.arange(H)+.5)*m); z = altitude(X, Y)
    print("eau : altitude", np.percentile(z[eau > 0], [2, 25, 50, 75, 98])); bat = np.zeros((H, W), np.uint8)
    for e in E:
        if "building" in e.get("tags", {}) and e["type"] == "way": cv2.fillPoly(bat, [P(np.stack(xy([q["lon"] for q in e["geometry"]], [q["lat"] for q in e["geometry"]]), -1))], 255, cv2.LINE_8, 4)
    rte = np.zeros((H, W), np.uint8)
    for e in E:
        t = e.get("tags", {})
        if e["type"] == "way" and "highway" in t: cv2.polylines(rte, [P(np.stack(xy([q["lon"] for q in e["geometry"]], [q["lat"] for q in e["geometry"]]), -1))], False, 255 if t["highway"] in ("trunk", "secondary", "tertiary") else 120, 2 if t["highway"] == "trunk" else 1, cv2.LINE_8, 4)
    np.savez_compressed(LIB+"n5_donnees/reperage.npz", eau=eau, z=z.astype(np.float32), bat=bat, rte=rte, cadre=np.array([X0, X1, Y0, Y1, m]))
    im = np.dstack([np.clip(z*1.2, 0, 255)]*3).astype(np.uint8); im[..., 1] = np.clip(im[..., 1]+40, 0, 255); im[eau > 0] = (200, 150, 60); im[bat > 0] = (240, 240, 240); im[(rte > 0)] = (80, 200, 255)
    for k in range(-9000, 11000, 1000):
        i = int((k-X0)/m); j = int((Y1-k)/m)
        if 0 <= i < W: cv2.line(im, (i, 0), (i, H), (0, 0, 90), 1); cv2.putText(im, str(k), (i+3, 14), 0, .45, (0, 0, 255), 1)
        if 0 <= j < H: cv2.line(im, (0, j), (W, j), (0, 0, 90), 1); cv2.putText(im, str(k), (3, j-3), 0, .45, (0, 0, 255), 1)
    cv2.imwrite(B+"epreuves/n5/carte.jpg", im[int((Y1-6500)/m):int((Y1+5500)/m), int((-6000-X0)/m):int((7500-X0)/m)])
