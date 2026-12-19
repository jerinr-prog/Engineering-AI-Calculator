import ast
import math
import operator
from sympy import (Symbol, Eq, diff, integrate as sym_integrate, solve,
    sin, cos, tan, asin, acos, atan, sqrt, log, exp, pi, E)

_ALLOWED_FUNCS = {"sin": math.sin, "cos": math.cos, "tan": math.tan,
    "asin": math.asin, "acos": math.acos, "atan": math.atan, "sqrt": math.sqrt,
    "log": math.log, "log10": math.log10, "exp": math.exp, "abs": abs,
    "floor": math.floor, "ceil": math.ceil, "factorial": math.factorial}
_ALLOWED_CONSTS = {"pi": math.pi, "e": math.e}
_BINOPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod}
_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def _safe_eval(node):
    if isinstance(node, ast.Expression): return _safe_eval(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)): return node.value
    if isinstance(node, ast.Name):
        if node.id in _ALLOWED_CONSTS: return _ALLOWED_CONSTS[node.id]
        raise ValueError("Unknown name: " + node.id)
    if isinstance(node, ast.BinOp) and type(node.op) in _BINOPS:
        return _BINOPS[type(node.op)](_safe_eval(node.left), _safe_eval(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY:
        return _UNARY[type(node.op)](_safe_eval(node.operand))
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        fn = _ALLOWED_FUNCS.get(node.func.id)
        if fn is None or node.keywords: raise ValueError("Function not allowed")
        return fn(*[_safe_eval(arg) for arg in node.args])
    raise ValueError("Unsupported expression")


def calculate(expression):
    expression = expression.replace("^", "**")
    value = _safe_eval(ast.parse(expression, mode="eval"))
    return ("[b]Calculation[/b]\\n" f"Expression: {expression}\\n\\n"
        "[b]Result[/b]\\n" f"{value}\\n\\n"
        "[i]Supported: +, -, ×, ÷, powers, sin, cos, tan, log, sqrt, exp, pi, e.[/i]")


def _symbolic(expression, variable):
    if not variable.isidentifier(): raise ValueError("Variable must be a valid symbol, such as x or t")
    expression = expression.replace("^", "**"); x = Symbol(variable)
    functions = {"sin": sin, "cos": cos, "tan": tan, "asin": asin, "acos": acos,
        "atan": atan, "sqrt": sqrt, "log": log, "exp": exp}
    binary = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.Pow: operator.pow}
    unary = {ast.UAdd: operator.pos, ast.USub: operator.neg}
    def convert(node):
        if isinstance(node, ast.Expression): return convert(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)): return node.value
        if isinstance(node, ast.Name):
            if node.id == variable: return x
            if node.id == "pi": return pi
            if node.id == "E": return E
            raise ValueError("Unknown symbol: " + node.id)
        if isinstance(node, ast.BinOp) and type(node.op) in binary:
            return binary[type(node.op)](convert(node.left), convert(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in unary:
            return unary[type(node.op)](convert(node.operand))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            fn = functions.get(node.func.id)
            if fn is None or node.keywords: raise ValueError("Function not allowed")
            return fn(*[convert(arg) for arg in node.args])
        raise ValueError("Unsupported symbolic expression")
    return x, convert(ast.parse(expression, mode="eval"))


def differentiate(expression, variable="x"):
    x, value = _symbolic(expression, variable); answer = diff(value, x)
    return (f"[b]Differentiation[/b]\\nGiven: f({variable}) = {value}\\n"
        f"Rule: d/d{variable} [f({variable})]\\n\\n[b]Working[/b]\\n"
        f"Differentiate each term with respect to {variable}.\\n\\n[b]Answer[/b]\\nf'({variable}) = {answer}")


def integrate(expression, variable="x"):
    x, value = _symbolic(expression, variable); answer = sym_integrate(value, x)
    return (f"[b]Integration[/b]\\nGiven: ∫ ({value}) d{variable}\\n\\n"
        f"[b]Working[/b]\\nApply standard integration rules.\\n\\n[b]Answer[/b]\\n{answer} + C")


def solve_equation(expression, variable="x"):
    x, value = _symbolic(expression, variable); answers = solve(Eq(value, 0), x)
    return (f"[b]Equation solving[/b]\\nEquation: {value} = 0\\nUnknown: {variable}\\n\\n"
        f"[b]Solution[/b]\\n{answers}")


def electrical(raw):
    values = {}
    for item in raw.split(","):
        if "=" not in item: raise ValueError("Use comma-separated inputs such as V=12, I=2")
        key, val = item.split("=", 1); key = key.strip().upper()
        if key not in {"V", "I", "R", "P"}: raise ValueError("Allowed symbols: V, I, R, P")
        values[key] = float(val.strip())
    lines = ["[b]Electrical analysis[/b]", "Given: " +
        ", ".join(f"{k} = {v:g}" for k, v in values.items()), ""]
    if "V" in values and "I" in values:
        v, i = values["V"], values["I"]
        lines += ["[b]Ohm's law[/b]", "V = I × R",
            f"R = V / I = {v:g} / {i:g} = {v/i:g} Ω" if i else "R is undefined when I = 0",
            f"P = V × I = {v*i:g} W", ""]
    elif "I" in values and "R" in values:
        i, r = values["I"], values["R"]
        lines += ["[b]Ohm's law[/b]", f"V = I × R = {i:g} × {r:g} = {i*r:g} V",
            f"P = I²R = {i*i*r:g} W", ""]
    elif "V" in values and "R" in values:
        v, r = values["V"], values["R"]
        lines += ["[b]Ohm's law[/b]", f"I = V / R = {v:g} / {r:g} = {v/r:g} A" if r else "I is undefined when R = 0",
            f"P = V²/R = {v*v/r:g} W" if r else "P is undefined when R = 0", ""]
    elif "P" in values and "V" in values:
        p, v = values["P"], values["V"]
        lines += ["[b]Power relation[/b]", f"I = P / V = {p/v:g} A" if v else "I is undefined when V = 0",
            f"R = V²/P = {v*v/p:g} Ω" if p else "R is undefined when P = 0", ""]
    else: lines += ["Enter at least one supported pair: V and I, I and R, V and R, or P and V."]
    lines.append("[i]Assumes ideal DC values. AC power factor and RMS/phasor analysis are not included in this first version.[/i]")
    return "\\n".join(lines)
