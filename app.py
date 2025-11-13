import streamlit as st
import pandas as pd
import numpy as np
import hashlib
from datetime import datetime

# -----------------------------
# Helper Functions
# -----------------------------
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def authenticate_user(username, password, users_df):
    if username in users_df["username"].values:
        stored_hash = users_df.loc[users_df["username"] == username, "password_hash"].values[0]
        return stored_hash == hash_password(password)
    return False

# -----------------------------
# Initialize session state
# -----------------------------
if "users" not in st.session_state:
    st.session_state["users"] = pd.DataFrame(columns=["username", "password_hash", "created_at"])

if "products" not in st.session_state:
    st.session_state["products"] = pd.DataFrame(columns=["id", "name", "price", "created_at"])

if "orders" not in st.session_state:
    st.session_state["orders"] = pd.DataFrame(columns=["username", "items", "total", "ordered_at"])

if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False
    st.session_state["user"] = None

if "cart" not in st.session_state:
    st.session_state["cart"] = []

# -----------------------------
# Admin credentials
# -----------------------------
ADMIN_USER = "PalakJain"
ADMIN_PASS = "palak01"

# -----------------------------
# Streamlit UI setup
# -----------------------------
st.set_page_config(page_title="Streamlit E-Shop (Local)", page_icon="🛒", layout="wide")
st.title("🛒 Streamlit E-Shop (Pandas & Numpy Version)")

menu = st.sidebar.selectbox("Menu", ["Home", "Login", "Admin Panel"])

# -----------------------------
# HOME
# -----------------------------
if menu == "Home":
    st.header("Welcome to Local E-Shop")
    st.write("This is a simple version using Pandas instead of MongoDB.")

    if st.session_state["logged_in"]:
        st.success(f"Logged in as {st.session_state['user']}")
        if st.button("Logout"):
            st.session_state.update({"logged_in": False, "user": None, "cart": []})
            st.experimental_rerun()

    st.subheader("Products")
    products = st.session_state["products"]
    if products.empty:
        st.info("No products available yet.")
    else:
        cols = st.columns(3)
        for i, row in products.iterrows():
            with cols[i % 3]:
                st.markdown(f"**{row['name']}**")
                st.markdown(f"Price: ₹{row['price']}")

# -----------------------------
# LOGIN
# -----------------------------
elif menu == "Login":
    st.header("Login")
    user_type = st.radio("Login as", ["User", "Admin"])
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if user_type == "Admin":
            if username == ADMIN_USER and password == ADMIN_PASS:
                st.session_state["logged_in"] = True
                st.session_state["user"] = username
                st.success("Admin logged in successfully!")
                st.experimental_rerun()
            else:
                st.error("Invalid admin credentials.")
        else:
            if authenticate_user(username, password, st.session_state["users"]):
                st.session_state["logged_in"] = True
                st.session_state["user"] = username
                st.success("User logged in successfully!")
                st.experimental_rerun()
            else:
                st.error("Invalid username or password.")

    st.markdown("---")
    st.info("Users must be created by Admin in the Admin Panel.")

# -----------------------------
# ADMIN PANEL
# -----------------------------
elif menu == "Admin Panel":
    st.header("Admin Panel")
    if not st.session_state["logged_in"] or st.session_state["user"] != ADMIN_USER:
        st.warning("Login as admin to access this section.")
    else:
        tabs = st.tabs(["Create User", "Add Product", "View Data"])

        with tabs[0]:
            st.subheader("Create User")
            uname = st.text_input("Username", key="new_user")
            upass = st.text_input("Password", type="password", key="new_pass")
            if st.button("Add User"):
                if uname and upass:
                    if uname in st.session_state["users"]["username"].values:
                        st.error("User already exists.")
                    else:
                        new_user = pd.DataFrame({
                            "username": [uname],
                            "password_hash": [hash_password(upass)],
                            "created_at": [datetime.now()]
                        })
                        st.session_state["users"] = pd.concat([st.session_state["users"], new_user], ignore_index=True)
                        st.success(f"User '{uname}' created successfully.")
                else:
                    st.warning("Enter both username and password.")

        with tabs[1]:
            st.subheader("Add Product")
            pname = st.text_input("Product Name", key="p_name")
            pprice = st.number_input("Price (₹)", min_value=0.0, format="%.2f", key="p_price")
            if st.button("Add Product"):
                if pname:
                    new_product = pd.DataFrame({
                        "id": [len(st.session_state["products"]) + 1],
                        "name": [pname],
                        "price": [pprice],
                        "created_at": [datetime.now()]
                    })
                    st.session_state["products"] = pd.concat([st.session_state["products"], new_product], ignore_index=True)
                    st.success(f"Product '{pname}' added successfully.")
                else:
                    st.warning("Please enter a product name.")

        with tabs[2]:
            st.subheader("Users")
            st.dataframe(st.session_state["users"][["username", "created_at"]])
            st.subheader("Products")
            st.dataframe(st.session_state["products"][["name", "price"]])
            st.subheader("Orders")
            st.dataframe(st.session_state["orders"][["username", "total", "ordered_at"]])

# -----------------------------
# USER SHOPPING
# -----------------------------
if st.session_state["logged_in"] and st.session_state["user"] != ADMIN_USER:
    st.markdown("---")
    st.header("Shop")
    products = st.session_state["products"]

    if products.empty:
        st.info("No products available right now.")
    else:
        for i, row in products.iterrows():
            cols = st.columns([3, 1, 1])
            with cols[0]:
                st.write(f"**{row['name']}**")
                st.write(f"Price: ₹{row['price']}")
            with cols[1]:
                qty = st.number_input(f"Qty_{row['id']}", min_value=1, value=1, key=f"qty_{row['id']}")
            with cols[2]:
                if st.button("Add to Cart", key=f"add_{row['id']}"):
                    st.session_state["cart"].append({
                        "id": row["id"],
                        "name": row["name"],
                        "price": row["price"],
                        "qty": qty
                    })
                    st.success(f"Added {qty} × {row['name']} to cart.")

    st.subheader("Your Cart")
    if not st.session_state["cart"]:
        st.write("Your cart is empty.")
    else:
        total = 0
        for i, item in enumerate(st.session_state["cart"]):
            subtotal = item["price"] * item["qty"]
            total += subtotal
            st.write(f"{i+1}. {item['name']} — Qty: {item['qty']} — ₹{item['price']} × {item['qty']} = ₹{subtotal}")
            if st.button(f"Remove {i}", key=f"remove_{i}"):
                st.session_state["cart"].pop(i)
                st.experimental_rerun()
        st.markdown(f"**Total: ₹{total}**")

        if st.button("Buy Now"):
            order = {
                "username": st.session_state["user"],
                "items": st.session_state["cart"].copy(),
                "total": total,
                "ordered_at": datetime.now()
            }
            st.session_state["orders"] = pd.concat([st.session_state["orders"], pd.DataFrame([order])], ignore_index=True)
            st.session_state["cart"] = []
            st.success("Order placed successfully!")

st.markdown("---")
st.caption("This is a local (pandas-based) demo version — data will reset when app restarts.")
