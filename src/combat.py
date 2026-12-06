import donnees

def spawn_monster(state, config, data, row, hp_multiplier=1):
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
    monster["hp"] -= damage

def redraw(state, grid, buildings_by_id):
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
    for monster in state["monsters"]:
        for placed in state["buildings"]:
            data = buildings_by_id[placed["id"]]
            if data["type"] != "trap" and placed["row"] == monster["row"] and placed["col"] + 1 == monster["col"]:
                placed["hp"] -= monster["damage"]
    state["buildings"] = [b for b in state["buildings"] if b["hp"] > 0]

def monsters_attack_wall(state, config):
    stop_col = config["map"]["wall_column"] + 1
    total = 0
    for monster in state["monsters"]:
        if monster["col"] == stop_col:  # it reached the wall
            total += monster["damage"]
    state["wall_hp"] -= total  # the wall loses health
    return total

def collect_dead(state):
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
    """Run one full monster and defense phase, then refresh the map."""
    # 1. Déplacement des monstres et déclenchement des pièges traversés
    previous_cols = [monster["col"] for monster in state["monsters"]]
    move_monsters(state, config, buildings_by_id)
    for monster, old_col in zip(state["monsters"], previous_cols):
        trigger_traps(state, monster, old_col, buildings_by_id)
    # 2. Riposte des tours puis retrait des monstres vaincus (et distribution des gains)
    towers_shoot(state, buildings_by_id)
    collect_dead(state)
    # 3. Attaques des monstres survivants sur le mur et les bâtiments
    wall_damage = monsters_attack_wall(state, config)
    monsters_attack_buildings(state, buildings_by_id)
    # 4. Mise à jour visuelle de la carte
    redraw(state, grid, buildings_by_id)
    return wall_damage

def get_hp_color(hp, max_hp):
    if max_hp <= 0 or hp <= 0.1:
        return donnees.COULEURS["rouge"]

    ratio = hp / max_hp
    if ratio > 0.6:
        return donnees.COULEURS["vert"]
    if ratio > 0.3:
        return donnees.COULEURS["jaune"]
    return donnees.COULEURS["rouge"]