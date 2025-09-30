import math
from typing import Tuple

import streamlit as st


def plan_break_even(x1: float, p1: float, p2: float, pct: float) -> Tuple[float, float]:
    """
    Compute how many additional shares to trade at price p2 so that if price rises by `pct`
    from p2, the overall position breaks even; also return the new average cost.

    Inputs:
        x1  : existing shares (>= 0)
        p1  : original buy price (> 0)
        p2  : current/add price (> 0)
        pct : target rise as a decimal (e.g., 0.10 for +10%; must be > 0)

    Returns:
        x2        : shares to trade at p2; >0 = buy that many, <0 = sell that many
        avg_price : volume-weighted average cost after executing x2 at p2

    Derivation:
        Let p3 = p2 * (1 + pct). Break-even requires:
            (x1 + x2) * p3 = x1 * p1 + x2 * p2
        =>  x2 = x1 * (p1 - p3) / (p2 * pct)
    """
    if x1 < 0:
        raise ValueError("x1 must be >= 0")
    if p1 <= 0 or p2 <= 0:
        raise ValueError("p1 and p2 must be > 0")
    if pct <= 0:
        raise ValueError("pct must be > 0 (use decimal, e.g., 0.10 for 10%)")

    p3 = p2 * (1.0 + pct)
    x2 = x1 * (p1 - p3) / (p2 * pct)

    total_shares = x1 + x2
    avg_price = ((x1 * p1 + x2 * p2) / total_shares) if total_shares > 0 else float("nan")

    return x2, avg_price


def fmt_num(x: float, nd=4) -> str:
    if isinstance(x, float) and (math.isnan(x) or math.isinf(x)):
        return str(x)
    return f"{x:,.{nd}f}"


def main():
    st.set_page_config(page_title="Break-Even Averaging Planner", layout="centered")

    st.title("📈 Break-Even Averaging Planner")
    st.caption(
        "Given an existing position bought at price **p₁**, compute how many shares to "
        "trade at the current price **p₂** so that if **p₂** rises by a specified percentage, "
        "your overall position breaks even. Negative shares mean **sell**."
    )

    with st.sidebar:
        st.header("Inputs")

        x1 = st.number_input("Existing shares (x₁)", min_value=0.0, value=100.0, step=1.0, help="Your current share count.")
        p1 = st.number_input("Original price (p₁)", min_value=0.0, value=50.0, step=0.01, help="Your average fill for the existing shares.")
        p2 = st.number_input("Current / add price (p₂)", min_value=0.0, value=40.0, step=0.01, help="The price at which you will buy/sell now.")
        pct_percent = st.number_input(
            "Target rise from p₂ (%)", min_value=0.0001, value=10.0, step=0.1,
            help="Example: 10 means a +10% rise target from p₂."
        )

        compute = st.button("Calculate")

    pct = pct_percent / 100.0

    if compute:
        try:
            x2, avg_price = plan_break_even(x1, p1, p2, pct)

            p3 = p2 * (1.0 + pct)  # target price after pct rise
            total_shares = x1 + x2
            total_cost = x1 * p1 + x2 * p2
            pnl_at_p3 = total_shares * p3 - total_cost

            col1, col2 = st.columns(2)
            with col1:
                st.metric(
                    label="Shares to trade at p₂ (x₂)",
                    value=fmt_num(x2, nd=4),
                    help="x₂ > 0: buy that many; x₂ < 0: sell that many."
                )
            with col2:
                st.metric(
                    label="New average cost",
                    value=fmt_num(avg_price, nd=4),
                    help="Weighted by x₁ at p₁ and x₂ at p₂."
                )

            if total_shares <= 0:
                st.warning(
                    "Resulting total shares (x₁ + x₂) are ≤ 0. The average cost is undefined. "
                    "This implies fully or more-than-fully offsetting your current position."
                )

            with st.expander("Details & Check"):
                st.write(
                    f"- Target price after rise: **p₃ = p₂ · (1 + pct) = {fmt_num(p3, 6)}**"
                )
                st.write(
                    f"- Total shares after trade: **x₁ + x₂ = {fmt_num(total_shares, 4)}**"
                )
                st.write(
                    f"- Total cost after trade: **x₁·p₁ + x₂·p₂ = {fmt_num(total_cost, 4)}**"
                )
                st.write(
                    f"- P&L at p₃ (should be ~0 at break-even): **{fmt_num(pnl_at_p3, 6)}**"
                )
                st.caption(
                    "Numerical rounding may produce a tiny non-zero P&L near break-even."
                )

            with st.expander("Formula"):
                st.latex(r"""
\begin{aligned}
p_3 &= p_2(1+\text{pct})\\
(x_1 + x_2)p_3 &= x_1 p_1 + x_2 p_2 \quad \Rightarrow \quad
x_2 = \frac{x_1(p_1 - p_3)}{p_2 \cdot \text{pct}}\\[4pt]
\text{AvgCost} &= \frac{x_1 p_1 + x_2 p_2}{x_1 + x_2}
\end{aligned}
""")
                st.info("If x₂ is negative, you must **sell** |x₂| shares to achieve break-even at p₃.")

        except ValueError as e:
            st.error(str(e))
        except ZeroDivisionError:
            st.error("Division by zero encountered; ensure p₂ > 0 and pct > 0.")
    else:
        st.info("Enter your inputs on the left and click **Calculate**.")

if __name__ == "__main__":
    main()
