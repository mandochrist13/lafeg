"""f12b4_glisse : la même scène, seulement la zone du rapport, de son ombre et de son reflet, avec le flou de bougé (images 4 à 25)"""
import os; os.environ.update(FLOU="0.5", MOBILES="rapport", MARGES=".11,.07,.17,.07", PAS_ENTIER="1"); _p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "f12b4.py"); exec(compile(open(_p).read(), _p, "exec"))
