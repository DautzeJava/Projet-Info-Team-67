import donnees
import map_game
import os
import menu
import game_state
import turns
import time
import build
import random
import combat



def clear():
    """Clear the terminal screen"""
    os.system("cls" if os.name == "nt" else "clear")


def ask_seed():
    """Ask for a seed; an empty answer means a random game."""
    seed = input("Enter a seed (leave empty for random) : ")
    if seed == "":
        random.seed()
    else:
        random.seed(seed)
    return seed


def initialize_game(load_saved=False):
    """Load the data and create or restore the map and state"""
    config, buildings, monsters, events, highscore = donnees.load_all()
    game = {
        "config": config,
        "buildings": buildings,
        "monsters": monsters,
        "events": events,
        "highscore": highscore,
    }
    grid = map_game.create_map()

    b_by_id = {}
    for building in game["buildings"]:
        b_by_id[building["id"]] = building

    m_by_id = {}
    for monster in game["monsters"]:
        m_by_id[monster["id"]] = monster

    if load_saved:
        saved_data = donnees.load_save()
        if saved_data is not None:
            state = saved_data["state"]
            seed = saved_data["seed"]
            if seed == "":
                random.seed()
            else:
                random.seed(seed)
            combat.redraw(state, grid, b_by_id)
            return True, grid, game, state, b_by_id, m_by_id, seed
        else:
            print("Aucune sauvegarde trouvée. Lancement d'une nouvelle partie...")
            time.sleep(1.5)

    state = game_state.create_state(config)
    seed = ask_seed()
    return True, grid, game, state, b_by_id, m_by_id, seed


def main():
    clear()
    """Run the main menu and the game loop"""
    texte = (
        f"{donnees.COULEURS['bleu']}An 967. Aux confins des terres connues, un seul village résiste encore et toujours à l'envahisseur."
        "\nAlors que le reste du royaume a succombé aux hordes de gobelins, d'orcs et de mages noirs,"
        "\nvos habitants tiennent bon derrière leur unique rempart. Ici, pas de potion magique, mais de l'huile de coude,"
        "\ndes mines d'or et de diamants, et des pompes à mana alimentant vos tours d'archers et de mages."
        f"\nTant que le Mur tiendra, le village vivra. À vous de commander la défense.\n{donnees.COULEURS['reset']}" \
    )

    for lettre in texte:
        print(lettre, end="", flush=True)
        time.sleep(0.03)  # Adjust the speed of the text display here
    time.sleep(2)

    input("Entrez quelque chose pour continuer :")
    game_running = False

    while True:
        clear()
        game_running, grid, game, state, b_by_id, m_by_id, seed = menu.menu_init(
            initialize_game, clear, game_running
        )
        
        while not game_state.is_game_over(state):

            if state["turn"]>=50:
                print("Victoire ! Vous avez survécu à 50 tours ! Score :", turns.compute_score(state, game["config"]), "| Seed :", seed)
                input("Appuyez sur Entrée pour continuer...")
                return
            clear()
            resources = state["resources"]
            info = [
                f"Tour : {state['turn']}",
                f"Mur : {state['wall_hp']}",
                f"Seed : {seed}",
                "",
                f"Gold : {resources['gold']}",
                f"Mana : {resources['mana']}",
                f"Diamonds : {resources['diamonds']}",
                "",
                "$ Gold Mine",
                "* Diamond Mine",
                "& Mana Pump",
                "A Archer Tower",
                "T Mage Tower",
                "^ Trap",
                "g Goblin  "
                "o Orc",
                "m Dark Mage  "
                "e Elf",
                "Capital = boss",
            ]
            map_game.display_map(grid, info)
            choix = menu.menu_in_game(game_running, clear, state["turn"])

            if choix == 1:
                build.build_menu(state, grid, game["config"], b_by_id, map_game.COLS)
            elif choix == 2 or choix == 3:
                build.manage_menu(state, grid, game["config"], b_by_id, map_game.COLS, choix)
            elif choix == 4:
                for message in turns.play_turn(
                    state, grid, game["config"], game["events"], b_by_id, m_by_id
                ):
                    print(message)
                input("Press Enter...")
            elif choix == 5:
                donnees.save_game(state, seed)
                print("Partie sauvegardée !")
                input("Appuyez sur Entrée pour continuer...")
            elif choix == 6:
                break

        if game_state.is_game_over(state):
            print(
                "Game over ! Score :",
                turns.compute_score(state, game["config"]),
                "| Seed :",
                seed,
            )
            donnees.delete_save()
            input("Press Enter...")


main()