import time
import turns

def menu_init(initialize_game, clear, game_running=False):
    """Show the main menu and start or load a game"""
    while True:
        clear()
        print("\nMenu des options :")
        options = [
            "1 : Commencer une nouvelle partie",
            "2 : Charger la partie sauvegardée",
            "3 : Crédits",
            "4 : Informations sur le jeu",
            "5 : Quitter le jeu",
        ]
        for option in options:
            print(option)

        try:
            choix = int(input("Entrez l'option choisie : "))
        except ValueError:
            print("\nVeuillez entrer un chiffre valide (1 à 5).")
            time.sleep(1)
            continue

        if choix == 1:
            clear()
            return initialize_game(load_saved=False)
        elif choix == 2:
            clear()
            return initialize_game(load_saved=True)
        elif choix == 3:
            print("\nEquipe 67 : Félix Pastor et David Stefan Raducan")
            input("\nAppuyez sur Entrée pour revenir au menu...")
        elif choix == 4:
            print("\nLa documentation du jeu est disponible sur le pdf de présentation du projet.")
            input("\nAppuyez sur Entrée pour revenir au menu...")
        elif choix == 5:
            clear()
            exit()
        else:
            print("\nOption invalide : choisissez entre 1 et 4.")
            time.sleep(1)


def menu_in_game(game_running, clear, turn):
    """Show the in game menu and return the chosen option"""
    while game_running:
        print("\nMenu des options :")
        options = [
            "1 : Construire un bâtiment",
            "2 : Ameliorer un bâtiment",
            "3 : Vendre un bâtiment",
            "4 : Terminer le tour",
            "5 : Sauvegarder la partie",
            "6 : Quitter la partie sans sauvegarder",
        ]
        for option in options:
            print(option)

        try:
            choix = int(input("Entrez l'option choisie : "))
        except ValueError:
            print("\nVeuillez entrer un chiffre valide (1 à 6).")
            time.sleep(1)
            continue

        if choix == 1:
            pass
        elif choix == 2:
            pass
        elif choix == 3:
            pass
        elif choix == 4:
            print(f"\n vous passez au prochaine tour (tour {turn + 1})...")
            time.sleep(1)
        elif choix == 5:
            pass
        elif choix == 6:
            pass
        else:
            print("\nOption invalide : choisissez entre 1 et 6.")
            time.sleep(1)
            continue
        return choix