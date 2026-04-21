"""
Mob Square Generator.
Developed by:
person6054 aka my discord

Description:
This is a pretty old project I did a while ago while practicing Python.

The goal of this was to be able to make a map 100x100 with multiple different terrain.
Some mobs should be positioned around a certain area without going on certain terrain.

Say a goblin has 10x10 square, and we want to place him on 10 square in those. There is 100 total squares, but not all of them he has a possbility to go on.
Since the goblin cannot go on the ocean, it skips those squares, and will look for other squares to place it on.
This map gives us enemies on a square that we can locate in coordinates such as (39,20) and see if there is an enemy there based on what we made.
And this allows us to create a randomized yet balanced map with certain mobs higher up in the map and weaker ones below, which is how I created my first starter game in python a while ago. 
"""

import random
import time

# Stores the built map string later
Map = None

# Stores the legend text later
Legend = None

# Symbols used when drawing each terrain type on the text map
terrain_symbols = {
    "ocean": "~",
    "mountains": "^",
    "forest": "T",
    "desert": "D",
    "swamp": "S",
    "city": "#",
    "road": "=",
    "ruins": "+",
    "castle walls": "—",
    "castle": "🏰",
}

# Where each terrain type is allowed to generate on the 100x100 map
# First list = x ranges
# Second list = y ranges
terrain_bounds = {
    "ocean": [
        # x
        [[0, 10], [90, 100], [0, 10], [90, 100], [0, 5], [95, 100], [10, 20], [80, 90], [10, 20], [80, 90], [20, 80],
         [20, 80], [5, 95]],
        # y
        [[0, 10], [0, 10], [90, 100], [90, 100], [10, 90], [10, 90], [0, 5], [0, 5], [97, 100], [97, 100], [0, 2],
         [98, 100], [35, 37]]
    ],
    "mountains": [
        # x
        [[49, 52], [75, 85], [20, 25], [85, 90], [0, 100]],
        # y
        [[10, 90], [50, 60], [20, 30], [10, 20], [0, 100]],
    ],
    "forest": [
        # x
        [[20, 40], [70, 80], [20, 25]],
        # y
        [[50, 60], [60, 80], [55, 60]],
    ],
    "desert": [
        # x
        [[25, 30], [70, 75]],
        # y
        [[70, 75], [20, 30]],
    ],
    "swamp": [
        # x
        [[20, 30], [30, 40]],
        # y
        [[10, 20], [80, 90]],
    ],
    "city": [
        # x
        [[20, 23], [70, 73], [20, 23], [80, 83], [0, 100]],
        # y
        [[80, 83], [80, 83], [40, 43], [40, 43], [10, 100]],
    ],
    "road": [
        # x
        [[10, 45], [70, 90]],
        # y
        [[86, 87], [50, 51]],
    ],
    "ruins": [
        # x
        [[0, 100]],
        # y
        [[0, 100]],
    ],
    "castle walls": [
        # x
        [[0, 100]],
        # y
        [[10, 12]],
    ],
    "castle": [
        # x
        [[49, 50]],
        # y
        [[2, 3]],
    ],
}

# Chance for each terrain area above to fill in its tiles
terrain_chances = {
    "ocean": [75, 75, 75, 90, 90, 90, 75, 75, 75, 75, 75, 75, 75],
    "mountains": [55, 50, 30, 50, 0.5],
    "forest": [10, 10, 10],
    "desert": [50, 50],
    "swamp": [25, 25],
    "city": [50, 50, 50, 50, 0.1],
    "road": [1, 1],
    "ruins": [0.5],
    "castle walls": [100],
    "castle": [100],
}

# Map size
width = 100
height = 100

# Tracks the current background image object
currentBackgroundImage = None

# Maps section names to background image files
backgroundDictionary = {
    "desert": "Desert.jpg",
    "plains": "CampingField.jpg",
    "forest": "Forest.jpg",
    "ocean": "EmptySky.png",
    "city": "RockCity.jpg",

    "castle walls": "TowerSiege.jpg",
    "castle": "Arena.jpg",

    "swamp": "FieldWithPong.jpg",
    "ruins": "TempleRuins.jpg",
    "mountains": "MtEverest.jpg",

    "map": "MapBlank.jpg",
    "rest": "LivingRoom.jpg",
    "fight": "Arena.jpg",
    "inventory": "Frame.jpg",
    "death": "HauntedForest.jpg",
}


# Returns the current background object
def get_current_background():
    global currentBackgroundImage

    return currentBackgroundImage


