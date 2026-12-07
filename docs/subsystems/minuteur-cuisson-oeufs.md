---
title: Minuteur de cuisson des oeufs
type: subsystem
created: 2026-12-07
updated: 2026-12-07
sources:
  - code: cuisson-oeufs/cuisson_oeufs.py
verified_at: 3de7163
---

# Minuteur de cuisson des oeufs

Exercice Python autonome, en un seul fichier, sans dépendance obligatoire.
Il se lance avec `python3 cuisson-oeufs/cuisson_oeufs.py` (Python 3.10 ou plus).

## Ce qu'il fait

1. Affiche un menu de trois cuissons : à la coque (3 min), mollets (6 min), durs (9 min).
   Les cuissons sont définies dans le dictionnaire `OPTIONS`
   (`cuisson-oeufs/cuisson_oeufs.py:36`) et le menu est construit à partir de lui
   (`cuisson-oeufs/cuisson_oeufs.py:61`).
2. Redemande une saisie tant qu'elle est invalide, avec une boucle `while`.
   La touche `q` permet de quitter (`cuisson-oeufs/cuisson_oeufs.py:70`).
3. Affiche un point par seconde sur la même ligne. Toutes les 10 secondes, il passe
   à la ligne et affiche le temps restant au format `m:ss`
   (`cuisson-oeufs/cuisson_oeufs.py:92`, formatage en `cuisson-oeufs/cuisson_oeufs.py:46`).
4. À la fin, affiche « Cuisson terminée » et joue un son
   (`cuisson-oeufs/cuisson_oeufs.py:125`).

`main()` (`cuisson-oeufs/cuisson_oeufs.py:171`) ne fait qu'enchaîner menu, choix et
cuisson. Le déroulement d'une cuisson est dans `executer_cuisson()`
(`cuisson-oeufs/cuisson_oeufs.py:151`), qui gère aussi Ctrl+C. Code de sortie :
0 si la cuisson va à son terme ou si l'utilisateur quitte, 1 en cas d'interruption.

## Choix de conception

- **Attente basée sur l'heure de départ.** Chaque seconde est calée sur
  `debut + ecoule`, mesuré avec `time.monotonic()` (`cuisson-oeufs/cuisson_oeufs.py:104`).
  Un `time.sleep(1)` répété accumulerait les retards d'affichage.
- **Son avec trois niveaux de repli** : beepy, puis `winsound` sous Windows, puis le
  caractère `\a` du terminal. Le programme se termine donc même sans beepy.
- **Les fonctions sont importables** : grâce au garde `if __name__ == "__main__"`
  (`cuisson-oeufs/cuisson_oeufs.py:190`), on peut tester `lancer_minuteur(25)` sans
  passer par le menu.

> ⚠️ Ne remplacez pas le calcul d'attente par un simple `time.sleep(1)` dans la boucle.
> Le minuteur se mettrait à dériver : les retards d'affichage s'additionneraient et la
> cuisson durerait plus longtemps que prévu.

> ⚠️ La condition `restant > 0` (`cuisson-oeufs/cuisson_oeufs.py:116`) évite d'afficher
> « Temps restant : 0:00 » juste avant « Cuisson terminée ». Si vous changez la durée ou
> l'intervalle, gardez-la.

> ⚠️ Le `except Exception` autour de beepy (`cuisson-oeufs/cuisson_oeufs.py:133`) est
> volontairement large : beepy peut échouer à l'import, mais aussi pendant la lecture
> audio si aucune sortie son n'est disponible. Le restreindre à `ImportError` ferait
> planter le programme à la toute fin, sur une machine sans son.

> ⚠️ L'annotation `Cuisson | None` demande Python 3.10 ou plus. Pour une version plus
> ancienne, utilisez `Optional[Cuisson]` (avec `from typing import Optional`).
