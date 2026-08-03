"""
map_viewer.py
-------------
Standalone visual viewer for Fly-in map files.

Reads a map file and draws the zone network on a tkinter canvas:
zones placed at their x/y coordinates, connections drawn as lines,
zone types shown by shape/border, capacities and colors labelled.

Usage:
    python map_viewer.py <map_file>

This is a DEV TOOL, separate from the project itself. It does no
pathfinding and no simulation — it only shows what the map looks like.
"""

import sys
import tkinter as tk


# ----------------------------------------------------------------------
# Minimal, forgiving parser (dev tool: reads maps, does not validate them)
# ----------------------------------------------------------------------

class MapData:
    """Holds everything read from a map file."""

    def __init__(self) -> None:
        self.nb_drones = 0
        self.start = ""
        self.end = ""
        # name -> dict(x, y, zone_type, color, max_drones)
        self.zones: dict[str, dict] = {}
        # list of (a, b, max_link_capacity)
        self.connections: list[tuple[str, str, int]] = []


def parse_metadata(text: str) -> dict[str, str]:
    """Turn '[zone=priority color=blue max_drones=2]' into a dict."""
    text = text.strip()
    if not text.startswith("[") or not text.endswith("]"):
        return {}
    inner = text[1:-1]
    out: dict[str, str] = {}
    for token in inner.split():
        if "=" in token:
            key, _, value = token.partition("=")
            out[key] = value
    return out


def read_map(path: str) -> MapData:
    """Read a map file into a MapData object."""
    data = MapData()
    with open(path, "r") as handle:
        for raw in handle:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue

            # split off the optional [ ... ] block
            meta_text = ""
            if "[" in line:
                bracket = line.index("[")
                meta_text = line[bracket:]
                line = line[:bracket].strip()

            meta = parse_metadata(meta_text)
            parts = line.split()

            if parts[0] == "nb_drones:":
                data.nb_drones = int(parts[1])

            elif parts[0] in ("start_hub:", "hub:", "end_hub:"):
                name = parts[1]
                data.zones[name] = {
                    "x": int(parts[2]),
                    "y": int(parts[3]),
                    "zone_type": meta.get("zone", "normal"),
                    "color": meta.get("color", "none"),
                    "max_drones": int(meta.get("max_drones", "1")),
                }
                if parts[0] == "start_hub:":
                    data.start = name
                elif parts[0] == "end_hub:":
                    data.end = name

            elif parts[0] == "connection:":
                a, _, b = parts[1].partition("-")
                cap = int(meta.get("max_link_capacity", "1"))
                data.connections.append((a, b, cap))

    return data


# ----------------------------------------------------------------------
# Drawing
# ----------------------------------------------------------------------

TYPE_FILL = {
    "normal": "#ffffff",
    "priority": "#bfe6f5",
    "restricted": "#f7c6c6",
    "blocked": "#9a9a9a",
}

TYPE_OUTLINE = {
    "normal": "#555555",
    "priority": "#1878a0",
    "restricted": "#b03030",
    "blocked": "#404040",
}


