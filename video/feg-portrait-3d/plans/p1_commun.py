"""Réglages communs au plan 1 (Blender) et à sa finition : direction du soleil, descente du premier rayon."""
import math
EL, AZ = math.radians(12.5), math.radians(163)            # hauteur du soleil ; azimut dans le repère du décor
A = (math.cos(AZ), math.sin(AZ))
SUN = (math.cos(EL)*A[0], math.cos(EL)*A[1], math.sin(EL))
N = (-math.sin(EL)*A[0], -math.sin(EL)*A[1], math.cos(EL))  # normale du plan qui sépare l'ombre (dessous) du jour (dessus)
KEYS = [(1, 128), (24, 119), (44, 103), (60, 93), (88, 54), (120, -60)]   # image, hauteur de la limite (m)
def level(f):
    if f <= KEYS[0][0]: return KEYS[0][1]
    if f >= KEYS[-1][0]: return KEYS[-1][1]
    i = next(k for k in range(len(KEYS)-1) if KEYS[k][0] <= f <= KEYS[k+1][0]); T = [k[0] for k in KEYS]; P = [k[1] for k in KEYS]
    h = T[i+1]-T[i]; t = (f-T[i])/h; tan = lambda j: 0 if j == 0 else ((P[j]-P[j-1])/(T[j]-T[j-1]) if j == len(P)-1 else (P[j+1]-P[j-1])/(T[j+1]-T[j-1]))
    return P[i]*(2*t**3-3*t**2+1)+tan(i)*h*(t**3-2*t**2+t)+P[i+1]*(-2*t**3+3*t**2)+tan(i+1)*h*(t**3-t**2)
