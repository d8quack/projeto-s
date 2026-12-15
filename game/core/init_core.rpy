init python:
    from core.state import GameState
    from core.characters import PlayerCharacter, AllyNPC, RomanceNPC, FriendlyNPC

default game_state = GameState()

define SFW_MODE = not renpy.loadable("private/init_private.rpy")

default characters = {
    "protagonist": PlayerCharacter("protagonist", "Protagonist", level=1),
    "ally_test": AllyNPC("ally_test", "Combat Ally", level=1),
    "romance_test": RomanceNPC("romance_test", "Campus Romance"),
    "shopkeeper_test": FriendlyNPC("shopkeeper_test", "Weapon Shopkeeper", knows_dungeons=True),
}