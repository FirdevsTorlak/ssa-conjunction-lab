import json
import math
from dataclasses import dataclass
from typing import Dict, Any, List, Tuple

import numpy as np


@dataclass
class OrbitalObject:
    name: str
    a_km: float
    e: float
    inc_deg: float
    raan_deg: float
    argp_deg: float
    ta_deg: float


def parse_scenario(scenario_json: str) -> Tuple[Dict[str, Any], List[OrbitalObject]]:
    data = json.loads(scenario_json)
    duration_hours = float(data.get("duration_hours", 12.0))
    step_seconds = float(data.get("step_seconds", 60.0))
    miss_distance_km = float(data.get("miss_distance_km", 10.0))

    objects = []
    for obj in data.get("objects", []):
        objects.append(
            OrbitalObject(
                name=str(obj["name"]),
                a_km=float(obj["a_km"]),
                e=float(obj.get("e", 0.0)),
                inc_deg=float(obj["inc_deg"]),
                raan_deg=float(obj.get("raan_deg", 0.0)),
                argp_deg=float(obj.get("argp_deg", 0.0)),
                ta_deg=float(obj.get("ta_deg", 0.0)),
            )
        )

    scenario_cfg = {
        "duration_hours": duration_hours,
        "step_seconds": step_seconds,
        "miss_distance_km": miss_distance_km,
    }
    return scenario_cfg, objects


def oe_to_eci(obj: OrbitalObject) -> np.ndarray:
    # Very simplified conversion: place object on a tilted ring around Earth.
    inc = math.radians(obj.inc_deg)
    raan = math.radians(obj.raan_deg)
    ta = math.radians(obj.ta_deg)

    # Radius ~ semi-major axis for near-circular orbits
    r = obj.a_km * (1 - obj.e ** 2)

    x_orb = r * math.cos(ta)
    y_orb = r * math.sin(ta)
    z_orb = 0.0

    # Rotate around x-axis for inclination
    x1 = x_orb
    y1 = y_orb * math.cos(inc)
    z1 = y_orb * math.sin(inc)

    # Rotate around z-axis for RAAN
    cos_O = math.cos(raan)
    sin_O = math.sin(raan)
    x = cos_O * x1 - sin_O * y1
    y = sin_O * x1 + cos_O * y1
    z = z1

    return np.array([x, y, z], dtype=float)


def propagate_position(r0: np.ndarray, angular_rate: float, t: float) -> np.ndarray:
    # Rotate position vector around z-axis with constant angular speed.
    angle = angular_rate * t
    cos_a = math.cos(angle)
    sin_a = math.sin(angle)
    x, y, z = r0
    x_new = cos_a * x - sin_a * y
    y_new = sin_a * x + cos_a * y
    return np.array([x_new, y_new, z], dtype=float)


def run_conjunction_analysis(scenario_json: str) -> List[Dict[str, Any]]:
    scenario_cfg, objects = parse_scenario(scenario_json)
    duration_s = scenario_cfg["duration_hours"] * 3600.0
    step_s = scenario_cfg["step_seconds"]
    threshold = scenario_cfg["miss_distance_km"]

    times = np.arange(0.0, duration_s + step_s, step_s)
    n_times = len(times)
    n_objs = len(objects)

    # Initial positions and simple angular rates
    r0_list = []
    omega_list = []
    for obj in objects:
        r0 = oe_to_eci(obj)
        r0_list.append(r0)
        r_mag = float(np.linalg.norm(r0))
        if r_mag == 0:
            omega = 0.0
        else:
            # rough orbital period ~ 2*pi*sqrt(a^3/mu), approximate mu to get ~90min at 400km
            # For this toy model we simply use a constant angular rate depending on radius.
            omega = math.sqrt(398600.0 / (r_mag ** 3))
        omega_list.append(omega)

    events: Dict[Tuple[int, int], Dict[str, Any]] = {}

    for i in range(n_objs):
        for j in range(i + 1, n_objs):
            min_d = None
            tca = None
            for t in times:
                ri = propagate_position(r0_list[i], omega_list[i], float(t))
                rj = propagate_position(r0_list[j], omega_list[j], float(t))
                d = float(np.linalg.norm(ri - rj))
                if min_d is None or d < min_d:
                    min_d = d
                    tca = float(t)

            if min_d is not None and min_d <= threshold:
                # Simple risk based on miss distance
                d = min_d
                if d <= 1.0:
                    score = 1.0
                elif d <= 5.0:
                    score = 0.7
                elif d <= 10.0:
                    score = 0.4
                else:
                    score = 0.1

                if score >= 0.8:
                    level = "HIGH"
                elif score >= 0.5:
                    level = "MEDIUM"
                else:
                    level = "LOW"

                events[(i, j)] = {
                    "obj1": objects[i].name,
                    "obj2": objects[j].name,
                    "tca_seconds": tca or 0.0,
                    "miss_distance_km": d,
                    "risk_score": score,
                    "risk_level": level,
                }

    return list(events.values())
