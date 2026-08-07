from dataclasses import dataclass, asdict

@dataclass(kw_only=True, frozen=True)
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
    not_hltv_rating: float
    kast: float
    #Opening duels
    rounds_openers_won: list [int]
    rounds_openers_lost: list [int]

    @property
    def adr(self) -> float:
        # if rounds_played == 0 then something went wrong, that shouldn't happen
        if self.rounds_played == 0:
            return 0
        return self.total_dmg / self.rounds_played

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

