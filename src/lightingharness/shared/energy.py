"""Installed power and energy: kWh = kW x hours."""
WATTS_PER_KILOWATT = 1000.0
LUX_PER_HUNDRED = 100.0


def summarise(power_w_each, installed, area_m2, average_lux, hours_per_year=None):
    """Power, density and annual energy of the installed luminaires; ``None`` when the luminaire declares no power."""
    if power_w_each is None:
        return None
    power_w = installed * power_w_each
    density = power_w / area_m2
    return {"installed_power_w": power_w, "power_density_w_m2": density,
            "power_density_w_m2_per_100lx": density / (average_lux / LUX_PER_HUNDRED) if average_lux > 0 else None,
            "annual_energy_kwh": None if hours_per_year is None else power_w / WATTS_PER_KILOWATT * hours_per_year}
