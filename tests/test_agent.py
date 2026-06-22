import pytest

from app.agent import CalculatorAgent, CalculatorError


def test_percentage_calculation():
    result = CalculatorAgent().run("calculate 20% of 8500")

    assert result.task == "I need percentage calculation"
    assert result.answer == "1700"
    assert result.tool == "calculator"


def test_arithmetic_calculation():
    result = CalculatorAgent().run("what is 12 * (3 + 2)")

    assert result.task == "I need arithmetic calculation"
    assert result.answer == "60"


def test_empty_input_is_rejected():
    with pytest.raises(CalculatorError):
        CalculatorAgent().run("")
