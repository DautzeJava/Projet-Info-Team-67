import json
import os


COULEURS = {
    "rouge": "\033[91m",
    "vert": "\033[92m",
    "jaune": "\033[93m",
    "bleu": "\033[94m",
    "cyan": "\033[96m",
    "reset": "\033[0m"
}

SAVE_PATH = "data/save.json"

def load_json(path, default=None):
    """Read a JSON file and return it s content, or a default value if the file is empty."""
    with open(path, "r", encoding="utf-8") as f:
        content = f.read().strip()
        if not content:
            return {} if default is None else default
        return json.loads(content)


def load_all():
    """Load all the game data from the JSON files and return them as a tuple"""
    buildings = load_json("data/buildings.json", {})["buildings"]
    config = load_json("data/config.json", {})
    events = load_json("data/events.json", []) 
    highscore = load_json("data/highscore.json", [])
    monsters = load_json("data/monsters.json", {})["monsters"]
    return config, buildings, monsters, events, highscore

# ... (garder load_json et load_all existants)

def save_game(state, seed): #Sauvegarde la seed et l'état du jeu dans un fichier JSON
    data = {
        "seed": seed,
        "state": state
    }
    with open(SAVE_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

def load_save():
    if not os.path.exists(SAVE_PATH): #Vérifie si le fichier de sauvegarde existe
        return None
    with open(SAVE_PATH, "r", encoding="utf-8") as f:
        content = f.read().strip()
        if not content: #Vérifie que la save n'est pas vide
            return None
        return json.loads(content)

def delete_save(): #supprime la save
    if os.path.exists(SAVE_PATH):
        os.remove(SAVE_PATH)