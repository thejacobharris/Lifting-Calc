import streamlit as st

# =====================================================
# SESSION INITIALIZATION
# =====================================================
if "users" not in st.session_state:
    st.session_state.users = {}  # username -> {password, history, adjustment_factor}

if "current_user" not in st.session_state:
    st.session_state.current_user = None

if "login_attempted" not in st.session_state:
    st.session_state.login_attempted = False

# =====================================================
# HELPER FUNCTIONS
# =====================================================
def signup(username, password):
    if username in st.session_state.users:
        return False, "Username already exists!"
    st.session_state.users[username] = {
        "password": password,
        "history": [],
        "adjustment_factor": 1.0
    }
    return True, "Account created!"

def login(username, password):
    user = st.session_state.users.get(username)
    if not user:
        return False, "Username does not exist!"
    if user["password"] != password:
        return False, "Incorrect password!"
    return True, f"Welcome back, {username}!"

def get_current_user_data():
    return st.session_state.users[st.session_state.current_user]

# 1RM logic
def epley_1rm(weight, reps):
    return weight * (1 + reps / 30)

def add_lift(user_data, weight, reps):
    est = epley_1rm(weight, reps) * user_data["adjustment_factor"]
    user_data["history"].append({
        "weight": weight,
        "reps": reps,
        "estimated_1rm": est
    })
    return est

def calibrate_user(user_data, weight, reps, true_1rm):
    base_estimate = epley_1rm(weight, reps)
    if base_estimate > 0:
        user_data["adjustment_factor"] = true_1rm / base_estimate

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

# =====================================================
# LOGIN / SIGNUP
# =====================================================
if st.session_state.current_user is None:
    tab = st.radio("Select", ["Login", "Sign Up"])
    username = st.text_input("Username", key="user_input")
    password = st.text_input("Password", type="password", key="pass_input")

    if st.button("Submit"):
        st.session_state.login_attempted = True

    if st.session_state.login_attempted:
        st.session_state.login_attempted = False  # reset flag

        if tab == "Sign Up":
            success, msg = signup(username, password)
            if success:
                st.session_state.current_user = username
                st.success(msg)
            else:
                st.error(msg)
        else:
            success, msg = login(username, password)
            if success:
                st.session_state.current_user = username
                st.success(msg)
            else:
                st.error(msg)

# =====================================================
# MAIN APP (after login)
# =====================================================
if st.session_state.current_user is not None:
    st.success(f"Logged in as **{st.session_state.current_user}**")

    user_data = get_current_user_data()

    st.subheader("Enter your lift data")
    weight = st.number_input("Weight lifted (lbs)", min_value=0.0, step=5.0)
    reps = st.number_input("Reps performed", min_value=0, step=1)
    true_max = st.number_input(
        "True 1RM (optional)",
        min_value=0.0,
        step=5.0,
        help="Enter only if you know your actual max"
    )

    if st.button("Calculate 1RM"):
        if weight <= 0 or reps <= 0:
            st.error("Please enter valid weight and reps.")
        else:
            est_1rm = add_lift(user_data, weight, reps)
            st.success(f"Estimated 1RM: **{est_1rm:.1f} lbs**")

            if true_max > 0:
                calibrate_user(user_data, weight, reps, true_max)
                st.info("Personal adjustment updated based on your true max.")

            # Show lift history
            if user_data["history"]:
                st.subheader("📈 Your Lift History")
                for entry in user_data["history"]:
                    st.write(
                        f"{entry['weight']} lbs × {entry['reps']} reps → "
                        f"{entry['estimated_1rm']:.1f} lbs"
                    )

st.divider()
st.caption(
    "Formula used: 1RM = weight × (1 + reps / 30). "
    "Personal adjustments are applied per user."
)
