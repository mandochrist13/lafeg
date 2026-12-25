"""n9c_b.py : le plan n9c, sous un autre nom, pour lancer deux épreuves à la fois (rien de plus)."""
import os; _p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "n9c.py"); exec(compile(open(_p).read().replace('run("n9c"', 'run("n9c_b"'), _p, "exec"))
