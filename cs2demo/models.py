from dataclasses import dataclass, asdict

@dataclass (kw_only=True, frozen=True)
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
    adr: float
    not_hltv_rating: float
    kast: float
    #Opening duels
    rounds_openers_won: list [int]
    rounds_openers_lost: list [int]

    @property
    def openers_won(self) -> int:
        return len(self.rounds_openers_won)

    @property
    def openers_lost(self) -> int:
        return len(self.rounds_openers_lost)
    
    @property
    def openers_attempted(self) -> int:
        return self.openers_won + self.openers_lost

    def to_dict(self) -> dict:
        data = asdict(self)
        data["openers_won"] = self.openers_won
        data["openers_lost"] = self.openers_lost
        data["openers_attempted"] = self.openers_attempted
        return data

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