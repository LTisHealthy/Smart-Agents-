

# --- Single-Variable Functions (One input: x) ---

def func_1(x):
    """Level: Easy"""
    return x + 10

def func_2(x):
    """Level: Medium"""
    return (x**2) + 5

def func_3(x):
    """Level: Hard"""
    try:
        return math.sin(x)*10 #factorial could be used
    except ValueError:
        return 0

# --- Two-Variable Functions (Two inputs: x, y) ---

def func_4(x, y):
    """Level: Easy"""
    return x * y

def func_5(x, y):
    """Level: Medium"""
    return (x + y) * 2

def func_6(x, y):
    """Level: Hard"""
    return x**y+2
