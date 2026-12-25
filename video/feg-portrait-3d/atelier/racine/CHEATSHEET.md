# Antisèche Blender 5.3.1 sans écran : plans photoréalistes, Cycles sur processeur

Binaire testé : 5.3.1 (6dba84d904e6), Python 3.13, 4 cœurs, sans GPU. Les blocs `python` ont été exécutés à la suite dans ce binaire : mis bout à bout, ils forment un seul script. 1 unité = 1 m, Z en haut.

**L'essentiel, mesuré (détail en 17)**
1. 16 échantillons + OIDN `HIGH`/`ACCURATE` : bien mieux que 32 échantillons sans débruiteur (38,6 contre 17,8 dB en intérieur, 35,1 contre 31,7 en extérieur), en deux fois moins de temps.
2. Pour aller plus vite, baisser les échantillons (8 en épreuve), pas la définition : à temps égal, 2 à 5 dB de mieux.
3. En intérieur vitré, garder les caustiques et 4 rebonds diffus. Couper les caustiques fait gagner 9 % de temps et perdre 27 % de lumière.
4. Un seul processus par plan (`rendre`), données persistantes, et peu de processus lourds à la fois : la mémoire est commune (voir 18).
5. Tout à l'échelle réelle : grain, biseaux, profondeur de champ et brume en dépendent.

## 1. Ligne de commande
```bash
B3D=/tmp/claude-0/s/484716051818/scratchpad/b3d; BL=$B3D/blender-5.3.1-linux-x64/blender
# un script : ce qui suit « -- » arrive dans sys.argv ; --python-exit-code AVANT --python, sinon Blender sort en 0 même si le script plante
nice -n 10 $BL -b -t 2 --factory-startup --disable-autoexec --python-exit-code 3 --python plan.py -- --images 1-96
# une plage d'un .blend : les options s'exécutent dans l'ordre, donc -a ou -f en DERNIER ; -j 4 = une image sur quatre ; -f accepte 1,5..8
nice -n 10 $BL -b --disable-autoexec scene.blend -t 2 -E CYCLES -o "$B3D/epreuves/im_####" -F PNG -x 1 -s 1 -e 96 -j 4 -a
# où passe le temps : --log cycles --log-level info --log-file c.log, puis lire « Full path tracing report » (Path Tracing, Denoiser)
# assemblage : sans out_color_matrix, ffmpeg décale les couleurs (écart mesuré : jusqu'à 20 sur 255)
ffmpeg -framerate 24 -i im_%04d.png -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -crf 16 -color_primaries bt709 -color_trc bt709 -colorspace bt709 plan.mp4
```
`-t` l'emporte sur `scene.render.threads`. Pour lire des EXR hors de Blender, `$B3D/blender-5.3.1-linux-x64/5.3/python/bin/python3.13 -I script.py` contient déjà `numpy` et `OpenEXR`.

## 2. Scène vide et petites fonctions (tout le reste s'appuie dessus)
```python
import bpy, bmesh, math, os, random, time, numpy as np
from mathutils import Vector, Matrix
from bpy_extras import anim_utils
B3D = '/tmp/claude-0/s/484716051818/scratchpad/b3d'
SORTIE = globals().get('SORTIE', B3D + '/epreuves')
ECH = B3D + '/cheat/dl/'                                  # échantillons CC0 des tests ; la bibliothèque commune est dans B3D/lib/
def scene_vide(l=480, h=270, ips=24):
    bpy.ops.wm.read_factory_settings(use_empty=True)      # 0 objet ; monde et caméra = None ; moteur EEVEE ; garde l'option -t
    s = bpy.context.scene; r = s.render                   # scènes, matières et objets créés AVANT cet appel sont détruits (ReferenceError)
    r.engine = 'CYCLES'                                   # BLENDER_EEVEE | BLENDER_WORKBENCH | CYCLES
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = l, h, 100, ips
    r.compositor_device = 'CPU'                           # le défaut 'GPU' échoue sans écran, puis se rabat : 0,5 s perdue par image
    s.world = bpy.data.worlds.new('Monde'); return s      # monde et matériaux neufs ont déjà leurs nœuds ; use_nodes est obsolète, sans effet
def lier(o): bpy.context.scene.collection.objects.link(o); return o
def noeud(t, type_, entrees=None, **props):
    """crée un nœud ; entrees = {nom ou rang : valeur, ou sortie d'un autre nœud}"""
    n = t.nodes.new(type_)
    for k, v in props.items(): setattr(n, k, v)           # les propriétés d'abord : elles changent les entrées actives
    for k, v in (entrees or {}).items():
        if isinstance(v, bpy.types.NodeSocket): t.links.new(v, n.inputs[k])
        else: n.inputs[k].default_value = v
    return n
def viser(o, cible): o.rotation_euler = (Vector(cible) - o.location).to_track_quat('-Z', 'Y').to_euler()     # caméra ou lampe
s = scene_vide()
```

## 3. Cycles sur processeur
```python
def cycles(s, spp=16, fils=2, rebonds=(8, 4, 4, 8, 8)):   # total, diffus (3 : −2 % de lumière), brillant, transmission, transparence (feuilles découpées)
    c, r = s.cycles, s.render; c.device = 'CPU'; r.threads_mode, r.threads = 'FIXED', fils
    c.samples, c.use_adaptive_sampling, c.adaptive_threshold, c.adaptive_min_samples = spp, False, .02, 16       # défauts (.01, min 0 = auto) : sans effet sous 64 éch.
    c.use_denoising, c.denoiser = True, 'OPENIMAGEDENOISE'                       # seul débruiteur proposé sur cette machine
    c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'        # RGB (−2,6 dB) | RGB_ALBEDO | RGB_ALBEDO_NORMAL
    c.denoising_prefilter, c.denoising_quality = 'ACCURATE', 'HIGH'              # NONE | FAST | ACCURATE ; HIGH | BALANCED | FAST
    c.use_light_tree = True                               # +2 dB avec 90 lampes, neutre avec 2
    c.use_guiding = False                                 # guidage de chemins (processeur) ; aussi use_surface_guiding, use_volume_guiding, guiding_training_samples
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = rebonds; c.volume_bounces = 0
    c.caustics_reflective = c.caustics_refractive = True; c.blur_glossy = 1.     # les couper assombrit un intérieur vitré : voir les mesures
    c.sample_clamp_direct, c.sample_clamp_indirect = 0., 10.                     # descendre à 3 seulement contre des lucioles tenaces ; 1 assombrit de 9 %
    c.seed, c.use_animated_seed = 0, True                 # bruit différent à chaque image
    r.use_persistent_data = True                          # garde géométrie et textures en mémoire d'une image à la suivante, dans le même processus
cycles(s)
```

