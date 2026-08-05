CLASS SimulationGUI:

    __init__(graph, sim, map_name):
        store graph, sim
        self.playing = False
        self.delay = 700                      # ms between turns

        create window (Tk), set title
        create header labels (turn number, delivered count)
        create Canvas (fixed width/height)
        create control frame with Play button and Step button

        compute_scale()                       # map coords -> pixels
        draw_static()                         # zones + connections, drawn once
        draw_drones()                         # the moving layer

    # ---------- coordinate mapping ----------

    compute_scale():
        collect all zone x values and all y values
        self.min_x, self.max_x = min, max of x
        self.min_y, self.max_y = min, max of y
        span_x = max_x - min_x  (at least 1, avoid divide by zero)
        span_y = max_y - min_y  (at least 1)
        usable_width  = canvas_width  - 2 * MARGIN
        usable_height = canvas_height - 2 * MARGIN
        self.scale = min(usable_width / span_x, usable_height / span_y)

    pixel(zone_name) -> (px, py):
        zone = graph.zones[zone_name]
        px = MARGIN + (zone.x - self.min_x) * self.scale
        py = MARGIN + (zone.y - self.min_y) * self.scale
        RETURN px, py

    # ---------- static layer ----------

    draw_static():
        # connections first so zones sit on top
        drawn = empty set
        FOR each zone_a, neighbours IN graph.adjacency:
            FOR each zone_b IN neighbours:
                key = sorted pair (a, b)
                IF key in drawn: CONTINUE       # bidirectional: draw once
                add key to drawn
                ax, ay = pixel(zone_a)
                bx, by = pixel(zone_b)
                canvas.create_line(ax, ay, bx, by, ...)

        FOR each zone_name IN graph.zones:
            px, py = pixel(zone_name)
            fill = colour_for(zone_name)
            canvas.create_oval(px-R, py-R, px+R, py+R, fill=fill, ...)
            canvas.create_text(px, py, text=zone_name, ...)

    colour_for(zone_name):
        zone = graph.zones[zone_name]
        IF zone.color is set AND it's in my COLOR_MAP:
            RETURN COLOR_MAP[zone.color]
        RETURN TYPE_COLOR_MAP[zone.zone_type]      # fallback

    # ---------- drone layer (redrawn every turn) ----------

    draw_drones():
        canvas.delete("drone")                     # wipe last turn's dots

        group drones by location:
            FOR each drone_id, zone_name IN sim.positions:
                IF drone_id IN sim.transit:
                    origin, dest = sim.transit[drone_id]
                    add drone to on_link[(origin, dest)]
                ELSE:
                    add drone to at_zone[zone_name]

        FOR each zone_name, drone_ids IN at_zone:
            cx, cy = pixel(zone_name)
            place_ring(drone_ids, cx, cy, R + 15)

        FOR each (origin, dest), drone_ids IN on_link:
            ax, ay = pixel(origin);  bx, by = pixel(dest)
            midpoint = ((ax+bx)/2, (ay+by)/2)
            place_ring(drone_ids, midpoint, small_radius, in_flight=True)

    place_ring(drone_ids, cx, cy, radius, in_flight):
        n = number of drones here
        FOR i, drone_id IN enumerate(sorted(drone_ids)):
            IF n == 1: offset = (0, 0)
            ELSE:
                angle = 2 * PI * i / n
                offset = (radius * cos(angle), radius * sin(angle))
            x, y = cx + offset_x, cy + offset_y
            colour = PALETTE[(drone_id - 1) % len(PALETTE)]
            canvas.create_oval(..., fill=colour, tags="drone")
            canvas.create_text(x, y, text=drone_id, tags="drone")

    # ---------- driving the simulation ----------

    step():
        IF sim.all_delivered: finish(); RETURN
        line = sim.run_one_turn()
        sim.turns_count += 1
        sim.turns_line.append(line)
        update turn label
        draw_drones()
        show line in status label
        IF sim.all_delivered: finish()

    tick():                                    # the animation heartbeat
        IF not self.playing: RETURN
        step()
        IF still playing and not finished:
            root.after(self.delay, self.tick)  # schedule myself again

    toggle_play():
        self.playing = not self.playing
        update button text ("Play" <-> "Pause")
        IF self.playing: tick()

    finish():
        self.playing = False
        disable Play button
        status = "all delivered in N turns"

    show():
        root.mainloop()