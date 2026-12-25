"""même plan que n3.py, écrit dans un autre dossier (epreuves/n3_b) : pour lancer deux épreuves sans qu'elles se gênent."""
import os; os.environ["N3_NOM"] = "n3_b"; _p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "n3.py"); __file__ = _p; exec(compile(open(_p).read(), _p, "exec"))
