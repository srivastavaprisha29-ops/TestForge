"""Generate integer boundary inputs, without inventing expected outputs."""
import ast

def boundary_inputs(condition: str) -> list[int]:
    node = ast.parse(condition, mode="eval").body
    if not isinstance(node, ast.Compare) or len(node.ops) != 1:
        return []
    if not isinstance(node.left, ast.Name):
        return []
    value = node.comparators[0]
    if isinstance(value, ast.UnaryOp) and isinstance(value.op, ast.USub):
        value = value.operand
        sign = -1
    else:
        sign = 1
    if not isinstance(value, ast.Constant) or type(value.value) is not int:
        return []
    if not isinstance(node.ops[0], (ast.Lt, ast.LtE, ast.Gt, ast.GtE, ast.Eq, ast.NotEq)):
        return []
    n = sign * value.value
    return [n-1, n, n+1]
