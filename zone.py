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


from enum import Enum


class Z_type(Enum):
    NORMAL = 1
    RESTRICTED = 2
    PRIORITY = 1
    BLOCKED = -1


class Zone:
    """:class::Zone wit metadata received from the parser."""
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
        return self.name == other.name

    def __hash__(self) -> int:
        return hash((self.name,))

    def entry_type(self) -> int:
        """
        Returns the zone type, we needs this info
        in the next logics
        """
        match self.zone_type.upper():
            case Z_type.NORMAL.name:
                return Z_type.NORMAL.value
            case Z_type.RESTRICTED.name:
                return Z_type.RESTRICTED.value
            case Z_type.PRIORITY.name:
                return Z_type.PRIORITY.value
            case Z_type.BLOCKED.name:
                return Z_type.BLOCKED.value
            case _:
                return 0
