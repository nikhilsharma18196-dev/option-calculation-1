import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import random

st.set_page_config(page_title="Illiquid Option Manipulation Simulator", layout="centered")

st.title("💹 Illiquid Option Market Manipulation Simulator")

# --- Sidebar parameters ---
st.sidebar.header("Simulation Parameters")
fair_price = st.sidebar.number_input("Fair Price of Option", 20.0, 200.0, 40.0, 1.0)
initial_bid = st.sidebar.number_input("Initial Bid", 0.0, 100.0, 20.0, 1.0)
initial_ask = st.sidebar.number_input("Initial Ask", 0.0, 200.0, 80.0, 1.0)
algo_step = st.sidebar.slider("Algo Aggressive Step", 0.5, 10.0, 2.0, 0.5)
human_step = st.sidebar.slider("Human Chase Step", 0.5, 10.0, 1.5, 0.5)
target_mult = st.sidebar.slider("Algo Flip Level (% of Fair Value)", 100, 200, 120, 5)
max_steps = st.sidebar.slider("Max Steps", 10, 100, 30)

run_sim = st.sidebar.button("▶️ Run Simulation")

if run_sim:
    # --- Initialize ---
    target_flip = fair_price * (target_mult / 100)
    market_price = (initial_bid + initial_ask) / 2
    algo_inventory = 0.0
    human_inventory = 0.0
    human_limit = initial_bid + 1.0

    event_log = []

    def log(step, actor, action, price, qty, note=""):
        event_log.append({
            "step": step,
            "actor": actor,
            "action": action,
            "price": round(price, 2),
            "qty": qty,
            "algo_inventory": algo_inventory,
            "human_inventory": human_inventory,
            "note": note
        })

    # Step 0: initial market
    log(0, "market", "quotes", market_price, 0, f"bid={initial_bid}, ask={initial_ask}, fair={fair_price}")
    log(1, "human", "post_limit_buy", human_limit, 1, "resting buy at 21")

    step = 2
    random.seed(1)

    # --- Simulation loop ---
    while step < max_steps:
        if market_price < fair_price:
            market_price += algo_step
            algo_inventory += 1
            log(step, "algo", "aggressive_buy", market_price, 1, "pushing price up toward fair")
        elif market_price < target_flip:
            market_price += algo_step
            algo_inventory += 1
            log(step, "algo", "aggressive_buy", market_price, 1, "extending above fair")
        else:
            # flip and sell to human
            sell_price = target_flip
            if algo_inventory > 0:
                human_buys = 1.0
                algo_inventory -= human_buys
                human_inventory += human_buys
                market_price = sell_price
                log(step, "algo", "flip_sell_to_human", sell_price, human_buys,
                    "sold to chasing human at inflated price")
                log(step + 0.1, "market", "restore_quotes",
                    (initial_bid + initial_ask) / 2, 0,
                    f"quotes reset: bid={initial_bid}, ask={initial_ask}")
            break

        # --- human chasing behaviour ---
        if market_price > human_limit and random.random() < 0.7:
            human_inventory += 1
            market_price += human_step
            log(step + 0.5, "human", "market_buy_chase", market_price, 1, "human chasing rising market")

        step += 1

    # Final summary
    log(999, "summary", "final_state", market_price, 0,
        f"fair={fair_price}, target_flip={target_flip}, algo_inv={algo_inventory}, human_inv={human_inventory}")

    df = pd.DataFrame(event_log).sort_values("step").reset_index(drop=True)

    st.subheader("📊 Market Price Path")
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(df["step"], df["price"], marker="o", label="Market Price")
    ax.axhline(y=fair_price, color="green", linestyle="--", label="Fair Price")
    ax.axhline(y=target_flip, color="red", linestyle="--", label="20% Above Fair (Target Flip)")
    ax.set_xlabel("Step")
    ax.set_ylabel("Price")
    ax.legend()
    st.pyplot(fig)

    st.subheader("🧾 Event Log")
    st.dataframe(df)

    st.success("Simulation complete. Observe how the algo moves price above fair, sells to the human, then resets.")

else:
    st.info("👈 Adjust parameters in the sidebar and click **Run Simulation** to begin.")
