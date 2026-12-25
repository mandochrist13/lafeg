"""n9c_h.py : loupe sur l'homme de n9c (même scène, longue focale), pour les épreuves seulement : ./ep.sh n9c_h 70 480x402 8"""
import os; os.environ.update(FOCALE="150", PF="-5.05", CF="0.32", OUV="11"); _p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "n9c.py"); exec(compile(open(_p).read().replace('run("n9c"', 'run("n9c_h"'), _p, "exec"))
