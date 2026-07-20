"""
zone.py
--------

This module representing the zone (nodes) in the graph network,
the class is receiving metadata that extracted directly from the
:class::Parser:
    - name: str
    - x, y: int, int
    - color: str = None
    - max_drones: int = 1
    - zone_type: str = normal

Here we don't checks these metadata, we give the responsability
to the :class::Parser
"""


class Zone:
    """Zone Factory with corresponding metadata."""
    def __init__(self, name: str, x: int, y: int,
                 color: str | None = None, max_drones: int = 1,
                 zone_type: str = "normal"
                 ) -> None:
        self.name = name
        self.x = x
        self.y = y
        self.color = color
        self.zone_type = zone_type
        self.max_drones = max_drones

    def __eq__(self, other) -> bool:
        if not isinstance(other, Zone):
            return NotImplemented
        return (
            self.name == other.name and
            self.x == other.x and
            self.y == other.y and
            self.color == other.color and
            self.zone_type == other.zone_type and
            self.max_drones == other.max_drones
        )

    def __hash__(self) -> int:
        return hash((
            self.name,
            self.x,
            self.y,
            self.color,
            self.zone_type,
            self.max_drones
        ))

    def entry_type(self):
        """
        Returns the zone type, we needs this info
        in the next logics
        """
        return self.zone_type
