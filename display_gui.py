"""
display_gui.py
--------------
Graphical interface for the Fly-in simulation.

Draws the zone network from the map coordinate and animates the drones

Lanched from the main.py with --gui flag; the terminal output
remains the default.
"""


import tkinter as tk


from graph import Graph
from simulation import Simulation


# Map metadata colour names -> canvas colours.
NAMED_COLORS: dict[str, str] = {
    "red": "#d24a4a",
    "green": "#4aa85e",
    "blue": "#4a7fd2",
    "yellow": "#d9b73c",
    "orange": "#e08a3c",
    "purple": "#9a5fc0",
    "cyan": "#3fb5c4",
    "magenta": "#c451b0",
    "brown": "#966a4a",
    "lime": "#8bc34a",
    "gold": "#d4a017",
    "gray": "#9a9a9a",
    "grey": "#9a9a9a",
    "white": "#f2f2f2",
    "black": "#3a3a3a",
}

TYPE_COLORS: dict[str, str] = {
    "normal": "#e8e8e2",
    "priority": "#bfe6f5",
    "restricted": "#f7c6c6",
    "blocked": "#9a9a9a",
}

DRONE_PALETTE: list[str] = [
    "#e6194b", "#3cb44b", "#4363d8", "#f58231", "#911eb4",
    "#42d4f4", "#f032e6", "#bfef45", "#fabed4", "#469990",
    "#dcbeff", "#9a6324", "#800000", "#aaffc3", "#808000",
]

BG = "#1e1e24"
FG = "#f0f0f0"
DIM = "#8a8a95"
EDGE = "#565663"