## 4. Couleur : AgX
```python
v = s.view_settings; s.display_settings.display_device = 'sRGB'
v.view_transform, v.look = 'AgX', 'AgX - Medium High Contrast'                   # sans look, AgX est plat ; garder le préfixe « AgX - »
v.exposure, v.gamma = 0., 1.                                                     # exposure en diaphragmes : régler la lumière d'ensemble ici
v.use_white_balance, v.white_balance_temperature = False, 6500.                  # comme sur un boîtier : 3200 refroidit l'image, 9000 la réchauffe
```
Looks : `None`, `AgX - ` + `Punchy`, `Greyscale`, `Very High Contrast`, `High Contrast`, `Medium High Contrast`, `Base Contrast`, `Medium Low Contrast`, `Low Contrast`, `Very Low Contrast`. Autres rendus : `Standard`, `ACES 1.3`,
`ACES 2.0`, `Khronos PBR Neutral`, `Filmic`, `False Color`, `Raw`. AgX change les aplats : un blanc émissif de force 1 sort à 208/255, un bleu (40, 60, 190) devient (13, 76, 185). Un logo aux couleurs exactes se pose en 2D après le rendu.

## 5. Compositing : la pile d'effets de la 5.3
`scene.node_tree` a disparu, `scene.compositing_node_group` est obsolète. On empile des groupes dans `scene.compositor_effects` : le premier reçoit le rendu, chacun reçoit la sortie du précédent.
Il n'y a plus de nœuds Composite, Math ni Mix propres au compositing : prendre `NodeGroupOutput`, `ShaderNodeMath`, `ShaderNodeMix`, `ShaderNodeMapRange`, `ShaderNodeRGBCurve`…
```python
ESSENTIELS = os.path.join(bpy.utils.system_resource('DATAFILES', path='assets/nodes'), 'compositing_nodes_essentials.blend')
def effet(s, nom):
    """effet vide, à câbler soi-même ; renvoie (arbre, image entrante, image sortante)"""
    t = bpy.data.node_groups.new(nom, 'CompositorNodeTree')
    for sens in ('INPUT', 'OUTPUT'): t.interface.new_socket('Image', in_out=sens, socket_type='NodeSocketColor')
    s.compositor_effects.new(nom).node_group = t          # couper : effet.enable_for_render = False ; vider : s.compositor_effects.clear()
    return t, t.nodes.new('NodeGroupInput').outputs['Image'], t.nodes.new('NodeGroupOutput').inputs['Image']
def livre(s, nom, **reglages):
    """effet fourni avec Blender ; réglages = noms des entrées, espaces remplacés par « _ »"""
    if nom not in bpy.data.node_groups:
        with bpy.data.libraries.load(ESSENTIELS) as (src, dst): dst.node_groups = [nom]
    g = bpy.data.node_groups[nom]; e = s.compositor_effects.new(nom); e.node_group = g
    ident = {i.name: i.identifier for i in g.interface.items_tree if i.item_type == 'SOCKET' and i.in_out == 'INPUT'}
    for k, v in reglages.items(): getattr(e.properties.inputs, ident[k.replace('_', ' ')]).value = v
    return e
def brume(s, debut=6, longueur=30, force=.7, couleur=(.55, .62, .72)):
    s.view_layers[0].use_pass_mist = True                 # Mist est lissée aux bords ; une brume tirée de Depth y fait des escaliers
    b = s.world.mist_settings; b.start, b.depth, b.falloff = debut, longueur, 'LINEAR'                  # ou QUADRATIC, INVERSE_QUADRATIC
    t, entree, sortie = effet(s, 'Brume'); rl = noeud(t, 'CompositorNodeRLayers', scene=s)
    k = noeud(t, 'ShaderNodeMath', {0: rl.outputs['Mist'], 1: force}, operation='MULTIPLY')
    t.links.new(noeud(t, 'ShaderNodeMix', {'Factor': k.outputs[0], 'A': entree, 'B': (*couleur, 1)}, data_type='RGBA').outputs['Result'], sortie)
brume(s)
livre(s, 'Bloom', Strength=.35, Size=.5, Threshold=1.)    # halo ; variantes : nœud CompositorNodeGlare, entrée 'Type' = 'Fog Glow', 'Streaks', 'Ghosts', 'Sun Beams'…
livre(s, 'Chromatic Aberration', Factor=.03)              # .2 par défaut : beaucoup trop
livre(s, 'Vignette', Factor=.45, Feather=.7)
livre(s, 'Sensor Noise', Luminance_Noise=.05, Chroma_Noise=.02, Animated=True)       # Animated=False par défaut : grain figé d'une image à l'autre
```
Autres groupes livrés : `Film Grain` (`Preset`='35 mm Portra 400', `Factor`, `ISO`, `Animated`), `Split Toning`, `Tune Image`, `Unsharp Mask` (liseré noir autour des lampes sur une image linéaire). Coût : 0 à 0,1 s par effet à 480 x 270.

