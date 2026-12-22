import ast
import math
import operator

_ALLOWED_FUNCS = {
    "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "asin": math.asin, "acos": math.acos, "atan": math.atan,
    "sqrt": math.sqrt, "log": math.log, "log10": math.log10,
    "exp": math.exp, "abs": abs, "floor": math.floor,
    "ceil": math.ceil, "factorial": math.factorial,
}
_ALLOWED_CONSTS = {"pi": math.pi, "e": math.e}
_BINOPS = {
    ast.Add: operator.add, ast.Sub: operator.sub,
    ast.Mult: operator.mul, ast.Div: operator.truediv,
    ast.Pow: operator.pow, ast.Mod: operator.mod,
}
_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}
_MAX_AST_NODES = 160
_MAX_POWER = 1000
_MAX_FACTORIAL = 1000


def _validate_tree(tree):
    nodes = list(ast.walk(tree))
    if len(nodes) > _MAX_AST_NODES:
        raise ValueError("Expression is too long or complex")
    for node in nodes:
        if isinstance(node, ast.Constant):
            if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
                raise ValueError("Only real numeric constants are allowed")
            if isinstance(node.value, float) and not math.isfinite(node.value):
                raise ValueError("Number must be finite")
            if isinstance(node.value, int) and abs(node.value) > 10 ** 300:
                raise ValueError("Number is outside the supported numeric range")
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow):
            if (isinstance(node.right, ast.Constant)
                    and isinstance(node.right.value, (int, float))
                    and not isinstance(node.right.value, bool)
                    and abs(node.right.value) > _MAX_POWER):
                raise ValueError("Power is too large")


def _parse(expression):
    if not isinstance(expression, str) or not expression.strip():
        raise ValueError("Enter a mathematical expression")
    if len(expression) > 500:
        raise ValueError("Expression is too long (maximum 500 characters)")
    tree = ast.parse(expression.replace("^", "**"), mode="eval")
    _validate_tree(tree)
    return tree


def _check_result(value):
    if isinstance(value, int):
        if abs(value) > 10 ** 300:
            raise ValueError("Result is outside the supported numeric range")
    elif isinstance(value, float) and (not math.isfinite(value) or abs(value) > 1e300):
        raise ValueError("Result is outside the supported numeric range")
    return value


def _safe_eval(node, angle_unit="rad"):
    if isinstance(node, ast.Expression):
        return _safe_eval(node.body, angle_unit)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        # Apply the same numeric range guard to literal values as to computed
        # results; otherwise a long integer literal can bypass _check_result.
        return _check_result(node.value)
    if isinstance(node, ast.Name):
        if node.id in _ALLOWED_CONSTS:
            return _ALLOWED_CONSTS[node.id]
        raise ValueError("Unknown name: " + node.id)
    if isinstance(node, ast.BinOp) and type(node.op) in _BINOPS:
        left, right = _safe_eval(node.left, angle_unit), _safe_eval(node.right, angle_unit)
        if isinstance(node.op, ast.Pow) and abs(right) > _MAX_POWER:
            raise ValueError("Power is too large")
        value = _BINOPS[type(node.op)](left, right)
        if isinstance(value, complex):
            raise ValueError("Complex results are not supported in basic calculation")
        return _check_result(value)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY:
        return _check_result(_UNARY[type(node.op)](_safe_eval(node.operand, angle_unit)))
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        fn = _ALLOWED_FUNCS.get(node.func.id)
        if fn is None or node.keywords:
            raise ValueError("Function not allowed")
        args = [_safe_eval(arg, angle_unit) for arg in node.args]
        if node.func.id in {"sin", "cos", "tan"} and angle_unit == "deg":
            args = [math.radians(arg) for arg in args]
        if node.func.id in {"asin", "acos", "atan"} and angle_unit == "deg":
            return _check_result(math.degrees(fn(*args)))
        if node.func.id == "factorial" and (len(args) != 1 or not isinstance(args[0], int) or args[0] < 0 or args[0] > _MAX_FACTORIAL):
            raise ValueError("factorial accepts an integer from 0 to 1000")
        value = fn(*args)
        return _check_result(value)
    raise ValueError("Unsupported expression")


def calculate(expression, angle_unit="rad"):
    if angle_unit not in {"rad", "deg"}:
        raise ValueError("Angle unit must be rad or deg")
    tree = _parse(expression)
    value = _safe_eval(tree, angle_unit)
    return (
        "SCIENTIFIC CALCULATION\n"
        f"Expression: {expression.strip()}\n\n"
        f"RESULT\n{value}\n\n"
        f"Angle mode: {angle_unit.upper()}\n"
        "Supported: +, -, *, /, powers, modulo, sin, cos, tan, log, sqrt, exp, pi and e."
    )


