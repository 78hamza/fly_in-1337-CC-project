class SimulationGUI:
    def __init__(self) -> None:
        pass

    # coordinate mapping
    def compute_scale(self) -> None:
        self

    def pixel(self, zone_name: str) -> tuple[int, int]:
        pass

    # static layer
    @staticmethod
    def draw_static():
        pass

    def colour_for(self, zone_name: str):
        pass

    # drone layer
    def draw_drones(self):
        pass

    def place_ring(
            self,
            drone_id: int,
            cx: float,
            cy: float,
            radius: float,
            in_flight: bool
    ) -> None:
        pass

    # driving the simulation
    def step(self):
        pass

    def tick(self):
        pass

    def toggle_play(self):
        pass

    def finish(self):
        pass

    def show(self):
        pass
