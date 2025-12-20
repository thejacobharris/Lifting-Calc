import streamlit as st

# =====================================================
# 1RM CALCULATION LOGIC
# =====================================================

def epley_1rm(weight, reps):
    """
    Epley formula for estimating 1RM
    """
    return weight * (1 + reps / 30)


class Lifter:
    def __init__(self, name):
        self.name = name
        self.adjustment_factor = 1.0
        self.history = []

    def estimate_1rm(self, weight, reps):
        base_estimate = epley_1rm(weight, reps)
        return base_estimate * self.adjustment_factor

    def add_lift(self, weight, reps):
        est = self.estimate_1rm(weight, reps)
        self.history.append({
            "weight": weight,
            "reps": reps,
            "estimated_1rm": est
        })
        return est


def calibrate_lifter(lifter, weight, reps, true_1rm):
    """
    Adjusts the lifter's personal multiplier based on a known max
    """
    base_estimate = epley_1rm(weight, reps)
    lifter.adjustment_factor = true_1rm / base_estimate


# =====================================================
# USER STORAGE (SESSION-BASED)
# =====================================================

if "lifters" not in st.session_state:
    st.session_state.lifters = {}

def get_lifter(name):
    if name not in st.session_state.lifters:
        st.session_state.lifters[name] = Lifter(name)
    return st.session_state.lifters[name]


# =====================================================
# STREAMLIT UI
# =====================================================

st.set_page_config(page_title="Bench Press 1RM Calculator", layout="centered")

st.title("🏋️ Bench Press 1RM Calculator")
st.write(
    "Estimate your one-rep max (1RM) using the Epley formula, "
    "with optional personalization based on your real max."
)

st.divider()

# --- User Inputs ---
name = st.text_input("Name")

weight = st.number_input(
    "Weight lifted (lbs)",
    min_value=0.0,
    step=5.0
)

reps = st.number_input(
    "Reps performed",
    min_value=0,
    step=1
)

true_max = st.number_input(
    "True 1RM (optional)",
    min_value=0.0,
    step=5.0,
    help="Enter only if you know your actual max"
)

# --- Calculate Button ---
if st.button("Calculate 1RM"):
    if not name:
        st.error("Please enter your name.")
    elif weight <= 0 or reps <= 0:
        st.error("Please enter valid weight and reps.")
    else:
        lifter = get_lifter(name)

        estimated_1rm = lifter.add_lift(weight, reps)

        st.success(f"{name}'s estimated 1RM: **{estimated_1rm:.1f} lbs**")

        if true_max > 0:
            calibrate_lifter(lifter, weight, reps, true_max)
            st.info("Personal adjustment updated based on your true max.")

        # --- Show History ---
        if lifter.history:
            st.subheader("📈 Lift History")
            for entry in lifter.history:
                st.write(
                    f"{entry['weight']} lbs × {entry['reps']} reps → "
                    f"{entry['estimated_1rm']:.1f} lbs"
                )

st.divider()

st.caption(
    "Formula used: 1RM = weight × (1 + reps / 30). "
    "Personal adjustments are applied per user."
)
