"""
parser.py
---------------------------------------

This Parser module is the door for our program to get all resources
it needs to be extracted with a set of rules and conditions,
you can find a detailed document in /docs/parser_design.md.
"""


from zone import Zone
from typing import Any


class ParserError(Exception):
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

    def load_nb_drones(self) -> None:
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

    def load_zones(self) -> None:
        """
        This is the method that focus on zones section,
        and load them into the zones dict.
        """

    pass

if __name__ == "__main__":
    try:
        file_path = "/home/hamzabouzian/dev/1337/42_projects/fly_in/maps/easy/03_basic_capacity.txt"

        parser = Parser(file_path)

        parser.load_zones()
        print(parser.zones)
    except Exception as e:
        print(e)