## 6. Passes utiles
```python
vl = s.view_layers[0]; vl.use_pass_z = vl.use_pass_mist = vl.use_pass_normal = vl.use_pass_position = vl.use_pass_diffuse_color = True
vl.use_pass_cryptomatte_object = True                     # détourage par objet ; aussi use_pass_emit, use_pass_ambient_occlusion, use_pass_vector…
vl.cycles.denoising_store_passes = True                   # ajoute Denoising Albedo, Denoising Normal, Denoising Depth ; Noisy Image = image avant OIDN
```
Sorties du nœud `CompositorNodeRLayers` : `Image`, `Depth` (et non `Z`), `Mist`, `Normal`, `Position`, `Diffuse Color` (l'albédo), `Vector`, `CryptoObject00`… Dans l'EXR multicouche, une partie par passe :
`ViewLayer.Depth` (canal `ViewLayer.Depth.Z`), `ViewLayer.Mist`, `ViewLayer.Normal` (`.X`, `.Y`, `.Z`), `ViewLayer.Diffuse Color`. La passe `Vector` est nulle quand le flou de mouvement est actif.

## 7. Caméra : focale, mise au point, flou de mouvement
```python
def camera(s, pos, cible, focale=35, f=None, lames=7):
    c = bpy.data.cameras.new('Cam'); o = lier(bpy.data.objects.new('Cam', c)); s.camera = o; o.location = pos; viser(o, cible)
    c.lens, c.sensor_width, c.clip_start, c.clip_end = focale, 36, .01, 5000          # clip_start .1 par défaut : coupe les gros plans
    if f: c.dof.use_dof, c.dof.aperture_fstop, c.dof.aperture_blades, c.dof.focus_distance = True, f, lames, (Vector(cible) - o.location).length
    return o
cam = camera(s, (0, -7, 2), (0, 5, 1), 50, f=2.8)
net = lier(bpy.data.objects.new('Net', None)); cam.data.dof.focus_object = net       # l'objet visé l'emporte sur focus_distance
for im, p in ((1, (-2, 0, 1)), (48, (2.8, 15, 1))): net.location = p; net.keyframe_insert('location', frame=im)
# variante sans objet : cam.data.dof.focus_distance = 6.5 ; cam.data.dof.keyframe_insert('focus_distance', frame=1)
r = s.render; r.use_motion_blur, r.motion_blur_shutter, r.motion_blur_position = True, .5, 'CENTER'         # .5 = obturateur à 180° ; START | CENTER | END
```
Le flou de mouvement ne voit que les mouvements en clés (ou contraintes animées), pas une position posée par script avant chaque image. Le couper sur un objet : `o.cycles.use_motion_blur = False`.

## 8. Animation : clés, courbes, trajectoires lissées
`action.fcurves` n'existe plus : une action contient des emplacements (slots), un par objet ou bloc de données animé, et chaque emplacement a ses courbes.
```python
def courbes(bloc):                                        # bloc : objet, cam.data, mat.node_tree… tout ce qui a animation_data
    return anim_utils.animdata_get_channelbag_for_assigned_slot(bloc.animation_data).fcurves
def adoucir(bloc, interp='SINE', sens='EASE_IN_OUT'):     # LINEAR CONSTANT BEZIER SINE QUAD CUBIC QUART QUINT EXPO CIRC BACK BOUNCE ELASTIC
    for f in courbes(bloc):
        for k in f.keyframe_points: k.interpolation, k.easing = interp, sens          # AUTO | EASE_IN | EASE_OUT | EASE_IN_OUT
adoucir(net, 'CUBIC')
def smoother(x): x = max(0, min(1, x)); return x*x*x*(x*(6*x - 15) + 10)              # vitesse et accélération nulles aux deux bouts
def catmull(pts, u):                                      # courbe lisse passant par tous les points, u de 0 à 1
    n = len(pts) - 1; x = min(u*n, n - 1e-9); i = int(x); f = x - i; a, b, c, d = (Vector(pts[max(0, min(n, j))]) for j in (i - 1, i, i + 1, i + 2))
    return .5*(2*b + (c - a)*f + (2*a - 5*b + 4*c - d)*f*f + (3*b - a - 3*c + d)*f**3)
def filmer(cam, positions, cibles, f0, f1):               # une clé linéaire par image : ni à-coup ni rebond, et le flou de mouvement fonctionne
    cam.rotation_mode = 'QUATERNION'; avant = None
    for im in range(f0 - 1, f1 + 2):                      # une image de marge de chaque côté pour l'obturateur
        u = smoother((im - f0)/(f1 - f0)); p = catmull(positions, u); q = (catmull(cibles, u) - p).to_track_quat('-Z', 'Y')
        if avant and q.dot(avant) < 0: q.negate()         # sinon l'interpolation fait un tour complet entre deux images
        avant = q; cam.location, cam.rotation_quaternion = p, q
        for c in ('location', 'rotation_quaternion'): cam.keyframe_insert(c, frame=im)
    adoucir(cam, 'LINEAR')
filmer(cam, [(-3, -8, 1.5), (0, -7, 2.2), (4, -4, 3)], [(0, 3, 1), (0, 3, 1), (1, 4, 1)], 1, 48)
def tremble(cam, force=.5):                               # caméra portée, à poser après filmer() ; écart moyen mesuré : .27° pour force=1
    for k, f in enumerate(courbes(cam)):
        if 'rotation' in f.data_path: m = f.modifiers.new('NOISE'); m.scale, m.strength, m.phase, m.depth = 18, math.radians(force), 37*k, 1
tremble(cam)
```
Clés posées à la main et saccadées : `f.modifiers.new('SMOOTH')` (filtre gaussien : `sigma`, `filter_width`) les lisse sans les modifier. Rail : contrainte `FOLLOW_PATH` sur une courbe (`use_fixed_location=True`, `offset_factor` en clés, `cam.location` à zéro) + `TRACK_TO`.

## 9. Ciel procédural et HDRI
```python
def ciel(s, hauteur=20, azimut=0, force=.1, disque=True, air=1., aerosol=1., ozone=1.):     # soleil vers +Y pour azimut 0, vers +X pour 90
    t = s.world.node_tree; k = noeud(t, 'ShaderNodeTexSky', sky_type='MULTIPLE_SCATTERING')            # ou SINGLE_SCATTERING ; NISHITA n'existe plus
    k.sun_elevation, k.sun_rotation, k.sun_disc = math.radians(hauteur), math.radians(azimut), disque
    k.air_density, k.aerosol_density, k.ozone_density = air, aerosol, ozone      # aerosol a remplacé dust ; aussi altitude, sun_size, sun_intensity
    b = t.nodes['Background']; t.links.new(k.outputs[0], b.inputs['Color']); b.inputs['Strength'].default_value = force; return k      # force 1 : exposure ≈ -5
# PREETHAM et HOSEK_WILKIE (anciens modèles) se règlent avec k.sun_direction, k.turbidity, k.ground_albedo ; ils n'ont pas de disque solaire
def hdri(s, chemin, rotation=0, force=1., fond=None):     # rotation en degrés autour de Z ; fond=(r, v, b) : couleur vue par la caméra, éclairage inchangé
    t = s.world.node_tree; b = t.nodes['Background']; mp = noeud(t, 'ShaderNodeMapping', {'Vector': noeud(t, 'ShaderNodeTexCoord').outputs['Generated']})
    mp.inputs['Rotation'].default_value[2] = math.radians(rotation)
    e = noeud(t, 'ShaderNodeTexEnvironment', {'Vector': mp.outputs[0]}); e.image = bpy.data.images.load(chemin, check_existing=True)
    t.links.new(e.outputs[0], b.inputs['Color']); b.inputs['Strength'].default_value = force
    if fond:
        f = noeud(t, 'ShaderNodeBackground', {'Color': (*fond, 1)}); cam_ = noeud(t, 'ShaderNodeLightPath').outputs['Is Camera Ray']
        t.links.new(noeud(t, 'ShaderNodeMixShader', {'Factor': cam_, 1: b.outputs[0], 2: f.outputs[0]}).outputs[0], t.nodes['World Output'].inputs['Surface'])
    return mp                                             # la rotation s'anime : mp.inputs['Rotation'].keyframe_insert('default_value', index=2, frame=1)
def azimut_soleil(chemin):                                # azimut du point le plus lumineux, même convention que ciel() ; à l'image : azimut + rotation
    i = bpy.data.images.load(chemin, check_existing=True); l, h = i.size; a = np.empty(l*h*4, np.float32); i.pixels.foreach_get(a)
    return ((np.argmax(a.reshape(h, l, 4)[..., :3].sum(2).max(0)) + .5)/l*360 - 90) % 360
CIEL = ECH + 'hdri_kloofendal/kloofendal_48d_partly_cloudy_puresky_1k.hdr'; hdri(s, CIEL, rotation=200 - azimut_soleil(CIEL))      # soleil derrière la caméra, à 200°
LIVRES = bpy.utils.system_resource('DATAFILES', path='studiolights/world')       # 8 HDRI 1k livrés : city courtyard forest interior night studio sunrise sunset (.exr)
```

## 10. Principled BSDF : noms exacts en 5.3.1 (et valeurs par défaut)
- `Base Color` .8 · `Metallic` 0 · `Roughness` .5 · `IOR` 1.5 · `Alpha` 1 · `Thin Wall` False (booléen) · `Normal` · `Diffuse Roughness` 0 · `Specular IOR Level` .5 · `Specular Tint` · `Anisotropic` 0 · `Anisotropic Rotation` 0 · `Tangent`
- `Subsurface Weight` 0 · `Subsurface Radius` (1, .2, .1) · `Subsurface Scale` .005 · `Subsurface IOR` 1.4 (active en `RANDOM_WALK_SKIN` seulement) · `Subsurface Anisotropy` 0 · `Transmission Weight` 0 · `Transmission Dispersion Scale` 0 · `Transmission Dispersion Abbe Number` 20
- `Coat Weight` 0 · `Coat Roughness` .03 · `Coat IOR` 1.5 · `Coat Tint` · `Coat Normal` · `Sheen Weight` 0 · `Sheen Roughness` .5 · `Sheen Tint` · `Emission Color` · `Emission Strength` 0 · `Thin Film Thickness` 0 · `Thin Film IOR` 1.33

Les anciens noms (`Specular`, `Transmission`, `Subsurface`, `Emission`, `Clearcoat`, `Sheen`) lèvent `KeyError`. Propriétés du nœud : `distribution` GGX | MULTI_GGX ; `subsurface_method` BURLEY | RANDOM_WALK | RANDOM_WALK_SKIN | RANDOM_WALK_LEGACY.
```python
def mat(nom, **ent):                                      # mat('Or', Base_Color=(1, .77, .31), Metallic=1) → (matériau, arbre, nœud) ; couleurs LINÉAIRES
    m = bpy.data.materials.new(nom); t = m.node_tree; b = t.nodes['Principled BSDF']
    for k, v in ent.items(): e = b.inputs[k.replace('_', ' ')]; e.default_value = (*v, 1) if e.type == 'RGBA' and len(v) == 3 else v
    return m, t, b
def objet(t): return noeud(t, 'ShaderNodeTexCoord').outputs['Object']            # coordonnées en mètres si l'échelle de l'objet est appliquée
def bosses(t, b, hauteur, force, distance): t.links.new(noeud(t, 'ShaderNodeBump', {'Height': hauteur, 'Strength': force, 'Distance': distance}).outputs[0], b.inputs['Normal'])
def rugosite(t, b, val, mini, maxi): t.links.new(noeud(t, 'ShaderNodeMapRange', {'Value': val, 'To Min': mini, 'To Max': maxi}).outputs[0], b.inputs['Roughness'])
def laiton_brosse():                                      # brossage circulaire autour de l'axe Z de l'objet (socle, médaille, bouton)
    m, t, b = mat('Laiton', Base_Color=(.91, .778, .423), Metallic=1, Anisotropic=.8)
    t.links.new(noeud(t, 'ShaderNodeTangent', direction_type='RADIAL', axis='Z').outputs[0], b.inputs['Tangent'])
    rayon = noeud(t, 'ShaderNodeVectorMath', {0: objet(t)}, operation='LENGTH').outputs['Value']
    n = noeud(t, 'ShaderNodeTexNoise', {'W': rayon, 'Scale': 120., 'Detail': 3.}, noise_dimensions='1D').outputs['Factor']
    rugosite(t, b, n, .14, .34); bosses(t, b, n, .15, .0005); return m
def cuir(couleur=(.10, .035, .018), grain=.0016):         # grain en mètres : à l'échelle réelle, sinon invisible ou en écailles
    m, t, b = mat('Cuir', Base_Color=couleur, Specular_IOR_Level=.45, Sheen_Weight=.08); co = objet(t)
    de = noeud(t, 'ShaderNodeTexNoise', {'Vector': co, 'Scale': .6/grain, 'Detail': 2.}).outputs['Color']             # déforme les cellules
    po = noeud(t, 'ShaderNodeVectorMath', {0: de, 1: (grain*.8,)*3, 2: co}, operation='MULTIPLY_ADD').outputs[0]
    vo = noeud(t, 'ShaderNodeTexVoronoi', {'Vector': po, 'Scale': 1/grain}, feature='DISTANCE_TO_EDGE').outputs['Distance']
    bosses(t, b, noeud(t, 'ShaderNodeMapRange', {'Value': vo, 'From Max': .3}, interpolation_type='SMOOTHSTEP').outputs[0], .6, grain*.15)
    rugosite(t, b, noeud(t, 'ShaderNodeTexNoise', {'Vector': co, 'Scale': 40., 'Detail': 6.}).outputs['Factor'], .3, .6); return m
def papier(couleur=(.80, .78, .72)):                      # feuille = simple plan, un peu translucide
    m, t, b = mat('Papier', Base_Color=couleur, Roughness=.85, Diffuse_Roughness=.6, Specular_IOR_Level=.3, Thin_Wall=True, Subsurface_Weight=.35)
    bosses(t, b, noeud(t, 'ShaderNodeTexNoise', {'Vector': objet(t), 'Scale': 900., 'Detail': 5.}).outputs['Factor'], .35, .0003); return m
def bois_verni(sombre=(.07, .027, .01), clair=(.16, .06, .022)):                 # fil selon X ; « Coat Normal » non relié : le vernis reste lisse
    m, t, b = mat('Bois verni', Roughness=.45, Coat_Weight=1., Coat_Roughness=.04)
    v = noeud(t, 'ShaderNodeMapping', {'Vector': objet(t), 'Scale': (1.5, 14, 14)}).outputs[0]
    n = noeud(t, 'ShaderNodeTexNoise', {'Vector': v, 'Scale': 2.5, 'Detail': 8., 'Distortion': .6}).outputs['Factor']
    cr = noeud(t, 'ShaderNodeValToRGB', {'Factor': n}); e = cr.color_ramp.elements; t.links.new(cr.outputs[0], b.inputs['Base Color'])
    e[0].position, e[0].color, e[1].position, e[1].color = .35, (*sombre, 1), .68, (*clair, 1); bosses(t, b, n, .3, .001); return m
def verre(mince=False): return mat('Verre', Base_Color=(1, 1, 1), Roughness=0, IOR=1.5, Transmission_Weight=1, Thin_Wall=mince)[0]
```
`verre(True)` sur un simple plan : vitre qui laisse passer le soleil. `verre()`, pour un volume fermé, projette une ombre pleine dès que les caustiques sont coupées ; une vitre mince dépolie (`Roughness` > 0) aussi (lumière au sol : 1 %, contre 92 % sous une vitre mince lisse).

## 11. Textures PBR : projection boîte et relief réel
```python
def pbr_boite(nom, dossier, taille=2., relief=.03, reel=True, fondu=.25):        # cartes *_diff_*, *_rough_*, *_disp_* ; taille (répétition) et relief en mètres
    m, t, b = mat(nom); mp = noeud(t, 'ShaderNodeMapping', {'Vector': objet(t), 'Scale': (1/taille,)*3}).outputs[0]
    def img(cle, espace):
        f = next(x for x in sorted(os.listdir(dossier)) if f'_{cle}_' in x); n = noeud(t, 'ShaderNodeTexImage', {'Vector': mp}, projection='BOX', projection_blend=fondu)
        n.image = bpy.data.images.load(os.path.join(dossier, f), check_existing=True); n.image.colorspace_settings.name = espace; return n.outputs['Color']
    t.links.new(img('diff', 'sRGB'), b.inputs['Base Color']); t.links.new(img('rough', 'Non-Color'), b.inputs['Roughness'])
    d = noeud(t, 'ShaderNodeDisplacement', {'Height': img('disp', 'Non-Color'), 'Midlevel': .5, 'Scale': relief}).outputs[0]
    t.links.new(d, t.nodes['Material Output'].inputs['Displacement'])
    m.displacement_method = 'BOTH' if reel else 'BUMP'; return m                 # BUMP (défaut) : simulé ; DISPLACEMENT : réel ; BOTH : réel + détail simulé
def subdiv(o, pixels=2.):                                 # dés adaptés à la distance ; sans elle, BOTH ne déplace que les sommets existants : presque rien
    q = o.modifiers.new('Des', 'SUBSURF'); q.subdivision_type, q.use_adaptive_subdivision = 'SIMPLE', True      # n'est plus « expérimental »
    q.adaptive_space, q.adaptive_pixel_size = 'PIXEL', pixels; return q
bpy.ops.mesh.primitive_plane_add(size=16, location=(0, 4, 0)); sol = bpy.context.object
sol.data.materials.append(pbr_boite('Paves', ECH + 'tex_cobblestone_floor_04')); subdiv(sol)
def deplier(o, taille=2.):                                # vraies UV en projection boîte, à l'échelle réelle ; obligatoire pour une carte de normales
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.cube_project(cube_size=taille, correct_aspect=False); bpy.ops.object.mode_set(mode='OBJECT')
```
Carte de normales (`nor_gl`, nœud `ShaderNodeNormalMap`) sur un maillage sans UV : relief faux, éclairé à l'envers d'un côté de l'objet, car les tangentes viennent des UV. Soit `deplier(o, taille)` avant, soit la hauteur (`disp`) comme ici. Arêtes vives + relief réel : biseauter et lisser avant `subdiv`.

## 12. Dispersion d'instances
```python
def disperser(surface, collection, dist_min=.25, densite=40., graine=0, echelle=(.6, 1.2), incl=12):       # disque de Poisson ; un seul maillage en mémoire par modèle
    g = bpy.data.node_groups.new('Disperser', 'GeometryNodeTree'); I, L = g.interface, g.links.new; a = math.radians(incl)
    for sens in ('INPUT', 'OUTPUT'): I.new_socket('Geometry', in_out=sens, socket_type='NodeSocketGeometry')
    ids = [I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + ty).identifier for n, ty in (('Densite', 'Float'), ('Graine', 'Int'))]
    i, o = g.nodes.new('NodeGroupInput').outputs, g.nodes.new('NodeGroupOutput').inputs
    pts = noeud(g, 'GeometryNodeDistributePointsOnFaces', {'Mesh': i['Geometry']}, distribute_method='POISSON'); pts.inputs['Distance Min'].default_value = dist_min
    L(i['Densite'], pts.inputs['Density Max']); L(i['Graine'], pts.inputs['Seed'])
    col = noeud(g, 'GeometryNodeCollectionInfo', {'Collection': collection, 'Separate Children': True, 'Reset Children': True})
    rot = noeud(g, 'FunctionNodeRandomValue', {'Min': (-a, -a, 0), 'Max': (a, a, math.tau)}, data_type='FLOAT_VECTOR')
    ech = noeud(g, 'FunctionNodeRandomValue', {'Min': echelle[0], 'Max': echelle[1], 'Seed': 7})
    ins = noeud(g, 'GeometryNodeInstanceOnPoints', {'Points': pts.outputs['Points'], 'Instance': col.outputs['Instances'], 'Pick Instance': True,
                'Rotation': noeud(g, 'FunctionNodeEulerToRotation', {'Euler': rot.outputs['Value']}).outputs[0], 'Scale': ech.outputs['Value']})
    joi = noeud(g, 'GeometryNodeJoinGeometry'); L(ins.outputs[0], joi.inputs[0]); L(i['Geometry'], joi.inputs[0]); L(joi.outputs[0], o['Geometry'])
    m = surface.modifiers.new('Disperser', 'NODES'); m.node_group = g
    for k, v in zip(ids, (densite, graine)): getattr(m.properties.inputs, k).value = v        # m["Socket_2"] ne marche plus depuis la 5.2
    return m
def sources(s, objets, nom='Sources'):                    # collection de modèles, absente du rendu mais instanciable
    c = bpy.data.collections.new(nom); s.collection.children.link(c); s.view_layers[0].layer_collection.children[nom].exclude = True
    for o in objets: c.objects.link(o)
    return c
def instance(col, pos=(0, 0, 0), rz=0., ech=1.):          # une collection entière posée comme un seul objet ; elle n'a pas besoin d'être dans la scène
    e = lier(bpy.data.objects.new(col.name, None)); e.instance_type, e.instance_collection = 'COLLECTION', col
    e.location, e.rotation_euler[2], e.scale = pos, rz, (ech,)*3; return e
```
Pour quelques dizaines d'exemplaires d'un seul maillage, le plus simple reste `lier(bpy.data.objects.new(nom, modele.data))` : maillage partagé, matrice propre.

## 13. Modèles Poly Haven : .blend et .gltf
```python
def importer_blend(chemin, lie=False, noms=None):         # lie=True : lecture seule, à poser avec instance() ; garder textures/ à côté du .blend
    with bpy.data.libraries.load(chemin, link=lie, relative=False) as (src, dst): dst.objects = [n for n in src.objects if noms is None or n in noms]
    c = bpy.data.collections.new(os.path.basename(chemin)[:-6])
    for o in dst.objects:
        if o and o.type in {'MESH', 'EMPTY', 'CURVE'}: c.objects.link(o)
    return c
instance(importer_blend(ECH + 'vase_blend/brass_vase_01_1k.blend'), (1, 1, 0))
def importer_gltf(chemin): avant = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=chemin); return [o for o in bpy.data.objects if o not in avant]
for o in importer_gltf(ECH + 'vase_gltf/brass_vase_01_1k.gltf'): o.rotation_mode, o.location = 'XYZ', (-1, 1, 0)    # importé en QUATERNION : rotation_euler y serait ignoré
```

## 14. SVG extrudé et texte 3D
```python
def svg_3d(chemin, largeur=1., epaisseur=.03, biseau=.003, materiau=None):       # le SVG arrive minuscule (90 px = 2,54 cm), à plat dans XY, trous conservés
    avant = set(bpy.data.objects); bpy.ops.import_curve.svg(filepath=chemin); objs = [o for o in bpy.data.objects if o not in avant]
    bpy.context.view_layer.update(); P = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo, hi = ([f(p[i] for p in P) for i in range(3)] for f in (min, max)); k = largeur/(hi[0] - lo[0]); racine = lier(bpy.data.objects.new('SVG', None))
    for o in objs:
        c = o.data; c.fill_mode, c.resolution_u, c.bevel_resolution = 'BOTH', 24, 3; c.extrude, c.bevel_depth = epaisseur/2/k, biseau/k      # avant mise à l'échelle
        o.parent = racine; o.location -= Vector(((lo[0] + hi[0])/2, (lo[1] + hi[1])/2, 0))
        if materiau: c.materials.clear(); c.materials.append(materiau)
    racine.scale = (k,)*3; return racine
def texte_3d(txt, police, taille=.2, epaisseur=.03, biseau=.002, materiau=None): # police .ttf ou .woff2 ; accents et œ vérifiés
    c = bpy.data.curves.new('Texte', 'FONT'); c.body, c.size, c.font = txt, taille, bpy.data.fonts.load(police, check_existing=True)
    c.extrude, c.bevel_depth, c.bevel_resolution, c.resolution_u, c.offset = epaisseur/2, biseau, 3, 16, -biseau     # offset : le biseau n'engraisse pas la lettre
    c.align_x, c.align_y = 'CENTER', 'BOTTOM_BASELINE'; c.materials.append(materiau); return lier(bpy.data.objects.new('Texte', c))
INTER = os.path.join(bpy.utils.system_resource('DATAFILES', path='fonts'), 'Inter.woff2')      # livrée avec Blender
t3 = texte_3d('Éàç œ 1959', INTER, .5, .08, .006, mat('Or', Base_Color=(1, .77, .31), Metallic=1, Roughness=.22)[0])
t3.rotation_euler[0] = math.radians(90); t3.location = (0, 3, .1)
```

## 15. Booléens, gravure, biseaux
```python
def percer(o, outil, solveur='EXACT', operation='DIFFERENCE'):                   # MANIFOLD : 7 à 12 fois plus rapide, mais maillage VIDE si un des deux objets est ouvert
    m = o.modifiers.new('Coupe', 'BOOLEAN'); m.object, m.solver, m.operation, m.material_mode = outil, solveur, operation, 'TRANSFER'
    o.modifiers.move(len(o.modifiers) - 1, 0); outil.hide_render, outil.display_type = True, 'WIRE'; return m        # avant le biseau, sinon l'arête coupée reste vive
def en_volume(o, profondeur, saillie=.01):                # texte, ou tracé SVG (un appel par objet de racine.children), posé sur la surface à graver → outil fermé, en mètres
    o.data.extrude = o.data.bevel_depth = o.data.offset = 0; bpy.context.view_layer.update(); M = o.matrix_world.copy(); z = M.to_3x3().col[2].normalized()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(M); bm = bmesh.new(); bm.from_mesh(me)       # face plate
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5); bmesh.ops.translate(bm, verts=bm.verts, vec=z*saillie)
    fond = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))['geom']        # extruder ici, pas par la courbe : son maillage a des trous, et des lettres sortent en bosse
    bmesh.ops.translate(bm, verts=[v for v in fond if isinstance(v, bmesh.types.BMVert)], vec=-z*(profondeur + saillie))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o.hide_render = True; return lier(bpy.data.objects.new(o.name + '_outil', me))
def biseauter(o, largeur=.004, segments=3):               # une arête vive trahit la 3D : 1 à 5 mm sur un meuble, 1 à 2 cm sur du béton ; échelle appliquée avant
    m = o.modifiers.new('Biseau', 'BEVEL'); m.width, m.segments, m.limit_method, m.harden_normals = largeur, segments, 'ANGLE', True; return m
def bloc(taille, pos, materiau=None, biseau=0.):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos); o = bpy.context.object; o.scale = taille; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(materiau); biseau and biseauter(o, biseau); return o
mur = bloc((4, .3, 2), (-4, 5, 1), mat('Enduit', Base_Color=(.6, .55, .45), Roughness=.9)[0], .004); percer(mur, bloc((.8, 1, 1), (-5, 5, 1.2)))
g = texte_3d('GABON', INTER, .5); g.rotation_euler[0] = math.radians(90); g.location = (-3.4, 4.85, 1); percer(mur, en_volume(g, .02), 'MANIFOLD')
```
Un texte ou une courbe donné tel quel comme outil est refusé sans message (`m.object` reste `None`). Ton sur ton et à l'ombre, une gravure se lit mal : lumière rasante, ou matière plus sombre sur l'outil (`TRANSFER` la reporte dans le creux).

## 16. Sorties 16 bits, plage d'images, reprise, étalonnage sans recalcul
```python
def sortie(s, nature='PNG16'):                            # media_type AVANT file_format, sinon TypeError ; PNG : AgX appliqué ; EXR : linéaire, sans AgX
    i = s.render.image_settings; i.media_type = 'MULTI_LAYER_IMAGE' if nature == 'PASSES' else 'IMAGE'
    i.file_format = {'PNG16': 'PNG', 'EXR': 'OPEN_EXR', 'PASSES': 'OPEN_EXR_MULTILAYER'}[nature]
    i.color_mode, i.color_depth = 'RGBA' if nature == 'PASSES' else 'RGB', '16'  # EXR : '16' = demi-flottant, ou '32'
    if nature != 'PNG16': i.exr_codec = 'ZIP'             # sans perte : ZIP, PIZ, ZIPS ; avec perte, plus légers : DWAA, DWAB
def rendre(s, motif, f0, f1, pas=1):                      # un seul processus par plage ; reprend où il s'était arrêté, sans jamais laisser d'image tronquée
    for im in range(f0, f1 + 1, pas):
        fini = motif % im; base, ext = os.path.splitext(fini); t = time.time()
        if os.path.exists(fini): continue
        s.frame_set(im); s.render.filepath = base + '_part'                      # avec write_still, les #### ne sont PAS remplacés
        bpy.ops.render.render(write_still=True); os.replace(base + '_part' + ext, fini); print(f'image {im} : {time.time() - t:.1f} s', flush=True)
sortie(s); rendre(s, SORTIE + '/im_%04d.png', 24, 25)
def reetalonner(motif_exr, f0, f1, l, h):                 # rejoue compositing et AgX sur des EXR déjà calculés, sans Cycles ; ajouter ensuite livre(), look, exposure, rendre()
    s = scene_vide(l, h); camera(s, (0, 0, 0), (0, 1, 0)); s.cycles.samples, s.cycles.use_denoising = 1, False       # caméra exigée, même inutile
    t, _, fin = effet(s, 'Source')
    n = noeud(t, 'CompositorNodeImage'); n.image = bpy.data.images.load(motif_exr % f0); n.image.source = 'SEQUENCE'
    n.frame_start, n.frame_duration, n.frame_offset = f0, f1 - f0 + 1, f0 - 1; t.links.new(n.outputs[0], fin); return s      # autres sorties : n.outputs['Mist']…
```
Avec `-a` ou `render(animation=True)`, la reprise passe par `render.use_overwrite = False` et `use_placeholder = True`, mais un arrêt brutal laisse un fichier vide qui ne sera jamais recalculé : `find epreuves -size 0 -delete` avant de relancer.

## 17. Ce qui fait gagner du temps : mesures
480 x 270, 2 fils. Intérieur : pièce fermée, soleil et ciel par une fenêtre vitrée, lampe, verre, laiton, bois verni. Extérieur : rue, pavés en relief réel, façades vitrées, 26 arbres. Premier chiffre : temps relatif à la base, à ± 5 % près (± 10 % en extérieur, machine partagée).
Deuxième : PSNR, après courbe d'affichage, contre une référence de 512 échantillons (16 rendus de 32, moyennés puis débruités) ; 1 dB se devine, 5 dB se voient nettement. Troisième, s'il existe : écart de luminosité moyenne.

| Réglage changé (base : 32 éch., OIDN HIGH et ACCURATE, 12 rebonds) | Intérieur | Extérieur | Verdict |
|---|---|---|---|
| base | 9,5 s ; 40,8 dB | 11,8 s ; 37,1 dB | image fixe soignée |
| 16 échantillons | 54 % ; 38,6 dB | 48 % ; 35,1 dB | **conseillé en animation** |
| 8 échantillons (4 en intérieur : 16 % ; 35,4 dB) | 29 % ; 37,2 dB | 26 % ; 33,0 dB | épreuves |
| sans débruiteur | 96 % ; **17,8 dB** | 89 % ; 31,7 dB | OIDN coûte 0,13 s |
| OIDN `BALANCED` / `FAST` | 39,6 / 39,1 dB | 36,7 / 36,3 dB | 0,07 s gagnée : inutile |
| définition à 75 % / 50 %, puis agrandie | 58 % ; 36,2 dB / 27 % ; 32,4 dB | 54 % ; 31,1 dB / 25 % ; 27,6 dB | non |
| caustiques coupées | 91 % ; **20,5 dB ; −27 %** | ≈ 100 % ; 36,9 dB | non derrière une vitre |
| 4 rebonds dont 2 diffus / 3 dont 1 | 90 % ; 32,4 dB ; −6 % / 81 % ; 24,6 dB ; −16 % | ≈ 100 % ; 37,1 / 37,0 dB | non |
| `sample_clamp_indirect` 3 / 1 | 39,5 dB ; −1 % / 29,4 dB ; −9 % | 37,1 / 37,1 dB | garder 10 |
| guidage de chemins | 148 % ; 40,9 dB | 124 % ; 36,9 dB | non à 16-32 éch. |
| portail sur la fenêtre (lampe AREA, `light.cycles.is_portal = True`) | 107 % ; 41,5 dB | sans objet | utile |
| adaptatif (seuil .2, min 4 en intérieur ; .1, min 8 en extérieur) | 52 % ; 38,9 dB | 51 % ; 35,3 dB | autant que 16 éch. |
| Fast GI, 1 rebond | 46 % ; 15,9 dB ; −44 % | 69 % ; 33,1 dB | non |
| arbre de lumières coupé | 2 lampes : 91 % ; 40,5 dB | 90 lampes, nuit : 85 % ; 31,6 dB au lieu de 33,6 | garder |

- Vitre et caustiques coupées : `vitre.visible_diffuse = False` rend presque toute la lumière (35,5 dB, −3,5 %).
- Rue à 16 éch., secondes de processeur par image (à 2 fils, durée = la moitié) : relief réel à 8 / 2 / 1 pixels 11,0 / 12,0 / 12,6, relief simulé 11,9 ; flou de mouvement gratuit ; vraie brume volumique (`ShaderNodeVolumePrincipled` dans le monde) : + 30 %, la passe Mist : rien.
- Données persistantes : 0,2 à 0,8 s de processeur en moins par image sur ces scènes légères ; le gain vient du chargement évité (textures, géométrie), donc croît avec le décor.
- Fourmillement entre deux images de graines différentes (écart moyen sur 255, intérieur / extérieur) : 8 éch. 2,2 / 3,5 ; 16 éch. 1,9 / 2,9 ; 32 éch. 1,5 / 2,4. Un grain animé léger le masque.
- Budget : 0,4 million d'échantillons par seconde à 2 fils (occupés à 99 %), soit ≈ 37 s pour 1280 x 720 à 16 éch. (calculé, non rendu à cette taille).

## 18. Autres pièges rencontrés
- `write_still=True` n'interprète pas `####` : le fichier s'appelle `im_####.png`. `bpy.data.images['Render Result']` est vide sans écran : enregistrer, puis relire.
- `ShaderNodeMix` : `data_type` d'abord, puis `inputs['Factor' | 'A' | 'B']`, `outputs['Result']` ; `Factor` vaut 1 par défaut, donc B seul.
- `matrix_world`, `dimensions`, `bound_box` ne sont à jour qu'après `bpy.context.view_layer.update()`.
- Feuilles à découpe alpha : 8 rebonds de transparence au moins ; avec 3, le feuillage se bouche (30,5 dB contre 38,4), sans gain de temps.
- Un métal poli dans un décor uni se confond avec lui : lui donner quelque chose à refléter (HDRI contrasté, panneau AREA).
- Sol fini sous un ciel physique : bande sombre sous l'horizon. Agrandir le sol, fermer le décor ou poser une brume.
- Grain de papier ou de tissu très fin : OIDN l'efface en partie à 16-32 éch. ; le forcer un peu ou cadrer plus serré.
- Mémoire : 14,3 Go en tout pour les commandes de la session, sans swap. Un plan en 1600 x 670 en occupait 2,5 ; un Blender de 2,7 Go a été tué par le noyau pendant ces essais. Textures 2k, instances, `check_existing=True`.
- Nœuds disparus : `ShaderNodeTexMusgrave`, `ShaderNodeBsdfVelvet`, `ShaderNodeSeparateRGB`, `ShaderNodeCombineRGB`. Avertissement `use_nodes` (supprimé en 6.0) et message « CUEW initialization failed » : sans conséquence.
- Rester en 5.3.1 : la section 5 échoue en 5.2.6 (pas de `compositor_effects`), et les notes de la 5.3.1 corrigent des matériaux noirs avec les données persistantes (166795).

## 19. Vérifié, non vérifié
Vérifié ici, en 5.3.1 : exécution de tous les blocs `python` et des commandes du § 1, aspect des fonctions sur des rendus de 480 x 270 au plus, tous les chiffres ci-dessus sauf celui marqué « calculé ».
Non vérifié : temps à 4 fils, rendus plus grands, textures 4k, GPU, cache de textures (`use_texture_cache`), codecs EXR autres que ZIP et DWAA.
