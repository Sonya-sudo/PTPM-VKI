class Converter:
    @staticmethod
    def convert(x: float) -> int:
        if x >= 100.7:
            return 1000
        elif 0 < x < 100.7:
            return int(x)
        elif x == 0.0:
            raise ValueError("Значение не может быть равно 0.0")
        elif -30.4 <= x < 0:
            return int(x) - 5
        else:  # x <= -30.5
            return -2000