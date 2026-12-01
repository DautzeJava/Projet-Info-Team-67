import donnees

def spawn_monster(state, config, data, row, hp_multiplier=1):
    """Create a monster at the right edge of the map and add it to the game"""
    monster = {
        "id": data["id"],  # id from monsters.json
        "name": data["name"],  # display name
        "symbol": data["symbol"],  # symbol shown on the map
        "is_boss": data["is_boss"],  # True for bosses
        "special": data["special"],  # special ability (for example "ignores_traps")
        "hp": int(data["hp"] * hp_multiplier),  # health (stronger in endless waves)
        "max_hp": int(data["hp"] * hp_multiplier),  # max health (for color display)
        "displacement": data["displacement"],  # cells moved per turn
        "damage": data["damage"],  # damage dealt to the wall each turn
        "reward": data["reward"],  # resources given when it dies
        "row": row,  # row on the map
        "col": config["map"]["monster_start_column"],  # starts on the right
    }
    state["monsters"].append(monster)  # remember it in the game state
    return monster

def take_damage(monster, damage):  # a monster loses health
    """Remove health points from a monster. If it dies, its hp becomes 0."""
    monster["hp"] -= damage

def redraw(state, grid, buildings_by_id):
    """Rebuild the whole map from the state: empty cells, then buildings, then monsters"""
    for r in range(len(grid)):
        for c in range(len(grid[r])):
            if grid[r][c] != "|": 
                grid[r][c] = "."  

    for placed in state["buildings"]:
        data = buildings_by_id[placed["id"]]
        if data["type"] == "defense":
            max_hp = data.get("hp", placed["hp"])
            couleur = get_hp_color(placed["hp"], max_hp)
            grid[placed["row"]][placed["col"]] = f"{couleur}{data['symbol']}{donnees.COULEURS['reset']}"
        else:
            grid[placed["row"]][placed["col"]] = data["symbol"]

    for monster in state["monsters"]:
        max_hp = monster.get("max_hp", monster["hp"])
        couleur = get_hp_color(monster["hp"], max_hp)
        grid[monster["row"]][monster["col"]] = f"{couleur}{monster['symbol']}{donnees.COULEURS['reset']}"

def move_monsters(state, config, buildings_by_id):
    """Every monster advances toward the wall, stopping just before the wall or a blocking building"""
    stop_col = config["map"]["wall_column"] + 1
    for monster in state["monsters"]:
        target_col = max(stop_col, monster["col"] - monster["displacement"])
        for placed in state["buildings"]:
            data = buildings_by_id[placed["id"]]
            if data["type"] != "trap" and placed["row"] == monster["row"]:
                # Si le bâtiment est sur le trajet (à gauche du monstre)
                if target_col <= placed["col"] < monster["col"]:
                    # Le monstre s'arrête juste à droite du bâtiment (placed["col"] + 1)
                    target_col = max(target_col, placed["col"] + 1)
        monster["col"] = target_col

def trigger_traps(state, monster, old_col, buildings_by_id):
    """Traps on the cells the monster just walked over, hit it, then disappear"""
    if monster["special"] == "ignores_traps":  # elves ignore traps
        return
    used = []  # traps that were triggered
    for col in range(old_col - 1, monster["col"] - 1, -1):  # cells passed, right to left
        for placed in state["buildings"]:
            data = buildings_by_id[placed["id"]]
            if data["type"] == "trap" and placed["row"] == monster["row"] and placed["col"] == col:
                take_damage(monster, int(data["damage"]* placed["bonus"]))  # the trap hits
                used.append(placed)
    for placed in used:  # a trap works only once
        state["buildings"].remove(placed)

def towers_shoot(state, buildings_by_id):
    """Every defense building shoots the closest monster inside its range"""
    for placed in state["buildings"]:
        data = buildings_by_id[placed["id"]]
        if data["type"] != "defense":  # only towers shoot
            continue
        target = None  # the monster we will shoot
        best = None  # its distance
        for monster in state["monsters"]:
            if monster["hp"] <= 0:  # already dead
                continue
            distance = abs(monster["row"] - placed["row"]) + abs(monster["col"] - placed["col"])
            if distance <= data["range"] and (best is None or distance < best):
                target = monster
                best = distance
        if target is not None:
            take_damage(target, int(data["damage"]* placed["bonus"]))

def monsters_attack_buildings(state, buildings_by_id):
    """Monsters standing just in front (to the right) of a non-trap building attack it"""
    for monster in state["monsters"]:
        for placed in state["buildings"]:
            data = buildings_by_id[placed["id"]]
            if data["type"] != "trap" and placed["row"] == monster["row"] and placed["col"] + 1 == monster["col"]:
                placed["hp"] -= monster["damage"]
    state["buildings"] = [b for b in state["buildings"] if b["hp"] > 0]

def monsters_attack_wall(state, config):
    """Monsters standing next to the wall hit it; returns the total damage dealt"""
    stop_col = config["map"]["wall_column"] + 1
    total = 0
    for monster in state["monsters"]:
        if monster["col"] == stop_col:  # it reached the wall
            total += monster["damage"]
    state["wall_hp"] -= total  # the wall loses health
    return total

def collect_dead(state):
    """Remove dead monsters, give their rewards and count the kills"""
    alive = []  # monsters that survive
    for monster in state["monsters"]:
        if monster["hp"] <= 0:  # dead
            for r, amount in monster["reward"].items():
                state["resources"][r] += amount  # reward
            if monster["is_boss"]:
                state["boss_kills"] += 1  # a boss was killed
            else:
                state["kills"] += 1  # a normal monster was killed
        else:
            alive.append(monster)
    state["monsters"] = alive  # keep only the living ones

def monsters_turn(state, grid, config, buildings_by_id):
    """Execute one full turn: move, traps, towers shoot, remove the dead, wall & buildings attack, redraw"""
    move_monsters(state, config, buildings_by_id)
    old_cols = [m["col"] for m in state["monsters"]]
    for monster, old_col in zip(state["monsters"], old_cols):
        trigger_traps(state, monster, old_col, buildings_by_id)
    towers_shoot(state, buildings_by_id)
    collect_dead(state)
    damage = monsters_attack_wall(state, config)
    monsters_attack_buildings(state, buildings_by_id)  # <-- L'appel qui manquait
    redraw(state, grid, buildings_by_id)
    return damage

def get_hp_color(hp, max_hp):
    """Retourne un code couleur ANSI dégradé du vert (100% PV) au rouge (0% PV)."""
    if max_hp <= 0:
        return donnees.COULEURS["rouge"]
    ratio = max(0.0, min(1.0, hp / max_hp))
    # Dégradé fluide RGB : à 100% -> (0, 255, 0) vert | à 50% -> (255, 255, 0) jaune | à 0% -> (255, 0, 0) rouge
    if ratio > 0.5:
        r = int(255 * (1 - ratio) * 2)
        g = 255
    else:
        r = 255
        g = int(255 * ratio * 2)
    return f"\033[38;2;{r};{g};0m"