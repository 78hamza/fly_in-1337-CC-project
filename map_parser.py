"""
parser.py
---------------------------------------

This Parser module is the door for our program to get all resources
it needs to be extracted with a set of rules and conditions,
you can find a detailed document in /docs/parser_design.md.
"""


from dataclasses import dataclass


from zone import Zone
from connection import Connection


@dataclass
class ParseMap:
    """
    :class::ParseMap the vault of the data extracted from the map files

    Note: max_drones on the start and end zones is stored as given but is
    void at runtime - the simulation exempts those two zones from capacity
    limits (subject VII.2).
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
        self.start_zone: str = ""
        self.end_zone: str = ""
        self._allowed_metadata: list[str] = ["color", "max_drones",
                                             "max_link_capacity", "zone"]
        self._allowed_zones_type: list[str] = ["normal", "priority",
                                               "restricted", "blocked"]
        self._load(file_path)

    def _load(self, file_path: str) -> None:
        """
        Loads the map file data.
        """
        if not file_path:
            raise ParserError(
                0,
                f"Cannot open file {file_path}."
                "Make sure of the path and the content!"
            )
        try:
            with open(file_path, 'r') as f:
                self.data = f.readlines()
        except OSError as err:
            raise ParserError(0, f"Cannot open file {file_path}: {err}")

    def _strip_comment(self, line: str) -> str:
        """
        Remove an inline comment and surrounding whitespace from a line.

        Args:
            line: the raw line read from the map file.

        Returns:
            The line without its comment part, stripped.
        """
        if '#' in line:
            line = line[:line.index('#')]
        return line.strip()

    @property
    def check_first_line(self) -> bool:
        """
        This method checks the map file
        if `nb_drones` is defined at top.

        Returns:
            True if the nb_drones at top False otherwise
        """
        # first we remove the comments and empty lines
        tmp = [self._strip_comment(ln) for ln in self.data]
        tmp = [ln for ln in tmp if ln]
        if not tmp:
            raise ParserError(0, "The map file is empty!")
        return tmp[0].startswith('nb_drones:')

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
        for n, raw in enumerate(self.data, 1):
            line = self._strip_comment(raw)
            if not line:
                continue
            line_items = line.split()
            if len(line_items) != 2:
                raise ParserError(
                    int(n),
                    "The nb_drones field must be exactly one value"
                )
            try:
                nb_drones = int(line_items[1])
            except ValueError:
                raise ParserError(
                    int(n),
                    f"nb_drones must be an integer, got '{line_items[1]}'"
                )
            if nb_drones <= 0:
                raise ParserError(
                    int(n),
                    "nb_drones must be a positive integer"
                )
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

        for n, raw in enumerate(self.data, 1):
            line = self._strip_comment(raw)
            if not line:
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
        for n, raw in enumerate(self.data, 1):
            line = self._strip_comment(raw)
            if not line:
                continue
            if line.startswith("connection:"):
                conn[f"{n}"] = line
        return conn

    def _parse_metadata(self, n: int, text: str) -> dict[str, str]:
        """
        Read a metadata block and return its key/value pairs.

        Args:
            n: the line number, used for error reporting.
            text: the raw metadata part of the line, brackets included.

        Returns:
            A dict mapping each metadata key to its value.
        """
        text = text.strip()
        if not text.startswith('[') or not text.endswith(']'):
            raise ParserError(
                n,
                "The metadata section must start with "
                "'[' and ends with ']' !!"
            )

        inner = text[1:-1].strip()
        metadata_map: dict[str, str] = {}
        if not inner:
            return metadata_map

        for item in inner.split():
            if '=' not in item:
                raise ParserError(
                    n,
                    "The metadata section must respect syntax"
                    "[<metadata>=<value>]"
                )
            pair = item.split('=')
            if len(pair) != 2 or not pair[0] or not pair[1]:
                raise ParserError(
                    n,
                    "The metadata section must respect syntax"
                    "[<metadata>=<value>]"
                )
            k, v = pair[0], pair[1]
            if k not in self._allowed_metadata:
                raise ParserError(
                    n,
                    f"The key {k} is not in the allowed metadata keys!"
                )
            if k in metadata_map:
                raise ParserError(
                    n,
                    f"The key {k} is repeated in the same metadata block!"
                )
            metadata_map[k] = v
        return metadata_map

    def _positive_int(self, n: int, value: str, field: str) -> int:
        """
        Convert a metadata value to a strictly positive integer.

        Args:
            n: the line number, used for error reporting.
            value: the raw text to convert.
            field: the metadata key name, used in the error message.

        Returns:
            The converted value.
        """
        try:
            number = int(value)
        except ValueError:
            raise ParserError(
                n,
                f"The {field} value must be a positive integer!"
            )
        if number <= 0:
            raise ParserError(
                n,
                f"The {field} value must be a positive integer!"
            )
        return number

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

        if len(start_line) != 1:
            raise ParserError(
                0,
                "Exactly one start_hub required, "
                f"found {len(start_line)}!"
            )
        if len(end_line) != 1:
            raise ParserError(
                0,
                "Exactly one end_hub required, "
                f"found {len(end_line)}!"
            )
        zones: dict[str, Zone] = {}
        start_zone = start_line[0].split()[1]
        end_zone = end_line[0].split()[1]

        for n, line in zones_lines.items():
            # split the optional [ ... ] block away from the fixed fields
            meta_text = ""
            head = line
            if '[' in line:
                bracket = line.index('[')
                meta_text = line[bracket:]
                head = line[:bracket].strip()

            line_items = head.split()
            if len(line_items) != 4:
                raise ParserError(
                    int(n),
                    "A zone line must be "
                    "<prefix> <name> <x> <y> [metadata]"
                )

            zone_name = line_items[1]
            if zone_name in zones.keys():
                raise ParserError(
                    int(n),
                    "The zone names must be uniqu!"
                )
            if '-' in zone_name:
                raise ParserError(
                    int(n),
                    "The zone names accept all the characters "
                    "except for spaces and dashes."
                )

            try:
                x = int(line_items[2])
                y = int(line_items[3])
            except ValueError:
                raise ParserError(
                    int(n),
                    "The x, y coordinates must be integers."
                )

            color = "none"
            zone_type = "normal"
            max_drones = 1

            if meta_text:
                metadata_map = self._parse_metadata(int(n), meta_text)

                if "max_link_capacity" in metadata_map:
                    raise ParserError(
                        int(n),
                        "max_link_capacity belongs to connections, "
                        "not to zones!"
                    )

                zone_type = metadata_map.get("zone", "normal")
                if zone_type not in self._allowed_zones_type:
                    raise ParserError(
                        int(n),
                        "The zone type is not in "
                        "the allowed zone types "
                        "['normal', 'priority', "
                        "'restricted', 'blocked']]"
                    )

                color = metadata_map.get("color", "none")

                if "max_drones" in metadata_map:
                    # the value is always validated, even on start and end,
                    # so a malformed map is still rejected (subject VII.4)
                    max_drones = self._positive_int(
                        int(n), metadata_map["max_drones"], "max_drones"
                    )

            zone = Zone(
                zone_name,
                x,
                y,
                color,
                max_drones,
                zone_type
            )
            zones[zone_name] = zone

        if start_zone not in zones or end_zone not in zones:
            raise ParserError(
                0,
                "The start and end zones must be defined!"
            )

        self.zones = zones
        self.start_zone = start_zone
        self.end_zone = end_zone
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
        seen: set[tuple[str, str]] = set()

        for n, line in conn_lines.items():
            # split the optional [ ... ] block away from the pair
            meta_text = ""
            head = line
            if '[' in line:
                bracket = line.index('[')
                meta_text = line[bracket:]
                head = line[:bracket].strip()

            line_items = head.split()
            if len(line_items) != 2:
                raise ParserError(
                    int(n),
                    "A connection line must be "
                    "connection: <zone1>-<zone2> [metadata]"
                )

            parts = line_items[1].split('-')
            if len(parts) != 2 or not parts[0] or not parts[1]:
                raise ParserError(
                    int(n),
                    "connection must be <zone1>-<zone2>"
                )

            zone1 = parts[0]
            zone2 = parts[1]

            if zone1 == zone2:
                raise ParserError(
                    int(n),
                    "A connection cannot link a zone to itself!"
                )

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

            # a-b and b-a are the same connection, so the pair is sorted
            # before it is stored, which makes both spellings collide
            key = (min(zone1, zone2), max(zone1, zone2))
            if key in seen:
                raise ParserError(
                    int(n),
                    "The duplicates connections is forbidden."
                )
            seen.add(key)

            max_link_capacity = 1
            if meta_text:
                metadata_map = self._parse_metadata(int(n), meta_text)
                for k in metadata_map:
                    if k != "max_link_capacity":
                        raise ParserError(
                            int(n),
                            "Connection metadata must be `max_link_capacity`"
                        )
                if "max_link_capacity" in metadata_map:
                    max_link_capacity = self._positive_int(
                        int(n),
                        metadata_map["max_link_capacity"],
                        "max_link_capacity",
                    )

            conn = Connection(zone1, zone2, max_link_capacity)
            res_conn.append(conn)
        return res_conn

    def _check_unknown_lines(self) -> None:
        """
        Reject any line that is not a comment, a blank line, or one of
        the four known prefixes (subject VII.4, last rule).
        """
        prefixes = ("nb_drones:", "start_hub:", "hub:",
                    "end_hub:", "connection:")
        for n, raw in enumerate(self.data, 1):
            line = self._strip_comment(raw)
            if not line:
                continue
            if not line.startswith(prefixes):
                raise ParserError(
                    int(n),
                    f"Unknown line: '{line[:30]}'"
                )

    def load_parse_map(self) -> ParseMap:
        """
        Load the parsing map :class::ParseMap, that
        includes the data needed extracted from the map file.

        Returns:
            :class::ParseMap object.
        """
        self._check_unknown_lines()
        nb_drones = self.load_nb_drones
        start_zone, end_zone, zones = self.create_zones
        connections = self.create_connections
        return ParseMap(
            nb_drones,
            start_zone,
            end_zone,
            zones,
            connections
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

    except ParserError as e:
        print(e)
    except Exception as e:
        print(e)
