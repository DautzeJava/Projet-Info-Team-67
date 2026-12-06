import contextlib
import io
import os
import random
import statistics
import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SRC_DIR.parent if (SRC_DIR.parent / "data").exists() else SRC_DIR
os.chdir(PROJECT_DIR)
sys.path.insert(0, str(SRC_DIR))

import build
import donnees
import game_state
import map_game
import turns

RUNS_PER_BOT = 50
MAX_TURNS = 400


def try_place(state, grid, config, data, row, col):
    ok, _ = build.place_building(state, grid, config, data, row, col)
    return ok


def try_upgrade(state, config, b_by_id, placed):
    data = b_by_id[placed["id"]]
    if placed["level"] >= data["max_level"]:
        return False
    cost = int(data["price"] * config["upgrade"]["cost_multiplier"] ** placed["level"])
    if state["resources"][data["price_resource"]] < cost:
        return False
    with contextlib.redirect_stdout(io.StringIO()):
        build.upgrade_building(state, config, data, placed)
    return True


def place_in_village(state, grid, config, data):
    for col in range(config["map"]["village_last_column"] + 1):
        for row in range(config["map"]["height"]):
            if grid[row][col] == ".":
                return try_place(state, grid, config, data, row, col)
    return False


def place_tower_smart(state, grid, config, data, preferred_cols=(10, 11, 9, 12)):
    preferred_rows = [1, 3, 5, 6, 0, 2, 4, 7]
    for col in preferred_cols:
        for row in preferred_rows:
            if grid[row][col] == ".":
                return try_place(state, grid, config, data, row, col)
    return False


def place_trap_in_front_of_monster(state, grid, config, b_by_id):
    trap_data = b_by_id["trap"]
    if state["resources"][trap_data["price_resource"]] < trap_data["price"]:
        return False
    if build.count_built(state, "trap") >= trap_data["max_count"]:
        return False
    # Cible en priorité les monstres non-elfes les plus proches du mur
    candidates = [m for m in state["monsters"] if m["special"] != "ignores_traps"]
    candidates.sort(key=lambda m: (m["col"], -m["hp"]))
    for m in candidates:
        target_col = m["col"] - 1
        if config["map"]["wall_column"] < target_col < config["map"]["width"]:
            if grid[m["row"]][target_col] == ".":
                return try_place(state, grid, config, trap_data, m["row"], target_col)
    return False


# --- 4 PROFILS DE JOUEURS ---

def bot_naif(state, grid, config, b_by_id):
    """Joueur débutant (proche de ta save.json) : peu de mines, quelques archers, upgrades lents."""
    if build.count_built(state, "gold_mine") < 2:
        place_in_village(state, grid, config, b_by_id["gold_mine"])
    if state["turn"] >= 5 and build.count_built(state, "mana_pump") < 1:
        place_in_village(state, grid, config, b_by_id["mana_pump"])

    for _ in range(2):
        if build.count_built(state, "archer_tower") < 4:
            place_tower_smart(state, grid, config, b_by_id["archer_tower"], (12, 9, 10))
        if build.count_built(state, "mage_tower") < 2:
            place_tower_smart(state, grid, config, b_by_id["mage_tower"], (10, 9))

    for b in state["buildings"]:
        if b["id"] in ("archer_tower", "mage_tower") and b["level"] < 3:
            if try_upgrade(state, config, b_by_id, b):
                break


def bot_equilibre(state, grid, config, b_by_id):
    """Joueur standard : développe une éco raisonnable, mixe tours/pièges et améliore progressivement."""
    for _ in range(5):
        acted = False
        if build.count_built(state, "gold_mine") < 4 and place_in_village(state, grid, config, b_by_id["gold_mine"]):
            acted = True
        elif build.count_built(state, "mana_pump") < 3 and place_in_village(state, grid, config, b_by_id["mana_pump"]):
            acted = True
        elif build.count_built(state, "diamond_mine") < 1 and place_in_village(state, grid, config, b_by_id["diamond_mine"]):
            acted = True
        elif build.count_built(state, "mage_tower") < 6 and place_tower_smart(state, grid, config, b_by_id["mage_tower"]):
            acted = True
        elif build.count_built(state, "archer_tower") < 6 and place_tower_smart(state, grid, config, b_by_id["archer_tower"]):
            acted = True
        else:
            # Améliore les bâtiments les plus bas niveau (cap niv. 6)
            upgradables = sorted(
                [b for b in state["buildings"] if b["level"] < 6],
                key=lambda x: (0 if x["id"] in ("mage_tower", "archer_tower") else 1, x["level"]),
            )
            for b in upgradables:
                if try_upgrade(state, config, b_by_id, b):
                    acted = True
                    break
        if not acted:
            break

    place_trap_in_front_of_monster(state, grid, config, b_by_id)


