"""n9c_v.py : la même scène que n9c.py, sous un autre nom de dossier (epreuves/n9c_v) : images de preuve au réglage final"""
import os; _p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "n9c.py"); exec(compile(open(_p).read().replace('run("n9c"', 'run("n9c_v"'), _p, "exec"))
