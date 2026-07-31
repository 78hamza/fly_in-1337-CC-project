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


_ENTRY_COST = {
    "normal": 1,
    "restricted": 2,
    "priority": 1
}


class Zone:
    """:class::Zone wit metadata received from the parser."""
    def __init__(self, name: str, x: int, y: int,
                 color: str | None = None, max_drones: int = 1,
                 zone_type: str = "normal"
                 ) -> None:
        self.name = name
        self._x = x
        self._y = y
        self._color = color
        self._zone_type = zone_type
        self._max_drones = max_drones

    def __eq__(self, other) -> bool:
        if not isinstance(other, Zone):
            return NotImplemented
        return self.name == other.name

    def __hash__(self) -> int:
        return hash((self.name,))

    def entry_cost(self) -> int:
        """
        Returns the zone type, we needs this info
        in the next logics
        """
        # print(self.zone_type.upper() == Z_type.PRIORITY.name)
        try:
            return _ENTRY_COST[self.zone_type]
        except KeyError:
            raise ValueError(
                f"zone {self.name} has not entry cost: "
                f"zone type {self.zone_type}"
            )

    def get_max_drones(self) -> int:
        """ Returns the max drones for a zone. """
        return self._max_drones
