"""The shape of the home page route, in pixels of public/images/trails-background.png."""
import math

WIDTH, HEIGHT = 1217, 621

# The original line. Extensions made in the admin are added after its end.
BASE_PATH = [
    [250, 510], [233, 468], [250, 465], [368, 472], [398, 428], [430, 413],
    [466, 422], [472, 452], [490, 455], [502, 430], [535, 426], [538, 408],
    [495, 375], [491, 352], [505, 338], [553, 362], [590, 332], [598, 288],
    [622, 272], [678, 262], [694, 283], [710, 298], [718, 326], [740, 342],
    [724, 368], [735, 385], [765, 377], [783, 345], [774, 325], [797, 321],
    [798, 343], [828, 332], [826, 303], [838, 287], [875, 268], [897, 266],
    [912, 287], [933, 293], [952, 284], [960, 260], [975, 253], [990, 264],
    [975, 284], [990, 322], [1008, 314], [997, 301], [1013, 298], [1030, 315],
    [1046, 287],
]


def project(x, y, path):
    """The point on the path closest to (x, y), as (x, y, distance travelled to get there)."""
    best, travelled = None, 0.0
    for (ax, ay), (bx, by) in zip(path, path[1:]):
        dx, dy = bx - ax, by - ay
        length = math.hypot(dx, dy)
        part = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / length**2)) if length else 0.0
        px, py = ax + dx * part, ay + dy * part
        distance = math.hypot(px - x, py - y)
        if best is None or distance < best[0]:
            best = (distance, px, py, travelled + part * length)
        travelled += length
    return best[1], best[2], best[3]
