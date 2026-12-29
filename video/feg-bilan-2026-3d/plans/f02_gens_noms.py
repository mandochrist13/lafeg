"""f02_gens_noms.py : à importer avant bl_gens.personne("menuisier_perce" | "menuisier_lampe", …) : même peau, mêmes cheveux que homme_chemise (poses fabriquées par f02_gens_fab.sh)"""
import bl_gens as G
for n in ("menuisier_perce", "menuisier_lampe", "menuisier_bras1", "menuisier_bras2", "menuisier_bras3", "menuisier_bras4"): G.PEAUX[n] = G.PEAUX["homme_chemise"]; G.CHEVEUX[n] = G.CHEVEUX["homme_chemise"]
