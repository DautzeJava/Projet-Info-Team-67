import donnees
import map_game
import os
import menu
import game_state
import turns
import build
import random

def clear():
    """Clear the terminal screen"""
    os.system("cls" if os.name == "nt" else "clear")


def initialize_game():
    """Load the data and create the map and state of a new game"""
    config, buildings, monsters, events, highscore = donnees.load_all()
    state = game_state.create_state(config)
    game = {"config": config, "buildings": buildings, "monsters": monsters, "events": events, "highscore": highscore}
    grid = map_game.create_map()
    map_game.display_map(grid)
    game_running = True
    return game_running, grid,game,state

def ask_seed():
    """Ask for a seed; an empty answer means a random game."""
    seed = input("Enter a seed (leave empty for random) : ")
    if seed == "":
        random.seed()
    else:
        random.seed(seed)
    return seed


def main():
    """Run the main menu and the game loop"""
    print("Il était une fois dans une contrée lointaine")
    input("Entrez quelque chose pour continuer :")
    game_running = False
    while True:
        clear()
        game_running, grid,game,state = menu.menu_init(initialize_game, clear, game_running)
        b_by_id = {}
        for building in game["buildings"]:
            b_by_id[building["id"]] = building
        m_by_id = {}
        for monster in game["monsters"]:
            m_by_id[monster["id"]] = monster
        seed = ask_seed()
        while not game_state.is_game_over(state):
            clear()
            map_game.display_map(grid)
            print("Tour :", state["turn"], "| Mur :", state["wall_hp"],"| Seed :", seed)
            resources = state["resources"]
            print("Gold:",resources["gold"],"| Mana:",resources["mana"],"| Diamonds:",resources["diamonds"])
            print("Village:$ Gold Mine|* Diamond Mine | & Mana Pump")
            print("Defense:A Archer Tower | T Mage Tower | ^ Trap")
            print("Monsters:g Goblin | o Orc | m Dark Mage | e Elf (capital letter= boss)")
            choix = menu.menu_in_game(game_running,clear)
            if choix == 1:
                build.build_menu(state,grid,game["config"],b_by_id,map_game.COLS)
            elif choix == 2 or  choix ==3:
                build.manage_menu(state,grid,game["config"],b_by_id,map_game.COLS,choix)
            elif choix == 4:
                for message in turns.play_turn(state, grid, game["config"], game["events"], b_by_id, m_by_id):
                    print(message)
                input("Press Enter...")
            elif choix == 5:
                break
        print("Game over ! Score :", turns.compute_score(state, game["config"]),"| Seed :", seed)
        input("Press Enter...")

main()