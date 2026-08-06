from dataclasses import dataclass


@dataclass
class PlayerData:
    """Class to track client stats pulled from a demo."""
    #Basic Info and Stats
    name: str
    steamid: int
    start_side: str
    is_coach: bool
    kills: int
    assists: int
    deaths: int
    total_dmg: int
    rounds_played: int 
    adr: int
    not_hltv_rating: float
    kast: float
    #Opening duels
    openers_won: int
    openers_lost: int
    total_openers: int
    rounds_openers_won: list [int]
    rounds_openers_lost: list [int]
    rounds_openers: list [int]

"""
    TODO: Currently not tracking this data, would like to eventually.
    
    #Clutches
    clutch_v_1: int
    clutch_v_2: int
    clutch_v_3: int
    clutch_v_4: int
    clutch_v_5: int
    total_clutches: int
    rounds_clutched: list [int]
    #Grenades
    he_grenade_throws: int
    he_grenade_damage: int
    molotov_throws: int
    molotov_damage: int
    smoke_grenade_throws: int
    flash_grenade_throws: int
    
"""