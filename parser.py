"""
parser.py
---------------------------------------

This Parser module is the door for our program to get all resources
it needs to be extracted with a set of rules and conditions,
you can find a detailed document in /docs/parser_design.md.
"""


from dataclasses import dataclass
from tracemalloc import start
from typing import Any


from zone import Zone
from connection import Connection


@dataclass
class ParseMap:
    """
    :class::ParseMap the vault of the data extracted from the map files
    """
    nb_drones: int
    start: str
    end: str
    zones: dict[str, Zone]
    connections: list[Connection]

class ParserError(Exception):
    """
    :class::ParserError inherits the Exception base class
    for parsing errors
    """
    def __init__(self, n: int, message: str) -> None:
        super().__init__(message)
        self.n = n
        self.message = message

    def __str__(self) -> str:
        return f"line {self.n} -> {self.message}"


class Parser:
    """:class::Parser extracts required fields and validate, apply them."""
    def __init__(self, file_path: str) -> None:
        self.data: list[str] = []
        self.nb_drones: int = 0
        self.zones: dict[str, dict[str, Any]]
        self._allowed_metadata: list[str] = ["color", "max_drones",
            "max_link_capacity", "zone"]
        self._allowed_zones_type: list[str] = ["normal", "priority",
            "restricted", "blocked"]
        self._laod(file_path)

    def _laod(self, file_path: str) -> None:
        if not file_path:
            raise ParserError(
                0,
                f"Cannot open file {file_path}."
                "Make sure of the path and the content!"
            )
        with open(file_path, 'r') as f:
            self.data = f.readlines()

    @property
    def check_first_line(self) -> bool:
        # first we remove the comments and new lines
        for line in self.data:
            if line.startswith('#') or line.startswith('\n'):
                self.data.remove(line)

        if self.data[0].startswith("nb_drones:"):
            return True
        else:
            return False

    @property
    def load_nb_drones(self) -> int:
        if not self.check_first_line:
            raise ParserError(
                0,
                "The map file must start with `nb_drones`!!"
            )

        for n, line in enumerate(self.data, 1):
            if line.startswith('#'):
                continue
            l_line = line.split(':')
            if len(l_line) > 2:
                raise ParserError(
                    n,
                    "The line must contain only"
                    "the nb_drones and its value!"
                )
            if "nb_drones" in l_line[0].strip():
                v = l_line[1]
                if not v.isdigit() or v.startswith('-'):
                    raise ParserError(n, "The value must be positive int!")
                else:
                    self.nb_drones = int(v)
        # raise ParserError()

    @property
    def load_zones(self) -> dict[str, str]:
        """
        A property method to load all the zones lines
        from the map file

        Returns:
            A dict of zones names and its appropriate object.
        """
        zones_lines = {}

        for n, line in enumerate(self.data, 1):
            if line.startswith('#') or line.startswith('\n'):
                continue
            if (
                line.startswith('start_hub:')
                or
                line.startswith('hub:')
                or
                line.startswith('end_hub:')
            ):
                zones_lines[f'{n}'] = line
        return zones_lines

    @property
    def load_connections(self) -> dict[str, str]:
        """
        A property method to load all the connection lines

        Returns:
            A dict of `n` representing the line and
            connections line it self.
        """
        conn: dict[str, str] = {}
        for n, line in enumerate(self.data, 1):
            if line.startswith('#') or line.startswith('\n'):
                continue
            if line.startswith("connection:"):
                conn[f"{n}"] = line
        return conn

    @property
    def create_zones(self) -> tuple[str, str, dict[str, Zone]]:
        """
        loop over the waypoints section and extract
        the conrrespondant zone data.

        Returns:
            A tuple of start, end and :class::Zone object
            mapped with zone names.
        """
        zones_lines = self.load_zones

        # first let's the start and the end waypoints
        start_line = [line for line in zones_lines.values() if
            line.startswith('start_hub:')]

        end_line = [line for line in zones_lines.values() if
            line.startswith('end_hub:')]

        if len(start_line) > 1:
            raise ParserError(
                -1,
                "The map must contain exaclty one start hub!"
            )
        if len(end_line) > 1:
            raise ParserError(
                -1,
                "The map must contain exaclty one end hub!"
            )
        zones: dict[str, Zone] = {}
        start = start_line[0]
        end = end_line[0]
        for n, line in zones_lines.items():
            line_items = line.split(' ')
            zone_name = line_items[1]
            if '-' in zone_name or ' ' in zone_name:
                raise ParserError(
                    int(n),
                    "The zone name be clear by any of"
                    "- or space character"
                )
            x = line_items[2]
            y = line_items[3]
            if not x.isdigit() or x.startswith('-'):
                raise ParserError(
                    int(n),
                    "The x coordinator must be positive int"
                )
            if not y.isdigit() or y.startswith('-'):
                raise ParserError(
                    int(n),
                    "The y coordinator must be positive int"
                )
            x, y = int(x), int(y)
            # metadata
            metadata = line_items[4].strip('[')
            metadata = line_items[4].strip(']')
            metadata_items = metadata.split(' ')
            metadata_map = {}
            for i in metadata_items:
                if '=' not in i:
                    raise ParserError(
                        int(n),
                        "The metadata section must respect syntax"
                        "[<metadata>=<value>]"
                    )
                pair = i.split('=')
                k, v = pair[0], pair[1]
                if k not in self._allowed_metadata:
                    raise ParserError(
                        int(n),
                        "The key is not in the allowed metadata keys!"
                    )
                if k == "zone":
                    if v not in self._allowed_zones_type:
                        raise ParserError(
                            int(n),
                            "The zone type is not in the allowed zone types"
                            "['normal', 'priority', 'restricted', 'blocked']]"
                        )
                metadata_map[k] = v
            color = metadata_map.get("color", "")
            zone_type = metadata_map.get("zone", "")
            max_drones = metadata_map.get("max_drones", "")

            if not max_drones.isdigit():
                raise ParserError(
                    int(n),
                    "The max_drones values must be positive integers!"
                )
            zone = Zone(
                zone_name,
                x,
                y,
                color,
                zone_type,
                max_drones
            )
            zones[zone_name] = zone
        return (start, end, zones)

    @property
    def create_connections(self) -> list[Connection]:
        """
        Create :class::Connection objects from the load connection.

        Returns:
            A list of :class::Connection objects
        """
        conn_lines = self.load_connections
        res_conn: list[Connection] = []

        for n, line in conn_lines.items():
            line_items = line.split(' ')

            if (
                not line_items[1].startswith('-')
                or
                '-' not in line_items[-1]
                or
                '-' not in line_items[1]
            ):
                raise ParserError(
                    int(n),
                    "The connection zones must be with this syntax"
                    "<zone1>-<zone2>"
                )
            conn_pair = line_items[1].split('-')
            zone1 = conn_pair[0]
            zone2 = conn_pair[1]

            # now we enter to the metadata we have only one
            metadata = line_items[2].strip('[')
            metadata = line_items[2].strip(']')
            if not metadata.startswith('='):
                raise ParserError(
                    int(n),
                    "The metadata section must respect syntax: "
                    "[<metadata>=<value>]"
                )
            metadata_items = metadata.split('=')
            if metadata_items[0] != "max_link_capacity":
                raise ParserError(
                    int(n),
                    "Connection metadata must be `max_link_capacity`"
                )
            if not metadata_items[1].isdigit():
                raise ParserError(
                    int(n),
                    "The `max_link_capacity` must be positive integer."
                )
            max_link_capacity = int(metadata_items[1])
            conn = Connection(zone1, zone2, max_link_capacity)
            res_conn.append(conn)
        return res_conn

    def load_parse_map(self, parse_map: ParseMap) -> ParseMap:
        """
        pass
        """
        start_zone, end_zone, zones = self.create_zones
        return ParseMap(
            self.load_nb_drones,
            start_zone,
            end_zone,
            zones,
            self.create_connections
        )


if __name__ == "__main__":
    try:
        file_path = "/home/hamzabouzian/dev/1337/42_projects/fly_in/maps/easy/03_basic_capacity.txt"

        parser = Parser(file_path)

        print(parser.load_connections)
    except Exception as e:
        print(e)
