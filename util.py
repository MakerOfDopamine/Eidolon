import random

def formatTime(t):
    if t < 0:
        raise ValueError("Invalid time format")
    if t < 60:
        return f"{round(t, 2)}s"
    if t < 60 * 60:
        return f"{round(t // 60)}m {round(t % 60, 2)}s"
    if t < 60 * 60 * 24:
        return f"{round(t // 3600)}h {round((t // 60) % 60)}m {round(t % 60, 2)}s"
    if t < 60 * 60 * 24 * 365:
        return f"{round((t // 86400))} day{"s" if (t // 86400 > 1) else ""} {round((t // 3600) % 60)}h {round((t // 60) % 60)}m {round(t % 60, 2)}s"
    return f"{round((t // 31536000))} year{"s" if (t // 31536000 > 1) else ""} {round((t // 86400) % 365)} day{"s" if ((t // 86400) % 365 > 1) else ""} {round((t // 3600) % 60)}h {round((t // 60) % 60)}m {round(t % 60, 2)}s"

def _random(lo: float, hi: float) -> float:
    return random.random() * (hi - lo) + lo

def _chance(ch: float): return random.random() < ch