# Generates all terrain positions on the map
def generateTerrain():
    # Stores terrain name -> list of occupied squares
    takenSquares = {}

    # Tracks every used square so terrain does not overlap
    currentTakenSquares = []

    for symbolName, symbol in terrain_symbols.items():

        takenSquares[symbolName] = []

        symbolBounds = terrain_bounds[symbolName]

        xLevel = symbolBounds[0]
        yLevel = symbolBounds[1]

        # Goes through each bounds region for this terrain type
        for i in range(0, len(xLevel)):

            symbolChance = terrain_chances[symbolName][i]

            xBounds = xLevel[i]
            yBounds = yLevel[i]

            x1 = xBounds[0]
            x2 = xBounds[1]

            y1 = yBounds[0]
            y2 = yBounds[1]

            # Finds the size of this region
            totalX = abs(x1 - x2)
            totalY = abs(y1 - y2)
            totalSquares = totalX * totalY

            # Calculates how many tiles should be filled based on chance
            maxPossibleSquares = totalSquares * (symbolChance / 100)

            if maxPossibleSquares >= totalSquares:
                maxPossibleSquares = totalSquares

            currentSquareAmount = 0

            # Randomly keeps placing terrain until the region has enough tiles filled
            while currentSquareAmount < maxPossibleSquares:

                chosenX = random.randint(x1, x2)
                chosenY = random.randint(y1, y2)

                # If the range is only one x or one y, force that exact value
                if x1 == x2:
                    chosenX = x1
                if y1 == y2:
                    chosenY = y1

                # Prevents other terrain from generating over the castle wall strip
                if 0 <= chosenX <= 100 and 10 <= chosenY <= 12 and symbolName != "castle walls":
                    continue

                # Only place the tile if it has not already been taken
                if not [chosenX, chosenY] in currentTakenSquares:
                    takenSquares[symbolName].append([chosenX, chosenY])
                    currentTakenSquares.append([chosenX, chosenY])

                    currentSquareAmount += 1

    return takenSquares


# Generates terrain immediately when script starts
takenSquares = generateTerrain()


# Builds the text version of the map
def DrawMap(player):
    global Map
    global takenSquares
    print("Drawing map")
    Map = ""

    for y in range(height):
        row = ""
        for x in range(width):
            # Draw the player if this is their current position
            if [x, y] == player.currentSquare:
                print(x, y)
                row += "X"  # Player symbol
                continue

            symbol_drawn = False

            # Check each terrain to see if it occupies this square
            for terrain, squares in takenSquares.items():
                if [x, y] in squares:
                    row += terrain_symbols[terrain]
                    symbol_drawn = True
                    break

            # If nothing was placed here, use plains
            if not symbol_drawn:
                row += "."  # Empty space

        Map += row + "\n"
    return takenSquares, Map


# Returns all terrain square data
def get_takensquares():
    global takenSquares

    return takenSquares


# Returns the built map string and legend
def get_map_and_legend():
    global Map
    global legend

    return Map, legend


# Builds the legend text for the map symbols
def DrawLegend():
    global legend
    legend = """
        Legend

        ~: Ocean/sea

        ^: Mountains

        T: Forest

        .: Plains/grassland

        D: Desert

        S: Swamp/marsh

        #: City/major settlement

        =: Road/trade route

        +: Ruins/ancient site

        —: Castle Walls

        🏰: Castle

        X: You

        """
    return legend


# Sets up the spawn bounds for enemies
enemy_bounds = {
    "goblin": [

        # x
        [[0, 100]],

        # y
        [[20, 95]]
    ],
    "golem": [

        # x
        [[49, 52], [75, 85], [20, 25], [85, 90], [0, 100]],

        # y
        [[10, 90], [50, 60], [20, 30], [10, 20], [0, 100]],
    ],
    "Lion": [

        # x
        [[0, 100]],

        # y
        [[0, 100]],
    ],
    "Werewolf": [

        # x
        [[20, 30], [30, 40]],
        # y
        [[10, 20], [80, 90]],

    ],
    "Tiger": [

        # x
        [[0, 100]],

        # y
        [[0, 100]],

    ],
    "Skeleton": [

        # x
        [[0, 100], [25, 30], [70, 75]],

        # y
        [[10, 20], [70, 75], [20, 30]],
    ],
    "LochnessMonster": [  #
        # x
        [[0, 10], [90, 100], [0, 10], [90, 100], [0, 5], [95, 100], [10, 20], [80, 90], [10, 20], [80, 90], [20, 80],
         [20, 80], [5, 95]],
        # y
        [[0, 10], [0, 10], [90, 100], [90, 100], [10, 90], [10, 90], [0, 5], [0, 5], [97, 100], [97, 100], [0, 2],
         [98, 100], [35, 37]]
    ],
    "Knight": [

        # x
        [[0, 100], [10, 90]],
        # y
        [[10, 12], [2, 9]],

    ],
    "Samurai": [

        # x
        [[0, 100], [10, 90]],
        # y
        [[10, 12], [2, 9]],

    ],
}

