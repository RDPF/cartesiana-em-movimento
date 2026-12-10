class CartesianEngine:
    def __init__(self, year="6º ano"):
        self.set_year(year)

    def set_year(self, year):
        if year not in ("6º ano", "7º ano"):
            raise ValueError("ano inválido")
        self.year = year
        self.lo, self.hi = (0, 10) if year == "6º ano" else (-10, 10)

    @property
    def labels_x(self):
        return list(range(self.lo, self.hi + 1))

    @property
    def labels_y(self):
        return list(range(self.lo, self.hi + 1))

    def clamp(self, x, y):
        return (max(self.lo, min(self.hi, int(x))), max(self.lo, min(self.hi, int(y))))

    def valid(self, value):
        if value is None:
            return False
        x, y = value
        return self.lo <= x <= self.hi and self.lo <= y <= self.hi

    def quadrant(self, value):
        x, y = value
        if x == 0 and y == 0:
            return "origem"
        if x == 0:
            return "eixo y"
        if y == 0:
            return "eixo x"
        if x > 0 and y > 0:
            return "I"
        if x < 0 < y:
            return "II"
        if x < 0 and y < 0:
            return "III"
        return "IV"

    @staticmethod
    def point_in_rect(px, py, rect, margin=0):
        x0, y0, x1, y1 = rect
        return x0 - margin <= px <= x1 + margin and y0 - margin <= py <= y1 + margin

    def norm_to_coord(self, u, v):
        n = self.hi - self.lo
        u = max(0.0, min(1.0, u))
        v = max(0.0, min(1.0, v))
        return (round(self.lo + u * n), round(self.hi - v * n))

    def coord_to_px(self, x, y, rect):
        x0, y0, x1, y1 = rect
        n = self.hi - self.lo
        return (x0 + (x - self.lo) / n * (x1 - x0), y1 - (y - self.lo) / n * (y1 - y0))

    def px_to_coord(self, px, py, rect, strict=False):
        if strict and not self.point_in_rect(px, py, rect):
            return None
        x0, y0, x1, y1 = rect
        u = (px - x0) / max(1, x1 - x0)
        v = (py - y0) / max(1, y1 - y0)
        return self.norm_to_coord(u, v)
