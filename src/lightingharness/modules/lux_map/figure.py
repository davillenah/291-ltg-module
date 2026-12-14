"""Drawing of the lux map: one false-colour map per room, in the style of lighting software. Only writes images.

The colour of a point is its lux as a fraction of the level the room requires, so that the same scale reads the same in
every room; the thick contour is the required level itself. The scale and the lines come from the inputs.
"""
import matplotlib

matplotlib.use("Agg")
from matplotlib import colors, pyplot  # noqa: E402

from lightingharness.modules.lux_map.presenter import figure_name  # noqa: E402

DPI = 110
WIDTH_IN = 6.0
MIN_HEIGHT_IN = 2.5


def _colormap(scale):
    top = scale[-1][0]
    return colors.LinearSegmentedColormap.from_list("luxmap", [(ratio / top, colour) for ratio, colour in scale]), top


def _grid(result):
    nx, ny = result.shape
    maintenance, target = result.room["maintenance"], result.room["target_lux"]
    return [[result.cells[j * nx + i] * maintenance / target for i in range(nx)] for j in range(ny)]


def draw(result, directory, look):
    """Write the map of one computed room into ``directory`` and return its path."""
    room = result.room
    nx, ny = result.shape
    cmap, top = _colormap(look.colour_scale)
    figure, axes = pyplot.subplots(figsize=(WIDTH_IN, max(MIN_HEIGHT_IN, WIDTH_IN * room["width_m"] / room["length_m"])))
    extent = (0, room["length_m"], 0, room["width_m"])
    image = axes.imshow(_grid(result), origin="lower", extent=extent, cmap=cmap, vmin=0, vmax=top, interpolation="bilinear")
    xs = [(i + 0.5) * room["length_m"] / nx for i in range(nx)]
    ys = [(j + 0.5) * room["width_m"] / ny for j in range(ny)]
    for ratio, colour, weight in look.contours:
        if min(map(min, _grid(result))) < ratio < max(map(max, _grid(result))):
            axes.contour(xs, ys, _grid(result), levels=[ratio], colors=colour, linewidths=weight)
    axes.scatter([p["x_m"] for p in room["positions"]], [p["y_m"] for p in room["positions"]], c="white", marker="x")
    axes.set_xlabel("x (m)")
    axes.set_ylabel("y (m)")
    axes.set_title(room["id"])
    bar = figure.colorbar(image, ax=axes, ticks=list(look.ticks))
    bar.ax.set_yticklabels([f"{t * room['target_lux']:g}" for t in look.ticks])
    path = directory / figure_name(room["id"])
    figure.savefig(path, dpi=DPI, bbox_inches="tight")
    pyplot.close(figure)
    return path
