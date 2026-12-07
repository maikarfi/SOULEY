"""Minuteur de cuisson des oeufs.

Le programme propose 3 cuissons, puis attend la durée choisie :
  - un "." s'affiche chaque seconde, sur la même ligne ;
  - toutes les 10 secondes, on passe à la ligne et on affiche le temps restant ;
  - à la fin, "Cuisson terminée" s'affiche et un son est joué (bonus).
"""

# =============================================================================
# 1. IMPORTS
# =============================================================================
import sys   # sys.exit() pour le code de retour, sys.platform pour détecter Windows
import time  # time.sleep() pour attendre, time.monotonic() pour mesurer le temps
from dataclasses import dataclass  # pour décrire une cuisson de façon claire


# =============================================================================
# 2. CONSTANTES ET DONNÉES
# =============================================================================
# On regroupe ici tous les réglages : pour modifier une durée ou l'intervalle,
# il suffit de changer cette section, sans toucher à la logique du programme.

INTERVALLE_AFFICHAGE_S = 10  # toutes les 10 secondes : retour à la ligne


@dataclass(frozen=True)  # frozen=True : l'objet ne peut plus être modifié
class Cuisson:
    """Un type de cuisson : son nom et sa durée en secondes."""

    nom: str
    duree_s: int


# Dictionnaire "touche à taper" -> cuisson correspondante.
# Ajouter une cuisson = ajouter une ligne ici, le menu s'adapte tout seul.
OPTIONS: dict[str, Cuisson] = {
    "1": Cuisson("Oeufs à la coque", 3 * 60),  # 3 minutes
    "2": Cuisson("Oeufs mollets", 6 * 60),     # 6 minutes
    "3": Cuisson("Oeufs durs", 9 * 60),        # 9 minutes
}


# =============================================================================
# 3. FONCTIONS UTILITAIRES
# =============================================================================
def formater_duree(secondes: int) -> str:
    """Convertit une durée en secondes au format m:ss.

    Exemples : 170 -> '2:50' ; 540 -> '9:00' ; 5 -> '0:05'
    """
    # divmod renvoie à la fois la division entière et le reste :
    # équivalent de  minutes = secondes // 60  et  sec = secondes - minutes * 60
    minutes, sec = divmod(secondes, 60)
    # {sec:02d} : nombre entier sur 2 chiffres, complété par un 0 si besoin
    return f"{minutes}:{sec:02d}"


# =============================================================================
# 4. INTERFACE UTILISATEUR (menu et saisie)
# =============================================================================
def afficher_menu() -> None:
    """Affiche la liste des cuissons disponibles."""
    print("=== Minuteur de cuisson des oeufs ===")
    # Boucle for : on parcourt le dictionnaire pour construire le menu
    for cle, cuisson in OPTIONS.items():
        print(f"  {cle}. {cuisson.nom} ({formater_duree(cuisson.duree_s)})")
    print("  q. Quitter")


def demander_choix() -> Cuisson | None:
    """Demande un choix à l'utilisateur jusqu'à obtenir une réponse valide.

    Renvoie la cuisson choisie, ou None si l'utilisateur veut quitter.
    """
    # Boucle while : on redemande tant que la saisie n'est pas correcte
    while True:
        # strip() enlève les espaces, lower() accepte "Q" comme "q"
        saisie = input("Votre choix : ").strip().lower()

        if saisie == "q":
            return None              # l'utilisateur quitte
        if saisie in OPTIONS:
            return OPTIONS[saisie]   # choix valide : on sort de la boucle

        # Ni "q" ni une option connue : message d'erreur, puis on recommence
        print(f"Choix invalide. Tapez {', '.join(OPTIONS)} ou q.")


