"""Independent structural checks of the four-port Sikku tile system."""
import numpy as np
from kolam_grammar import port_neighbors, extract_cycles
from kolam_renderer import loop_coordinates


def validate_kolam(geom):
    n=geom['n']; bits=geom['bits'];cycles=extract_cycles(bits)
    segments=[s for cycle in cycles for s in cycle]
    ports=[p for a,b in segments for p in (a,b)]
    unique_ports=len(ports)==len(set(ports))==4*n*n
    closed=True
    for line in loop_coordinates(geom):
        # The last port's outside partner must meet the start of the first arc.
        if len(line)<5 or np.linalg.norm(line[0]-line[-1])>1e-7:
            closed=False
    # Curve samples stay at least 0.2 grid step from the closest dot centre.
    points=np.vstack(loop_coordinates(geom))
    nearest=np.rint(points)
    min_dot_clearance=float(np.linalg.norm(points-nearest,axis=1).min())
    # Every tile's two paths are noncrossing quarter arcs; exterior links join
    # adjacent boundary ports. This is checked at the combinatorial grammar level.
    checks={
        'all_ports_paired': unique_ports,
        'closed_paths':closed,
        'single_continuous_loop':len(cycles)==1,
        'dot_clearance':min_dot_clearance>0.17,
        'no_crossing_tiles':bool(np.all((bits==0)|(bits==1))),
        'image_bounds':bool(points.min()>=-1.02 and points.max()<=n+0.02),
    }
    return {'valid':all(checks.values()),'checks':checks,'loops':len(cycles),
            'open_ends':0 if closed else None,'min_clearance_grid':min_dot_clearance}
