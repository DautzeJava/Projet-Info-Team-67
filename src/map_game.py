COLS = ["a", "b", "c", "d", "e", "f", "g", "h", "|", "i", "j", "k", "l", "m", "n", "o", "p", "q", "r", "s", "t"]



def create_map():
    """Return a new empty map as a list of lists, with the wall"""
    return [
        ['.', '.', '.', '.', '.', '.', '.', '.', '|', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.'],
        ['.', '.', '.', '.', '.', '.', '.', '.', '|', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.'],
        ['.', '.', '.', '.', '.', '.', '.', '.', '|', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.'],
        ['.', '.', '.', '.', '.', '.', '.', '.', '|', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.'],
        ['.', '.', '.', '.', '.', '.', '.', '.', '|', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.'],
        ['.', '.', '.', '.', '.', '.', '.', '.', '|', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.'],
        ['.', '.', '.', '.', '.', '.', '.', '.', '|', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.'],
        ['.', '.', '.', '.', '.', '.', '.', '.', '|', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.'],
    ]

def display_map(grid, info=[]):
    """Print the map, with the information on its right."""
    sep_ligne = " " * 36 + "|"
    lines = ["    " + "   ".join(COLS), sep_ligne]
    for i in range(len(grid)):
        lines.append(str(i + 1) + "   " + "   ".join(grid[i]))
        lines.append(sep_ligne)
    for i in range(len(lines)):
        if i < len(info):
            # sep_ligne fait 37 caractères, toutes les autres lignes en font 85
            longueur_visible = 37 if lines[i] == sep_ligne else 85            
            spaces = " " * (90 - longueur_visible)
            print(lines[i] + spaces + info[i])
        else:

            print(lines[i])
    print(" " * 12 + "VILLAGE ZONE" + " " * 12 + "|" + " " * 19 + "MONSTER ZONE")