class MapViewer:
    """Draws a MapData onto a tkinter canvas."""

    RADIUS = 30
    MARGIN = 90

    def __init__(self, data: MapData, title: str) -> None:
        self.data = data
        self.root = tk.Tk()
        self.root.title(f"Fly-in map — {title}")

        header = (
            f"drones: {data.nb_drones}    "
            f"zones: {len(data.zones)}    "
            f"connections: {len(data.connections)}    "
            f"start: {data.start}    end: {data.end}"
        )
        tk.Label(
            self.root, text=header, font=("TkFixedFont", 11),
            pady=8, anchor="w", bg="#e8e8e2", fg="#111111",
        ).pack(fill="x")

        self.canvas = tk.Canvas(self.root, width=1000, height=650, bg="#f4f4ef")
        self.canvas.pack(fill="both", expand=True)

        self._compute_scale()
        self._draw_connections()
        self._draw_zones()
        self._draw_legend()

    def _compute_scale(self) -> None:
        """Map file coordinates -> canvas pixels."""
        xs = [z["x"] for z in self.data.zones.values()]
        ys = [z["y"] for z in self.data.zones.values()]
        self.min_x, self.max_x = min(xs), max(xs)
        self.min_y, self.max_y = min(ys), max(ys)

        span_x = max(self.max_x - self.min_x, 1)
        span_y = max(self.max_y - self.min_y, 1)

        usable_w = 1000 - 2 * self.MARGIN
        usable_h = 650 - 2 * self.MARGIN
        self.scale = min(usable_w / span_x, usable_h / span_y)

    def _to_pixel(self, x: int, y: int) -> tuple[float, float]:
        px = self.MARGIN + (x - self.min_x) * self.scale
        py = self.MARGIN + (y - self.min_y) * self.scale
        return px, py

    def _draw_connections(self) -> None:
        for a, b, cap in self.data.connections:
            if a not in self.data.zones or b not in self.data.zones:
                continue
            ax, ay = self._to_pixel(self.data.zones[a]["x"], self.data.zones[a]["y"])
            bx, by = self._to_pixel(self.data.zones[b]["x"], self.data.zones[b]["y"])

            width = 2 if cap == 1 else 4
            self.canvas.create_line(ax, ay, bx, by, fill="#888888", width=width)

            if cap != 1:
                mx, my = (ax + bx) / 2, (ay + by) / 2
                self.canvas.create_text(
                    mx, my - 12, text=f"cap {cap}",
                    font=("TkFixedFont", 9, "bold"), fill="#0d5b7d",
                )

    def _draw_zones(self) -> None:
        r = self.RADIUS
        for name, z in self.data.zones.items():
            px, py = self._to_pixel(z["x"], z["y"])
            ztype = z["zone_type"]

            fill = TYPE_FILL.get(ztype, "#ffffff")
            outline = TYPE_OUTLINE.get(ztype, "#555555")
            width = 2

            if name == self.data.start:
                fill, outline, width = "#c9edc9", "#2a7a2a", 4
            elif name == self.data.end:
                fill, outline, width = "#f6e2a8", "#a8801a", 4

            self.canvas.create_oval(
                px - r, py - r, px + r, py + r,
                fill=fill, outline=outline, width=width,
            )
            text_color = "#f0f0f0" if ztype == "blocked" else "#111111"
            self.canvas.create_text(
                px, py - 6, text=name, fill=text_color,
                font=("TkFixedFont", 9, "bold"), width=2 * r,
            )

            sub = ztype[:4]
            if z["max_drones"] > 1:
                sub += f" x{z['max_drones']}"
            self.canvas.create_text(
                px, py + 10, text=sub, font=("TkFixedFont", 8),
                fill=text_color,
            )

            if z["color"] != "none":
                self.canvas.create_text(
                    px, py + r + 12, text=z["color"],
                    font=("TkFixedFont", 8), fill="#333333",
                )

    def _draw_legend(self) -> None:
        items = [
            ("start", "#c9edc9", "#2a7a2a"),
            ("end", "#f6e2a8", "#a8801a"),
            ("normal", "#ffffff", "#555555"),
            ("priority", "#bfe6f5", "#1878a0"),
            ("restricted", "#f7c6c6", "#b03030"),
            ("blocked", "#9a9a9a", "#404040"),
        ]
        x, y = 20, 20
        for label, fill, outline in items:
            self.canvas.create_oval(
                x, y, x + 14, y + 14, fill=fill, outline=outline, width=2,
            )
            self.canvas.create_text(
                x + 22, y + 7, text=label, anchor="w",
                font=("TkFixedFont", 9), fill="#000000",
            )
            y += 20

    def show(self) -> None:
        self.root.mainloop()


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: python map_viewer.py <map_file>")
        return 1
    try:
        data = read_map(sys.argv[1])
    except (OSError, ValueError, IndexError) as err:
        print(f"could not read map: {err}")
        return 1

    if not data.zones:
        print("no zones found in that file")
        return 1

    MapViewer(data, sys.argv[1]).show()
    return 0


if __name__ == "__main__":
    sys.exit(main())