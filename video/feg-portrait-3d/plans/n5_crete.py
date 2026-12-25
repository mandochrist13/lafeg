"""Plan n5, couche des cimes de la crête seules (images 1 à 64, fond transparent) : même scène que n5.py. La finition les pose devant le paysage."""
import os
os.environ["PASSE"] = "crete"; exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "n5.py")).read(), "n5.py", "exec"))