class SimulationGUI:
    """Animation a Simulation on a tkinter canvas."""

    NODE_R = 26
    MARGIN = 90
    WIDTH = 1100
    HEIGHT = 680

    def __init__(self, graph: Graph, sim: Simulation, map_name: str) -> None:
        self.graph = graph
        self.sim = sim
        self.playing = False
        self.finished = False
        self.delay_ms = 700

        self.root = tk.Tk()
        self.root.title(f"Fly-in - {map_name}")
        self.root.config(bg=BG)

        self._build_header()
        self.canvas = tk.Canvas(
            self.root, width=self.WIDTH, height=self.HEIGHT,
            bg=BG, highlightthickness=0,
        )
        self.canvas.pack(fill='both', expand=True, padx=10)
        self._build_controls()

        self._compute_scale()
        self._draw_static()
        self._draw_drones()
        self._update_status("ready — press Play or Step")

    def _build_header(self) -> None:
        bar = tk.Frame(self.root, bg=BG)
        bar.pack(fill="x", padx=14, pady=(12, 4))

        self.turn_label = tk.Label(
            bar, text="turn 0", bg=BG, fg=FG,
            font=("TkFixedFont", 15, "bold"),
        )
        self.turn_label.pack(side="left")

        self.count_label = tk.Label(
            bar, text="", bg=BG, fg=DIM, font=("TkFixedFont", 11),
        )
        self.count_label.pack(side="left", padx=18)

    def _build_controls(self) -> None:
        bar = tk.Frame(self.root, bg=BG)
        bar.pack(fill="x", padx=14, pady=10)

        self.play_btn = tk.Button(
            bar, text="Play", width=8, command=self._toggle_play,
        )
        self.play_btn.pack(side="left", padx=(0, 6))

        tk.Button(bar, text="Step", width=8, command=self._step).pack(
            side="left", padx=6,
        )

        tk.Label(bar, text="speed", bg=BG, fg=DIM,
                 font=("TkFixedFont", 10)).pack(side="left", padx=(20, 4))

        self.speed = tk.Scale(
            bar, from_=1200, to=120, orient="horizontal", length=170,
            showvalue=False, bg=BG, fg=FG, highlightthickness=0,
            troughcolor="#2c2c36", command=self._set_speed,
        )
        self.speed.set(self.delay_ms)
        self.speed.pack(side="left")

        self.status = tk.Label(
            bar, text="", bg=BG, fg=DIM, font=("TkFixedFont", 11),
            anchor="w",
        )
        self.status.pack(side="left", padx=18, fill="x", expand=True)

    def _compute_scale(self) -> None:
        xs = [z.x for z in self.graph.zones.values()]
        ys = [z.y for z in self.graph.zones.values()]
        self.min_x, self.max_x = min(xs), max(xs)
        self.min_y, self.max_y = min(ys), max(ys)

        span_x = max(self.max_x - self.min_x, 1)
        span_y = max(self.max_y - self.min_y, 1)

        self.scale = min(
            (self.WIDTH - 2 * self.MARGIN) / span_x,
            (self.HEIGHT - 2 * self.MARGIN) / span_y,
        )

    def _pixel(self, name: str) -> tuple[float, float]:
        zone = self.graph.zones[name]
        px = self.MARGIN + (zone.x - self.min_x) * self.scale
        py = self.MARGIN + (zone.y - self.min_y) * self.scale
        return px, py

    def _zone_fill(self, name: str) -> str:
        zone = self.graph.zones[name]
        color = getattr(zone, "color", None)
        if color and color.lower() in NAMED_COLORS:
            return NAMED_COLORS[color.lower()]
        return TYPE_COLORS.get(zone.zone_type, "#e8e8e2")

    def _draw_static(self) -> None:
        drawn: set[tuple[str, str]] = set()
        for a, neighbours in self.graph.adjacency.items():
            for b, conn in neighbours.items():
                key = (min(a, b), max(a, b))
                if key in drawn:
                    continue
                drawn.add(key)

                ax, ay = self._pixel(a)
                bx, by = self._pixel(b)
                cap = getattr(conn, "max_link_capacity", 1)
                self.canvas.create_line(
                    ax, ay, bx, by, fill=EDGE, width=1 + min(cap, 4),
                )
                if cap > 1:
                    self.canvas.create_text(
                        (ax + bx) / 2, (ay + by) / 2 - 10, text=f"×{cap}",
                        fill=DIM, font=("TkFixedFont", 9),
                    )

        r = self.NODE_R
        for name, zone in self.graph.zones.items():
            px, py = self._pixel(name)
            fill = self._zone_fill(name)

            outline, width = "#3a3a44", 2
            if name == self.sim.start:
                outline, width = "#7CFFB2", 4
            elif name == self.sim.end:
                outline, width = "#FFD166", 4

            self.canvas.create_oval(
                px - r, py - r, px + r, py + r,
                fill=fill, outline=outline, width=width,
            )
            self.canvas.create_text(
                px, py, text=name, fill="#1a1a1a",
                font=("TkFixedFont", 8, "bold"), width=2 * r - 4,
            )

            note = zone.zone_type[:4]
            cap = getattr(zone, "max_drones", 1)
            if cap > 1:
                note += f" ×{cap}"
            self.canvas.create_text(
                px, py + r + 11, text=note, fill=DIM,
                font=("TkFixedFont", 8),
            )

    def _draw_drones(self) -> None:
        self.canvas.delete("drone")

        # group drones by where they are drawn
        at_zone: dict[str, list[int]] = {}
        on_link: dict[tuple[str, str], list[int]] = {}

        for drone_id, zone_name in self.sim.positions.items():
            if drone_id in self.sim.transit:
                origin, dest = self.sim.transit[drone_id]
                on_link.setdefault((origin, dest), []).append(drone_id)
            else:
                at_zone.setdefault(zone_name, []).append(drone_id)

        for zone_name, ids in at_zone.items():
            cx, cy = self._pixel(zone_name)
            self._place_ring(ids, cx, cy, self.NODE_R + 15)

        for (origin, dest), ids in on_link.items():
            ax, ay = self._pixel(origin)
            bx, by = self._pixel(dest)
            mx, my = (ax + bx) / 2, (ay + by) / 2
            self._place_ring(ids, mx, my, 14, in_flight=True)

    def _place_ring(self, ids: list[int], cx: float, cy: float,
                    radius: float, in_flight: bool = False) -> None:
        """Arrange drone markers around a point so they never overlap."""
        import math

        n = len(ids)
        for i, drone_id in enumerate(sorted(ids)):
            if n == 1:
                dx = dy = 0.0
            else:
                angle = 2 * math.pi * i / n
                dx = radius * math.cos(angle)
                dy = radius * math.sin(angle)

            x, y = cx + dx, cy + dy
            colour = DRONE_PALETTE[(drone_id - 1) % len(DRONE_PALETTE)]
            r = 9

            self.canvas.create_oval(
                x - r, y - r, x + r, y + r,
                fill=colour, outline="#ffffff" if in_flight else "#12121a",
                width=2 if in_flight else 1, tags="drone",
            )
            self.canvas.create_text(
                x, y, text=str(drone_id), fill="#ffffff",
                font=("TkFixedFont", 8, "bold"), tags="drone",
            )

    # ------------------------------------------------------------------
    # driving the simulation
    # ------------------------------------------------------------------

    def _delivered_count(self) -> int:
        return sum(
            1 for drone_id, zone in self.sim.positions.items()
            if zone == self.sim.end and drone_id not in self.sim.transit
        )

    def _update_status(self, message: str) -> None:
        self.status.config(text=message)
        total = len(self.sim.positions)
        self.count_label.config(
            text=f"delivered {self._delivered_count()}/{total}"
            f"   in flight {len(self.sim.transit)}"
        )

    def _step(self) -> None:
        if self.finished:
            return
        if self.sim.all_delivered:
            self._finish()
            return

        try:
            line = self.sim.run_one_turn()
        except Exception as err:                     # noqa: BLE001
            self.playing = False
            self.play_btn.config(text="Play")
            self._update_status(f"error: {err}")
            self.finished = True
            return

        self.sim.turns_count += 1
        self.sim.turns_line.append(line)

        self.turn_label.config(text=f"turn {self.sim.turns_count}")
        self._draw_drones()
        self._update_status(line if line else "(nobody moved)")

        if self.sim.all_delivered:
            self._finish()

    def _finish(self) -> None:
        self.finished = True
        self.playing = False
        self.play_btn.config(text="Play", state="disabled")
        self._update_status(
            f"all drones delivered — {self.sim.turns_count} turns"
        )

    def _tick(self) -> None:
        if not self.playing or self.finished:
            return
        self._step()
        if self.playing and not self.finished:
            self.root.after(self.delay_ms, self._tick)

    def _toggle_play(self) -> None:
        if self.finished:
            return
        self.playing = not self.playing
        self.play_btn.config(text="Pause" if self.playing else "Play")
        if self.playing:
            self._tick()

    def _set_speed(self, value: str) -> None:
        self.delay_ms = int(value)

    def show(self) -> None:
        self.root.mainloop()
