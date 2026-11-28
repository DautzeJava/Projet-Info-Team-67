def zone_of(column, config):  # which zone a column belongs to
    if column <= config["map"]["village_last_column"]:  # left side of the map
        return "village"
    if column == config["map"]["wall_column"]:  # the wall column
        return "wall_column"
    return "monster_zone"  # everything to the right of the wall

def count_built(state, building_id):  # how many of this building already exist
    total = 0
    for placed in state["buildings"]:
        if placed["id"] == building_id:
            total += 1
    return total

def place_building(state, grid, config, data, row, col):
    # returns (True, message) if built, or (False, reason) if refused
    if row < 0 or row >= len(grid) or col < 0 or col >= len(grid[0]):
        return False, "Position outside the map."  # row/col must exist on the map
    if zone_of(col, config) != data["zone"]:
        return False, "This building must be placed in: " + data["zone"] + "."
    if grid[row][col] != ".":
        return False, "This cell is already used."
    if count_built(state, data["id"]) >= data["max_count"]:
        return False, "You reached the maximum number of " + data["name"] + "."
    if state["resources"]["gold"] < data["price"]:
        return False, "Not enough gold."
    state["resources"]["gold"] -= data["price"]  # pay
    state["buildings"].append(
        {"id": data["id"], "level": 1, "hp": data["hp"], "row": row, "col": col}
    )  # remember the building (with its position)
    grid[row][col] = data["symbol"]  # show it on the map
    return True, data["name"] + " built."

def choose_building(b_by_id):
    """Show the buildings and return the chosen one (or None)."""
    buildings = list(b_by_id.values())
    for i in range(len(buildings)):
        data = buildings[i]
        print(i + 1, ":", data["name"], data["symbol"], "-", data["price"], "or -", data["zone"])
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
        print(result[1])
    input("Press Enter...")