def bot_eco_rush_optimal(state, grid, config, b_by_id):
    """Joueur qui optimise à fond : max mines dès le tour 1 puis max Mage/Archer Towers niveau 10."""
    for _ in range(40):
        acted = False
        # 1. Défense minimale dès qu'il y a du mana
        if build.count_built(state, "mage_tower") < 10 and state["resources"]["mana"] >= 30:
            if place_tower_smart(state, grid, config, b_by_id["mage_tower"], (11, 10, 9)):
                acted = True
        # 2. Saturer les mines d'or et pompes à mana
        if not acted and build.count_built(state, "gold_mine") < 10:
            if place_in_village(state, grid, config, b_by_id["gold_mine"]):
                acted = True
        if not acted and build.count_built(state, "mana_pump") < 10:
            if place_in_village(state, grid, config, b_by_id["mana_pump"]):
                acted = True
        # 3. Construire les tours d'archers
        if not acted and state["turn"] >= 3 and build.count_built(state, "archer_tower") < 10:
            if place_tower_smart(state, grid, config, b_by_id["archer_tower"], (10, 11, 9)):
                acted = True
        # 4. Améliorer en priorité les Mage Towers, puis mines/pompes, puis archers
        if not acted:
            priority = {"mage_tower": 0, "gold_mine": 1, "mana_pump": 1, "archer_tower": 2}
            upgradables = sorted(
                [b for b in state["buildings"] if b["id"] in priority and b["level"] < 10],
                key=lambda b: (priority[b["id"]], b["level"]),
            )
            for b in upgradables:
                if try_upgrade(state, config, b_by_id, b):
                    acted = True
                    break
        if not acted:
            break


def bot_traps_archers(state, grid, config, b_by_id):
    """Stratégie mines d'or/diamants + pièges + archers (sans Mage Tower)."""
    for _ in range(15):
        acted = False
        if build.count_built(state, "gold_mine") < 5 and place_in_village(state, grid, config, b_by_id["gold_mine"]):
            acted = True
        elif build.count_built(state, "diamond_mine") < 3 and place_in_village(state, grid, config, b_by_id["diamond_mine"]):
            acted = True
        elif build.count_built(state, "archer_tower") < 10 and place_tower_smart(state, grid, config, b_by_id["archer_tower"], (10, 11, 9)):
            acted = True
        else:
            upgradables = sorted(
                [b for b in state["buildings"] if b["id"] in ("archer_tower", "gold_mine") and b["level"] < 10],
                key=lambda b: b["level"],
            )
            for b in upgradables:
                if try_upgrade(state, config, b_by_id, b):
                    acted = True
                    break
        if not acted:
            break
    for _ in range(3):
        if not place_trap_in_front_of_monster(state, grid, config, b_by_id):
            break


def run_game(bot_fn, seed):
    config, buildings, monsters, events, _ = donnees.load_all()
    b_by_id = {b["id"]: b for b in buildings}
    m_by_id = {m["id"]: m for m in monsters}
    grid = map_game.create_map()
    state = game_state.create_state(config)
    rng = random.Random(seed)

    eq_dmg_total = 0
    monster_dmg_total = 0
    death_cause = "survived_cap"

    while not game_state.is_game_over(state) and state["turn"] <= MAX_TURNS:
        bot_fn(state, grid, config, b_by_id)
        prev_wall = state["wall_hp"]
        messages = turns.play_turn(state, grid, config, events, b_by_id, m_by_id, rng=rng)

        eq_hit = any(m.startswith("Earthquake:") for m in messages)
        m_dmg = 0
        for msg in messages:
            if msg.startswith("The wall took "):
                m_dmg = int(msg.split()[3])
        if eq_hit:
            eq_dmg_total += 40
        monster_dmg_total += m_dmg

        if game_state.is_game_over(state):
            if eq_hit and prev_wall - 40 <= 0:
                death_cause = "earthquake"
            elif m_dmg > 0:
                death_cause = "monsters"
            else:
                death_cause = "other"
            break

    return {
        "turns": state["turn"] - 1,
        "passed_t50": (state["turn"] - 1) >= 50,
        "kills": state["kills"],
        "boss_kills": state["boss_kills"],
        "score": turns.compute_score(state, config),
        "death_cause": death_cause,
        "eq_dmg": eq_dmg_total,
        "monster_dmg": monster_dmg_total,
    }


def main():
    bots = [
        ("1. Naif_Defensif", bot_naif),
        ("2. Equilibre", bot_equilibre),
        ("3. Eco_Rush_Optimal", bot_eco_rush_optimal),
        ("4. Traps_Archers", bot_traps_archers),
    ]

    print(f"Simulation : {RUNS_PER_BOT} parties par profil (cap = {MAX_TURNS} tours)\n")
    header = (
        f"{'Profil':<20} | {'Moy':>5} | {'Med':>5} | {'Min-Max':>9} | "
        f"{'>=T50':>6} | {'Kills':>5} | {'Boss':>4} | {'Score':>6} | {'Mort: Monstres / EQ'}"
    )
    print(header)
    print("-" * len(header))

    for name, fn in bots:
        results = [run_game(fn, seed=1000 + i) for i in range(RUNS_PER_BOT)]
        t_list = [r["turns"] for r in results]
        pass_50 = sum(r["passed_t50"] for r in results) / RUNS_PER_BOT * 100
        kills = statistics.mean(r["kills"] for r in results)
        bosses = statistics.mean(r["boss_kills"] for r in results)
        score = statistics.mean(r["score"] for r in results)
        m_deaths = sum(r["death_cause"] == "monsters" for r in results)
        eq_deaths = sum(r["death_cause"] == "earthquake" for r in results)

        print(
            f"{name:<20} | {statistics.mean(t_list):>5.1f} | {statistics.median(t_list):>5.1f} | "
            f"{min(t_list):>3d}-{max(t_list):<5d} | {pass_50:>5.1f}% | {kills:>5.1f} | "
            f"{bosses:>4.1f} | {score:>6.0f} | {m_deaths:>2d} ({m_deaths*100//RUNS_PER_BOT:>3d}%) / "
            f"{eq_deaths:>2d} ({eq_deaths*100//RUNS_PER_BOT:>3d}%)"
        )


if __name__ == "__main__":
    main()