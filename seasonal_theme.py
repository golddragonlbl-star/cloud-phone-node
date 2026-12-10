from datetime import datetime, timezone, timedelta

def get_current_theme():
    now = datetime.now(timezone(timedelta(hours=7)))
    m, d = now.month, now.day

    if (m == 2 and 10 <= d <= 15):
        return {"main": "💘", "bullet": "💖", "b1": "💌", "b2": "🌹", "color": 0xec4899}
    if (m == 12 and 15 <= d <= 26):
        return {"main": "🎄", "bullet": "❄️", "b1": "🎁", "b2": "🎅", "color": 0xef4444}
    if (m == 12 and d >= 27) or m in (1, 2):
        return {"main": "🧧", "bullet": "🌸", "b1": "🏮", "b2": "🧨", "color": 0xf59e0b}
    if (m == 4 and d >= 25) or (m == 5 and d <= 5) or (m == 8 and d >= 28) or (m == 9 and d <= 5):
        return {"main": "🇻🇳", "bullet": "⭐", "b1": "🎖️", "b2": "🔥", "color": 0xdc2626}
    if (m == 9 and d >= 15) or (m == 10 and d <= 5):
        return {"main": "🏮", "bullet": "🌕", "b1": "🥮", "b2": "🐇", "color": 0xfbbf24}
    if (m == 10 and d >= 20) or (m == 11 and d <= 2):
        return {"main": "🎃", "bullet": "🦇", "b1": "👻", "b2": "🕸️", "color": 0xf97316}
    if m in (3, 4):
        return {"main": "🌸", "bullet": "🌿", "b1": "🌱", "b2": "✨", "color": 0x10b981}
    if m in (5, 6, 7):
        return {"main": "☀️", "bullet": "🌊", "b1": "🏝️", "b2": "⚡", "color": 0x0ea5e9}
    if m in (8, 9):
        return {"main": "🍁", "bullet": "🍂", "b1": "🦊", "b2": "✨", "color": 0xd97706}
    return {"main": "❄️", "bullet": "💠", "b1": "🧊", "b2": "⚡", "color": 0x38bdf8}
