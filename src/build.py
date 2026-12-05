import donnees
import combat

def zone_of(column, config):  # which zone a column belongs to
    """Return the zone of a column: 'village', 'wall_column' or 'monster_zone'"""
    if column <= config["map"]["village_last_column"]:  # left side of the map
        return "village"
    if column == config["map"]["wall_column"]:  # the wall column
        return "wall_column"
    return "monster_zone"  # everything to the right of the wall

def count_built(state, building_id):  # how many of this building already exist
    """Return the number of buildings of this type already built."""
    total = 0
    for placed in state["buildings"]:
        if placed["id"] == building_id:
            total += 1
    return total

def place_building(state, grid, config, data, row, col):
    """Try to place a building on the map. Return (True, message) if built, or (False, reason) if refused."""
    if row < 0 or row >= len(grid) or col < 0 or col >= len(grid[0]):
        return False, "Position outside the map."
    if zone_of(col, config) != data["zone"]:
        return False, "This building must be placed in: " + data["zone"] + "."
    if grid[row][col] != ".":
        return False, "This cell is already used."
    if count_built(state, data["id"]) >= data["max_count"]:
        return False, "You reached the maximum number of " + data["name"] + "."
    resource = data["price_resource"]
    if state["resources"][resource] < data["price"]:
        return False, "Not enough " + resource + "."
    
    state["resources"][resource] -= data["price"]
    state["buildings"].append(
        {"id": data["id"], "level": 1, "bonus": 1, "hp": data["hp"], "row": row, "col": col}
    )

    # Colorer uniquement les tours de défense dès leur spawn
    if data["type"] == "defense":
        couleur = combat.get_hp_color(data["hp"], data["hp"])
        grid[row][col] = f"{couleur}{data['symbol']}{donnees.COULEURS['reset']}"
    else:
        grid[row][col] = data["symbol"]

    return True, data["name"] + " built."

def choose_building(b_by_id):
    """Show the buildings and return the chosen one (or None)."""
    buildings = list(b_by_id.values())
    for i in range(len(buildings)):
        data = buildings[i]
        print(i + 1, ":", data["name"], data["symbol"], "-", data["price"], data["price_resource"],"-", data["zone"])
    choice = input("Number of the building : ")
    for i in range(len(buildings)):
        if choice == str(i + 1):
            return buildings[i]
    return None

def ask_position(columns):
    """Ask for a column and a row, return (row, column) or None."""
    letter = input("Colonne (exemple j) : ")
    number = input("Ligne (exemple 3) : ")
    for row in range(8):
        if number == str(row + 1):
            for col in range(len(columns)):
                if columns[col] == letter:
                    return row, col
    return None

def build_menu(state, grid, config, b_by_id, columns):
    """Let the player build a building."""
    print("Gold :", state["resources"]["gold"])
    data = choose_building(b_by_id)
    position = ask_position(columns)
    if data is None or position is None:
        print("Invalid choice")
    else:
        row, col = position
        result = place_building(state, grid, config, data, row, col)
        print(f"{result[1]}")
    input("Press Enter...")

def find_building(state, row, col):
    """Return the building placed on this cell, or None."""
    for placed in state["buildings"]:
        if placed["row"] == row and placed["col"] == col:
            return placed
    return None

def upgrade_building(state, config, data, placed):
    """Upgrade a building if possible. The cost grows with the level."""
    cost = int(data["price"] * config["upgrade"]["cost_multiplier"] ** placed["level"])
    if placed["level"] >= data["max_level"]:
        print("Maximum level reached.")
    elif state["resources"][data["price_resource"]] < cost:
        print("Not enough", data["price_resource"], "- Cost :", cost)
    else:
        state["resources"][data["price_resource"]] -= cost
        placed["level"] += 1
        placed["bonus"] *= config["upgrade"]["bonus_multiplier"]
        placed["hp"] = int(placed["hp"] * config["upgrade"]["hp_multiplier"])
        print(data["name"], "is now level", placed["level"], "- Cost :", cost)

def sell_building(state, grid, config, data, placed):
    """Remove a building and give back part of its price."""
    refund = int(data["price"] * config["sell_refund_ratio"])
    state["resources"][data["price_resource"]] += refund
    state["buildings"].remove(placed)
    if data["symbol"] in grid[placed["row"]][placed["col"]]:
        grid[placed["row"]][placed["col"]] = "."
    print(data["name"], "sold for", refund, data["price_resource"] + ".")

def manage_menu(state, grid, config, b_by_id, columns, choix):
    """Upgrade (choice 2) or sell (choice 3) the building on a cell."""
    position = ask_position(columns)
    if position is None:
        print("Invalid cell.")
    else:
        placed = find_building(state, position[0], position[1])
        if placed is None:
            print("No building here.")
        else:
            data = b_by_id[placed["id"]]
            if choix == 2:
                upgrade_building(state, config, data, placed)
            else:
                sell_building(state, grid, config, data, placed)
    input("Press Enter...")