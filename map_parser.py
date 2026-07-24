"""
parser.py
---------------------------------------

This Parser module is the door for our program to get all resources
it needs to be extracted with a set of rules and conditions,
you can find a detailed document in /docs/parser_design.md.
"""


from dataclasses import dataclass
from typing import Any


from zone import Zone
from connection import Connection


@dataclass
class ParseMap:
    """
    :class::ParseMap the vault of the data extracted from the map files
    """
    nb_drones: int
    start_zone: str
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
        self.zones: dict[str, Zone] = {}
        self._allowed_metadata: list[str] = ["color", "max_drones",
            "max_link_capacity", "zone"]
        self._allowed_zones_type: list[str] = ["normal", "priority",
            "restricted", "blocked"]
        self._laod(file_path)

    def _laod(self, file_path: str) -> None:
        """
        Loads the map file data.
        """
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
        """
        This method checks the map file
        if `nb_drones` is defined at top.

        Returns:
            True if the nb_drones at top False otherwise
        """
        # first we remove the comments and new lines
        tmp_data = self.data.copy()
        for line in tmp_data:
            if line.startswith('#') or line.startswith('\n'):
                tmp_data.remove(line)
        if tmp_data[0].startswith("nb_drones:"):
            return True
        else:
            return False

    @property
    def load_nb_drones(self) -> int:
        """
        we fetch the nb_drones values from the loaded data.

        Returns:
            the values fetched.
        """
        nb_drones = 0
        if not self.check_first_line:
            raise ParserError(
                0,
                "The map file must start with `nb_drones`!!"
            )
        for n, line in enumerate(self.data, 1):
            if not line:
                continue
            if line.startswith('#'):
                continue
            line_items = line.split(' ')
            if (
                len(line_items) > 2
                or
                len(line_items) <= 1 and 'nb_drones:' in line_items
            ):
                raise ParserError(
                    int(n),
                    "The nb_drones fiel must be exactly one value"
                )
            if len(line_items) == 2:
                nb_drones = int(line_items[1])
                break
        return nb_drones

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
            if not line:
                continue
            if line.startswith('#'):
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
            if not line:
                continue
            if line.startswith('#'):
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
        is_x_negative = False
        is_y_negative = False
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
        start_zone = start_line[0].split()
        start_zone = start_zone[1]
        end_zone = end_line[0].split()
        end_zone = end_zone[1]
        for n, line in zones_lines.items():
            line_items = line.split(' ')
            zone_name = line_items[1]
            if zone_name in zones.keys():
                raise ParserError(
                    int(n),
                    "The zone names must be uniqu!"
                )
            if '-' in zone_name or ' ' in zone_name:
                raise ParserError(
                    int(n),
                    "The zone names accept all the characters "
                    "except for spaces and dashes."
                )
            if '-' in zone_name or ' ' in zone_name:
                raise ParserError(
                    int(n),
                    "The zone name be clear by any of"
                    "- or space character"
                )
            x = line_items[2]
            y = line_items[3]
            if '-' in x[0]:
                x = x.strip('-')
                is_x_negative = True

            if '-' in y[0]:
                y = y.strip('-')
                is_y_negative = True

            if not x.isdigit():
                raise ParserError(
                    int(n),
                    "The x coordinator must be positive int"
                )
            if not y.isdigit():
                raise ParserError(
                    int(n),
                    "The y coordinator must be positive int"
                )
            if is_x_negative:
                x = -1 * int(x)
            if is_y_negative:
                y = -1 * int(y)
            if len(line_items) > 4:
                metadata = [i.strip('\n') for i in line_items[4:]]
                # metadata
                first_item = metadata[0]
                last_item = metadata[-1]
                if (
                    first_item[0] != '['
                    or
                    last_item[-1] != ']'
                ):
                    raise ParserError(
                        int(n),
                        "The metadata section must start with "
                        "'[' and ends with ']' !!"
                    )
                metadata = [m.strip('[]\n') for m in metadata]
                metadata_map = {}
                for i in metadata:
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
                            f"The key {k} is not in the allowed metadata keys!"
                        )
                    if k == "zone":
                        if v not in self._allowed_zones_type:
                            raise ParserError(
                                int(n),
                                "The zone type is not in "
                                "the allowed zone types "
                                "['normal', 'priority', "
                                "'restricted', 'blocked']]"
                            )
                    metadata_map[k] = v
                color = metadata_map.get("color", "none")
                zone_type = metadata_map.get("zone", "normal")
                max_drones = metadata_map.get("max_drones", '1')
                if max_drones and not max_drones.isdigit():
                    raise ParserError(
                        int(n),
                        "The max_drones value must be positive integers!"
                    )
            else:
                color = "none"
                zone_type = "normal"
                max_drones = '1'
            zone = Zone(
                zone_name,
                x,
                y,
                color,
                int(max_drones),
                zone_type
            )
            zones[zone_name] = zone
        self.zones = zones
        return (start_zone, end_zone, zones)

    @property
    def create_connections(self) -> list[Connection]:
        """
        Create :class::Connection objects from the load connection.

        Returns:
            A list of :class::Connection objects
        """
        conn_lines = self.load_connections
        res_conn: list[Connection] = []
        pairs: dict[str, str] = {}
        for n, line in conn_lines.items():
            line_items = line.split(' ')

            if (
                line_items[1].startswith('-')
                or
                '-' in line_items[-1]
                and
                '-' not in line_items[1]
            ):
                raise ParserError(
                    int(n),
                    "The connection zones must be with this syntax"
                    "<zone1>-<zone2>"
                )

            conn_pair = line_items[1].split('-')
            zone1 = conn_pair[0].strip(' \n')
            zone2 = conn_pair[1].strip(' \n')

            if pairs.get(zone1, "") == zone2 or pairs.get(zone2, "") == zone1:
                raise ParserError(
                        int(n),
                        "The duplicates connections is forbidden."
                    )
            else:
                pairs[zone1] = zone2

            if zone1 not in self.zones.keys():
                raise ParserError(
                    int(n),
                    f"The {zone1} connection is not predefined in zones!"
                )
            if zone2 not in self.zones.keys():
                raise ParserError(
                    int(n),
                    f"The {zone2} connection is not predefined in zones!"
                )
            if len(line_items) > 2:
                # now we enter to the metadata we have only one
                metadata = line_items[2].strip('[]\n')
                if '=' not in metadata:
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
            else:
                max_link_capacity = 1
            conn = Connection(zone1, zone2, max_link_capacity)
            res_conn.append(conn)
        return res_conn

    def load_parse_map(self) -> ParseMap:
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
        file_path = input("enter the file path: \n")

        parser = Parser(file_path)
        parse_map = parser.load_parse_map()

        # let's check the data
        nb_drones = parse_map.nb_drones
        start_zone, end_zone = parse_map.start_zone, parse_map.end
        zones = parse_map.zones
        conn = parse_map.connections

        print("=" * 10)

        print(f"nb_drones: {nb_drones}")
        print(f"start: {start_zone}, end = {end_zone}")

        print("zones detail")

        for k, v in zones.items():
            print(f"key {k} -> ")
            print(f"name: {v.name},", end=" ")
            print(f"x: {v.x},", end=" ")
            print(f"y: {v.y},", end=" ")
            print(f"color: {v.color},", end=" ")
            print(f"zone_type: {v.zone_type},", end=" ")
            print(f"max_droens: {v.max_drones},")
            print("\n")

        print("connections: ")
        for c in parse_map.connections:
            print(f"zone1 {c.zone_a}")
            print(f"zone2 {c.zone_b}")
            print(f"max_link_capacity {c.max_link_capacity}")
            print('\n')

    except Exception as e:
        print(e)
