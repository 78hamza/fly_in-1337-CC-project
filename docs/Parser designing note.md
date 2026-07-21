
---


## Parser — Design Note v2 (corrected)

### What we extract (needs)

- `nb_drones: int` — from first line
- Zones: name, x, y + metadata → color (default `None`), zone_type (default `normal`), max_drones (default `1`)
- Which zone is start, which is end
- Connections: zone_a, zone_b + metadata → max_link_capacity (default `1`)

### Rules — accept/reject (each rule = one test map)

| #   | Rule                                                                                                                 | Test file                                          |
| --- | -------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------- |
| R1  | First line must be `nb_drones: <positive_integer>` (exact prefix — **nb_**, not n_)                                  | `err_bad_first_line.map`                           |
| R2  | Any number of drones must be handled (no cap)                                                                        | covered by valid maps                              |
| R3  | Exactly one `start_hub:` and exactly one `end_hub:`                                                                  | `err_two_starts.map`, `err_no_end.map`             |
| R4  | Zone names unique                                                                                                    | `err_dup_zone.map`                                 |
| R5  | Coordinates: valid integers                                                                                          | `err_bad_coords.map`                               |
| R6  | Names: no dashes, no spaces (any other valid chars ok)                                                               | `err_dash_in_name.map`                             |
| R7  | Connections only between already-defined zones                                                                       | `err_unknown_zone_conn.map`                        |
| R8  | Duplicate connections forbidden; `a-b` == `b-a`                                                                      | `err_dup_connection.map`                           |
| R9  | Metadata blocks syntactically valid, tags any order                                                                  | `err_bad_metadata.map`, `valid_metadata_order.map` |
| R10 | zone_type ∈ {normal, blocked, restricted, priority}; else error                                                      | `err_bad_zone_type.map`                            |
| R11 | Capacities (max_drones, max_link_capacity): positive integers                                                        | `err_zero_capacity.map`                            |
| R12 | **max_drones on start_hub/end_hub: silently ignored — NOT an error**                                                 | `valid_capacity_on_start.map`                      |
| R13 | Comments: `#` starts a comment → ignored                                                                             | `valid_with_comments.map`                          |
| R14 | **Decision: blank lines are ignored** (subject silent; documented choice — lenient reading matches comment handling) | `valid_with_blanks.map`                            |
| R15 | Any other malformed line → error with **line number + cause**                                                        | `err_garbage_line.map`                             |

### Decisions (locked)

- **D1: Parser returns data, not a Graph.** Output is a `ParsedMap` container (nb_drones, start, end, zones, connections). Graph construction happens outside — Parser stays pure input→data. (Matches the note's own wording: "extract them for the Graph class to create zones later.")
- **D2: `ParsingError(Exception)`** with constructor `(line_no: int, reason: str)`, self-formatting to `"line {n}: {reason}"`. All raise sites use it; one format, one place.
- **D3: line numbers are original file line numbers** (counted before comment/blank stripping), so errors point where the user looks.
- **D4: method split = per-line parse + global validate.** Parse methods (`_parse_nb_drones`, `_parse_hub_line`, `_parse_metadata`, `_parse_connection`) handle what one line can know, raise locally. Validate pass handles relationships (R3, R4, R7, R8) that need the whole file.

### Build order

1. Read file (context manager), walk lines keeping original numbers; skip comments/blanks (R13, R14)
2. `nb_drones` (R1)
3. Hub lines without metadata (name, coords → R5, R6)
4. Metadata bracket helper (R9, R10, R11 local part)
5. Connection lines (dash-split — safe _because_ R6 bans dashes in names)
6. Global validation pass (R3, R4, R7, R8, R12)
7. Error message polish — every raise: line + cause (R15, D2, D3)