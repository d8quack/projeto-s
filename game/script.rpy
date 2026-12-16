
# The script of the game goes in this file.

# Declare characters used by this game. The color argument colorizes the
# name of the character.

define e = Character("Eileen")


# The game starts here.

label start:
    jump test_sandbox_start

    # Show a background. This uses a placeholder by default, but you can
    # add a file (named either "bg room.png" or "bg room.jpg") to the
    # images directory to show it.

    scene bg room

    # This shows a character sprite. A placeholder is used, but you can
    # replace it by adding a file named "eileen happy.png" to the images
    # directory.

    show eileen happy

    # These display lines of dialogue.

    e "You've created a new Ren'Py game."

    e "Once you add a story, pictures, and music, you can release it to the world!"

    # This ends the game.

    return

label test_bag:
    python:
        game_state.add_item("consumables", "hp_potion_small", 3)
        game_state.add_item("consumables", "energy_bar", 2)
        game_state.add_item("equipment", "iron_bat", 1)
        game_state.add_item("equipment", "padded_jacket", 1)
        game_state.add_item("materials", "frost_core", 4)
        game_state.add_item("gifts", "artisan_coffee", 2)
        game_state.add_item("key_items", "recipe_frost_bomb", 1)
        # Se tiver um NPC de teste romanceável:
        if "ally_test" in characters:
            characters["ally_test"].recruited = True
            characters["ally_test"].adult.unlocked_outfits.append("casual_summer")

    call screen inventory_screen
    return