def _symbolic(expression, variable):
    # Load SymPy only when a symbolic operation is requested. This keeps the
    # Android app launch independent from the optional symbolic runtime import.
    try:
        from sympy import (
            Symbol, Eq, diff, integrate as sym_integrate, solve,
            sin, cos, tan, asin, acos, atan, sqrt, log, exp, pi, E
        )
    except Exception as exc:
        raise ValueError(
            "Symbolic mathematics is unavailable on this device: " + str(exc)
        ) from exc
    if not isinstance(variable, str) or not variable.isidentifier() or len(variable) > 32:
        raise ValueError("Variable must be a valid symbol, such as x or t")
    tree = _parse(expression)
    x = Symbol(variable)
    functions = {
        "sin": sin, "cos": cos, "tan": tan, "asin": asin,
        "acos": acos, "atan": atan, "sqrt": sqrt, "log": log, "exp": exp,
    }
    binary = {
        ast.Add: operator.add, ast.Sub: operator.sub,
        ast.Mult: operator.mul, ast.Div: operator.truediv, ast.Pow: operator.pow,
    }
    unary = {ast.UAdd: operator.pos, ast.USub: operator.neg}

    def convert(node):
        if isinstance(node, ast.Expression):
            return convert(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return node.value
        if isinstance(node, ast.Name):
            if node.id == variable:
                return x
            if node.id == "pi":
                return pi
            if node.id == "E":
                return E
            raise ValueError("Unknown symbol: " + node.id)
        if isinstance(node, ast.BinOp) and type(node.op) in binary:
            return binary[type(node.op)](convert(node.left), convert(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in unary:
            return unary[type(node.op)](convert(node.operand))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            fn = functions.get(node.func.id)
            if fn is None or node.keywords:
                raise ValueError("Function not allowed")
            return fn(*[convert(arg) for arg in node.args])
        raise ValueError("Unsupported symbolic expression")

    return x, convert(tree), diff, sym_integrate, solve, Eq


def differentiate(expression, variable="x"):
    x, value, diff, _, _, _ = _symbolic(expression, variable)
    answer = diff(value, x)
    return (
        "DIFFERENTIATION\n"
        f"Given: f({variable}) = {value}\n"
        f"Working: differentiate with respect to {variable}.\n\n"
        f"ANSWER\nf'({variable}) = {answer}"
    )


def integrate(expression, variable="x"):
    x, value, _, sym_integrate, _, _ = _symbolic(expression, variable)
    answer = sym_integrate(value, x)
    return (
        "INTEGRATION\n"
        f"Given: integral of ({value}) d{variable}\n"
        "Working: apply standard integration rules.\n\n"
        f"ANSWER\n{answer} + C"
    )


def solve_equation(expression, variable="x"):
    x, value, _, _, solve, Eq = _symbolic(expression, variable)
    if value == 0:
        solution_text = "All real values are solutions."
    else:
        answers = solve(Eq(value, 0), x)
        solution_text = str(answers) if answers else "No solution found."
    return (
        "EQUATION SOLVER\n"
        f"Equation: {value} = 0\nUnknown: {variable}\n\n"
        f"SOLUTION\n{solution_text}"
    )


def electrical(raw):
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError("Enter comma-separated values such as V=12, I=2")
    if len(raw) > 300:
        raise ValueError("Electrical input is too long")
    values = {}
    for item in raw.split(","):
        if "=" not in item:
            raise ValueError("Use comma-separated inputs such as V=12, I=2")
        key, val = item.split("=", 1)
        key = key.strip().upper()
        if key not in {"V", "I", "R", "P"}:
            raise ValueError("Allowed symbols: V, I, R, P")
        if key in values:
            raise ValueError("Duplicate input: " + key)
        try:
            number = float(val.strip())
        except ValueError as exc:
            raise ValueError("Invalid numeric value for " + key) from exc
        if not math.isfinite(number):
            raise ValueError("Values must be finite numbers")
        values[key] = number

    if len(values) > 2:
        raise ValueError("Enter exactly two known values to avoid ignoring extra inputs")

    def fmt(value):
        return f"{_check_result(value):g}"

    lines = ["DC ELECTRICAL ANALYSIS", "Given: " +
             ", ".join(f"{k} = {v:g}" for k, v in values.items()), ""]
    if "V" in values and "I" in values:
        v, i = values["V"], values["I"]
        lines += ["OHM'S LAW", "V = I x R",
                  f"R = V / I = {v:g} / {i:g} = {fmt(v/i)} ohm" if i else "R is undefined when I = 0",
                  f"P = V x I = {fmt(v*i)} W", ""]
    elif "I" in values and "R" in values:
        i, r = values["I"], values["R"]
        lines += ["OHM'S LAW", f"V = I x R = {i:g} x {r:g} = {fmt(i*r)} V",
                  f"P = I^2 R = {fmt(i*i*r)} W", ""]
    elif "V" in values and "R" in values:
        v, r = values["V"], values["R"]
        lines += ["OHM'S LAW", f"I = V / R = {v:g} / {r:g} = {fmt(v/r)} A" if r else "I is undefined when R = 0",
                  f"P = V^2 / R = {fmt(v*v/r)} W" if r else "P is undefined when R = 0", ""]
    elif "P" in values and "V" in values:
        p, v = values["P"], values["V"]
        lines += ["POWER RELATION", f"I = P / V = {fmt(p/v)} A" if v else "I is undefined when V = 0",
                  f"R = V^2 / P = {fmt(v*v/p)} ohm" if p else "R is undefined when P = 0", ""]
    else:
        lines += ["Enter a supported pair: V and I, I and R, V and R, or P and V."]
    lines.append("Assumption: ideal DC values. AC power factor and RMS/phasor analysis are not included.")
    return "\n".join(lines)