# Spawn chances for each enemy within each of their bounds areas
enemy_chances = {
    "goblin": [25],
    "golem": [55, 50, 30, 50, 0.5],

    "Lion": [3],
    "Werewolf": [25, 25],

    "Tiger": [3],
    "Skeleton": [20, 50, 50],
    "LochnessMonster": [20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20],

    "Knight": [20, 15],
    "Samurai": [20, 15],
}

# What terrain each enemy is allowed to appear in
enemy_areas = {
    "goblin": ["forest", "swamp"],

    "golem": ["mountains", "desert"],
    "Lion": ["mountains", "forest"],
    "Werewolf": ["forest", "swamp", "ruins", "desert"],

    "Tiger": ["mountains", "forest"],
    "Skeleton": ["ruins", "desert"],
    "LochnessMonster": ["swamp", "ocean", "plains"],

    "Knight": ["castle walls"],
    "Samurai": ["castle walls", "ruins"],
}


# Generates enemy positions across the map
def SetUpEnemySquares():
    takenEnemySquares = {}
    blockedSquares = []

    for mobName, bounds in enemy_bounds.items():

        takenEnemySquares[mobName] = []
        enemyBounds = enemy_bounds[mobName]

        xLevel = bounds[0]
        yLevel = bounds[1]

        mobAreas = enemy_areas[mobName]

        print(f"Generating enemies for: {mobName}")
        print(f"Allowed areas: {mobAreas}")
        print(f"Blocked squares count: {len(blockedSquares)}")

        # Any terrain not allowed for this enemy gets blocked off
        for squareName, squares in takenSquares.items():

            if not squareName in mobAreas and not "all" in mobAreas:
                for square in squares:
                    blockedSquares.extend(square)

        print(f"Blocked squares count: {len(blockedSquares)}")

        # Goes through each enemy bounds section
        for i in range(0, len(xLevel)):

            enemyChance = enemy_chances[mobName][i]

            xBounds = xLevel[i]
            yBounds = yLevel[i]

            x1 = xBounds[0]
            x2 = xBounds[1]

            y1 = yBounds[0]
            y2 = yBounds[1]

            totalX = abs(x1 - x2)
            totalY = abs(y1 - y2)
            totalSquares = totalX * totalY

            maxPossibleSquares = totalSquares * (enemyChance / 100)

            if maxPossibleSquares >= totalSquares:
                maxPossibleSquares = totalSquares

            currentSquareAmount = 0

            # Randomly place enemy spawn tiles until enough have been created
            while currentSquareAmount < maxPossibleSquares:

                chosenX = random.randint(x1, x2)
                chosenY = random.randint(y1, y2)

                if x1 == x2:
                    chosenX = x1
                if y1 == y2:
                    chosenY = y1

                # Only place if this square is not blocked already
                if not [chosenX, chosenY] in blockedSquares:
                    takenEnemySquares[mobName].append([chosenX, chosenY])
                    blockedSquares.append([chosenX, chosenY])

                    currentSquareAmount += 1

    print(f"Total mob squares: {len(takenEnemySquares['goblin'])}")
    return takenEnemySquares


# Generates enemy squares immediately when script starts
enemySquares = SetUpEnemySquares()


# print(enemySquares)

# Checks if a given player square contains an enemy
def EnemyOnSquare(playerSquares):
    X = playerSquares[0]
    Y = playerSquares[1]

    for enemyName, squares in enemySquares.items():

        for square in squares:
            if square[0] == X and square[1] == Y:
                return enemyName


# Removes an enemy square after an enemy is defeated or cleared
def RemoveEnemySquare(enemyName, currentSquares):
    X = currentSquares[0]
    Y = currentSquares[1]

    enemy_list = enemySquares[enemyName]

    try:
        enemy_list.remove([X, Y])
    except:
        print("Didn't find mob on square")


"""
print(EnemyOnSquare([23, 60]))
RemoveEnemySquare("goblin", [23,60])
print(EnemyOnSquare([23, 60]))
"""
