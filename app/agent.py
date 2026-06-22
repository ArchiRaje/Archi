from __future__ import annotations

import ast
import operator
import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation


class CalculatorError(ValueError):
    """Raised when the calculator agent cannot solve the request."""


@dataclass(frozen=True)
class AgentResult:
    user_input: str
    task: str
    tool: str
    expression: str
    answer: str


class SafeCalculator(ast.NodeVisitor):
    operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.Mod: operator.mod,
    }

    unary_operators = {
        ast.UAdd: operator.pos,
        ast.USub: operator.neg,
    }

    def visit_Expression(self, node: ast.Expression) -> float:
        return self.visit(node.body)

    def visit_Constant(self, node: ast.Constant) -> float:
        if isinstance(node.value, (int, float)):
            return float(node.value)
        raise CalculatorError("Only numeric values are supported.")

    def visit_BinOp(self, node: ast.BinOp) -> float:
        operation = self.operators.get(type(node.op))
        if operation is None:
            raise CalculatorError("Unsupported mathematical operator.")
        return operation(self.visit(node.left), self.visit(node.right))

    def visit_UnaryOp(self, node: ast.UnaryOp) -> float:
        operation = self.unary_operators.get(type(node.op))
        if operation is None:
            raise CalculatorError("Unsupported unary operator.")
        return operation(self.visit(node.operand))

    def generic_visit(self, node: ast.AST) -> float:
        raise CalculatorError("Unsupported expression. Please enter a simple calculation.")


class CalculatorAgent:
    tool_name = "calculator"

    percent_pattern = re.compile(
        r"(?P<percent>-?\d+(?:\.\d+)?)\s*%\s*(?:of|from|x|\*)?\s*(?P<base>-?\d+(?:\.\d+)?)",
        re.IGNORECASE,
    )

    replacements = (
        ("calculate", ""),
        ("what is", ""),
        ("what's", ""),
        ("please", ""),
        ("answer", ""),
    )

    def run(self, user_input: str) -> AgentResult:
        cleaned = user_input.strip()
        if not cleaned:
            raise CalculatorError("Please enter a mathematical question.")

        percent_match = self.percent_pattern.search(cleaned)
        if percent_match:
            return self._percentage(cleaned, percent_match)

        expression = self._to_expression(cleaned)
        if not expression:
            raise CalculatorError("I could not find a calculation to run.")

        answer = self._format_number(self._evaluate(expression))
        return AgentResult(
            user_input=cleaned,
            task="I need arithmetic calculation",
            tool=self.tool_name,
            expression=expression,
            answer=answer,
        )

    def _percentage(self, cleaned: str, match: re.Match[str]) -> AgentResult:
        try:
            percent = Decimal(match.group("percent"))
            base = Decimal(match.group("base"))
        except InvalidOperation as exc:
            raise CalculatorError("Invalid percentage values.") from exc

        answer = base * percent / Decimal("100")
        expression = f"{percent}% of {base}"
        return AgentResult(
            user_input=cleaned,
            task="I need percentage calculation",
            tool=self.tool_name,
            expression=expression,
            answer=self._format_decimal(answer),
        )

    def _to_expression(self, text: str) -> str:
        expression = text.lower()
        for source, target in self.replacements:
            expression = expression.replace(source, target)

        expression = expression.replace("^", "**")
        expression = expression.replace("x", "*")
        expression = expression.replace("÷", "/")
        expression = re.sub(r"[^0-9+\-*/().%\s]", "", expression)
        return expression.strip()

    def _evaluate(self, expression: str) -> float:
        try:
            tree = ast.parse(expression, mode="eval")
        except SyntaxError as exc:
            raise CalculatorError("I could not parse that calculation.") from exc
        return SafeCalculator().visit(tree)

    def _format_number(self, value: float) -> str:
        if value.is_integer():
            return str(int(value))
        return f"{value:.10f}".rstrip("0").rstrip(".")

    def _format_decimal(self, value: Decimal) -> str:
        normalized = value.normalize()
        if normalized == normalized.to_integral():
            return str(normalized.quantize(Decimal("1")))
        return format(normalized, "f").rstrip("0").rstrip(".")