# =============================================================================
# 5. MINUTEUR
# =============================================================================
def lancer_minuteur(duree_s: int, intervalle_s: int = INTERVALLE_AFFICHAGE_S) -> None:
    """Attend duree_s secondes en affichant la progression à l'écran."""
    # Instant de départ. monotonic() n'est pas affecté par un changement
    # de l'heure système : c'est l'horloge adaptée pour mesurer une durée.
    debut = time.monotonic()

    # Boucle for : un tour par seconde écoulée (de 1 à duree_s inclus)
    for ecoule in range(1, duree_s + 1):
        # --- Attente précise d'une seconde ---
        # Au lieu de time.sleep(1), on calcule l'instant exact où doit tomber
        # cette seconde (debut + ecoule) et on attend seulement le temps qui
        # manque. Ainsi les petits retards ne s'additionnent pas.
        attente = debut + ecoule - time.monotonic()
        if attente > 0:
            time.sleep(attente)

        # --- Affichage du point ---
        # end="" : pas de retour à la ligne ; flush=True : affichage immédiat
        print(".", end="", flush=True)

        # --- Toutes les 10 secondes : temps restant sur une nouvelle ligne ---
        restant = duree_s - ecoule
        # % est le modulo : ecoule % 10 == 0 pour 10, 20, 30...
        # On n'affiche rien quand restant vaut 0 (la cuisson est finie).
        if ecoule % intervalle_s == 0 and restant > 0:
            print(f"\nTemps restant : {formater_duree(restant)}", end="", flush=True)

    print()  # termine la dernière ligne de points


# =============================================================================
# 6. SON DE FIN (BONUS)
# =============================================================================
def jouer_son() -> None:
    """Joue un son de fin, avec une solution de repli si beepy est absent."""
    # 1er essai : la bibliothèque beepy (pip install beepy)
    try:
        import beepy  # import ici : le programme marche même sans beepy

        beepy.beep(sound="ping")
        return  # son joué : on s'arrête là
    except Exception:
        # beepy n'est pas installé ou ne peut pas jouer de son :
        # on passe à la solution suivante sans faire planter le programme
        pass

    # 2e essai : winsound, inclus dans Python mais uniquement sous Windows
    if sys.platform == "win32":
        import winsound

        winsound.Beep(1000, 700)  # fréquence 1000 Hz pendant 700 ms
    else:
        # 3e solution : "\a" fait biper le terminal (s'il le permet)
        print("\aDriiiiiiing !!!", flush=True)


# =============================================================================
# 7. ENCHAÎNEMENT D'UNE CUISSON
# =============================================================================
def executer_cuisson(cuisson: Cuisson) -> bool:
    """Lance une cuisson complète. Renvoie True si elle est allée à son terme."""
    print(f"\n{cuisson.nom} : cuisson de {formater_duree(cuisson.duree_s)} lancée.")
    print("(Ctrl+C pour interrompre)")

    try:
        lancer_minuteur(cuisson.duree_s)
    except KeyboardInterrupt:
        # L'utilisateur a appuyé sur Ctrl+C : on arrête proprement
        print("\nCuisson interrompue.")
        return False

    print("Cuisson terminée")
    jouer_son()
    return True


# =============================================================================
# 8. PROGRAMME PRINCIPAL
# =============================================================================
def main() -> int:
    """Point d'entrée : menu -> choix -> cuisson.

    Renvoie un code de sortie : 0 = tout s'est bien passé, 1 = interruption.
    """
    afficher_menu()                 # étape 1 : afficher les options
    cuisson = demander_choix()      # étape 2 : récupérer un choix valide

    if cuisson is None:             # l'utilisateur a tapé "q"
        print("Au revoir !")
        return 0

    termine = executer_cuisson(cuisson)  # étape 3 : lancer le minuteur
    return 0 if termine else 1


# Ce bloc ne s'exécute que si on lance ce fichier directement
# (python cuisson_oeufs.py), et pas si on l'importe depuis un autre fichier.
# Cela permet de réutiliser ou tester les fonctions sans lancer le menu.
if __name__ == "__main__":
    sys.exit(main())
