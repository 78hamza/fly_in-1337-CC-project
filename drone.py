"""
drone.py
------------------------------------------------

This Drone module defines the drone object across
the graph network of this project.
"""


class Drone:
    def __init__(self, id: int, actual_pos: str) -> None:
        self.id = id
        self.actual_pos = actual_pos
