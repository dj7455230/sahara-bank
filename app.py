
import streamlit as st
import json
import random
import string
import datetime
import os
import pandas as pd
from pathlib import Path
from reportlab.pdfgen import canvas


# ---------------- PAGE CONFIG & THEME ---------------- #

st.set_page_config(page_title="Bank System", page_icon="🏦", layout="centered")

st.markdown("""
<style>
.stApp {
    background: linear-gradient(to right, #dbeafe, #ffffff);
}
div.stButton > button {
    background-color: #1f77b4;
    color: white;
    border-radius: 10px;
    height: 3em;
    width: 100%;
}
</style>
""", unsafe_allow_html=True)


# ---------------- DATABASE CLASS ---------------- #

class Bank:

    database = "data.json"
    data = []

    @classmethod
    def load_data(cls):

        if Path(cls.database).exists():

            with open(cls.database, "r") as f:

                try:
                    cls.data = json.load(f)

                except:
                    cls.data = []

        else:
            cls.data = []


    @classmethod
    def save_data(cls):

        with open(cls.database, "w") as f:

            json.dump(cls.data, f, indent=4)


    @staticmethod
    def generateACC():

        digit = random.choices(string.digits, k=6)

        alpha = random.choices(string.ascii_uppercase, k=4)

        acc = digit + alpha

        random.shuffle(acc)

        return "".join(acc)


    # CREATE ACCOUNT
    @classmethod
    def create_account(cls, name, age, email, mobile, pin, photo):

        if age < 18:
            return False, "Age must be 18+"

        if len(str(pin)) != 4:
            return False, "PIN must be 4 digits"

        if len(str(mobile)) != 10:
            return False, "Mobile must be 10 digits"

        account_no = cls.generateACC()

        user = {

            "name": name,
            "age": age,
            "email": email,
            "mobile": mobile,
            "pin": pin,
            "account_no": account_no,
            "balance": 0,
            "photo": photo,
            "transactions": []

        }

        cls.data.append(user)

        cls.save_data()

        return True, account_no


    # LOGIN
    @classmethod
    def login(cls, acc, pin):

        for user in cls.data:

            if user["account_no"] == acc and user["pin"] == pin:

                return True, user

        return False, None


    # ADD TRANSACTION
    @classmethod
    def add_transaction(cls, user, type, amount):

        user["transactions"].append({

            "type": type,
            "amount": amount,
            "date": str(datetime.datetime.now())

        })

        cls.save_data()


    # DEPOSIT
    @classmethod
    def deposit(cls, acc, pin, amount):

        for user in cls.data:

            if user["account_no"] == acc and user["pin"] == pin:

                if amount <= 0:
                    return False, "Invalid amount"

                user["balance"] += amount

                cls.add_transaction(user, "Deposit", amount)

                return True, user["balance"]

        return False, "User not found"


    # WITHDRAW
    @classmethod
    def withdraw(cls, acc, pin, amount):

        for user in cls.data:

            if user["account_no"] == acc and user["pin"] == pin:

                if amount <= 0:
                    return False, "Invalid amount"

                if user["balance"] < amount:
                    return False, "Insufficient balance"

                user["balance"] -= amount

                cls.add_transaction(user, "Withdraw", amount)

                return True, user["balance"]

        return False, "User not found"


    # UPDATE
    @classmethod
    def update(cls, acc, pin, name, email, mobile, newpin, photo):

        for user in cls.data:

            if user["account_no"] == acc and user["pin"] == pin:

                if name:
                    user["name"] = name

                if email:
                    user["email"] = email

                if mobile:
                    user["mobile"] = mobile

                if newpin:
                    user["pin"] = newpin

                if photo:
                    user["photo"] = photo

                cls.save_data()

                return True, user

        return False, None


    # DELETE
    @classmethod
    def delete(cls, acc, pin):

        for user in cls.data:

            if user["account_no"] == acc and user["pin"] == pin:

                cls.data.remove(user)

                cls.save_data()

                return True

        return False


Bank.load_data()


# ---------------- PASSBOOK PDF ---------------- #

def generate_passbook(user):

    filename = f"{user['account_no']}_passbook.pdf"

    c = canvas.Canvas(filename)

    c.drawString(200, 800, "SAHARA BANK PASSBOOK")

    c.drawString(50, 770, f"Name: {user['name']}")
    c.drawString(50, 750, f"Account: {user['account_no']}")
    c.drawString(50, 730, f"Balance: ₹{user['balance']}")

    y = 700

    for t in user["transactions"]:

        c.drawString(

            50,
            y,
            f"{t['date']} | {t['type']} | ₹{t['amount']}"

        )

        y -= 20

    c.save()

    return filename


# ---------------- UI ---------------- #

st.markdown("<h1 style='text-align:center;'>🏦 Bank Management System</h1>", unsafe_allow_html=True)

# ---------------- CENTER MENU ---------------- #

st.markdown("<h3 style='text-align:center;'>Select Service</h3>", unsafe_allow_html=True)

if "menu" not in st.session_state:
    st.session_state.menu = "Home"

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("🏠 Home"):
        st.session_state.menu = "Home"

    if st.button("💰 Deposit"):
        st.session_state.menu = "Deposit"

    if st.button("📜 Transactions"):
        st.session_state.menu = "Transactions"

with col2:
    if st.button("➕ Create Account"):
        st.session_state.menu = "Create Account"

    if st.button("💸 Withdraw"):
        st.session_state.menu = "Withdraw"

    if st.button("📥 Passbook"):
        st.session_state.menu = "Download Passbook"

with col3:
    if st.button("🔐 Login"):
        st.session_state.menu = "Login"

    if st.button("✏️ Update"):
        st.session_state.menu = "Update"

    if st.button("❌ Delete"):
        st.session_state.menu = "Delete"

menu = st.session_state.menu


# ---------------- HOME ---------------- #
if menu == "Home":

    st.markdown("""
    <h1 style='text-align:center; color:#1f77b4;'>🏦 SAHARA BANK</h1>
    <h3 style='text-align:center;'>Welcome to Sahara Bank Management System</h3>
    <hr>
    """, unsafe_allow_html=True)

# ---------------- CREATE ACCOUNT ---------------- #

elif menu == "Create Account":

    name = st.text_input("Name")
    age = st.number_input("Age", min_value=1)
    email = st.text_input("Email")
    mobile = st.text_input("Mobile")
    pin = st.text_input("PIN", type="password")
    photo = st.file_uploader("Upload Photo")

    if st.button("Create Account"):

        photo_path = ""

        if photo:
            os.makedirs("photos", exist_ok=True)
            photo_path = f"photos/{photo.name}"
            with open(photo_path, "wb") as f:
                f.write(photo.read())

        success, msg = Bank.create_account(
            name, age, email, mobile, int(pin), photo_path
        )

        if success:
            st.success(f"Account Created: {msg}")
        else:
            st.error(msg)


# ---------------- LOGIN ---------------- #

elif menu == "Login":

    acc = st.text_input("Account")
    pin = st.text_input("PIN", type="password")

    if st.button("Login"):

        success, user = Bank.login(acc, int(pin))

        if success:

            st.success("Login Success")

            if user["photo"]:
                st.image(user["photo"], width=150)

            st.json(user)

        else:
            st.error("Invalid Credentials")


# ---------------- DEPOSIT ---------------- #

elif menu == "Deposit":

    acc = st.text_input("Account")
    pin = st.text_input("PIN", type="password")
    amount = st.number_input("Amount", min_value=1)

    if st.button("Deposit Money"):

        success, msg = Bank.deposit(acc, int(pin), amount)

        if success:
            st.success(f"New Balance: ₹{msg}")
        else:
            st.error(msg)


# ---------------- WITHDRAW ---------------- #

elif menu == "Withdraw":

    acc = st.text_input("Account")
    pin = st.text_input("PIN", type="password")
    amount = st.number_input("Amount", min_value=1)

    if st.button("Withdraw Money"):

        success, msg = Bank.withdraw(acc, int(pin), amount)

        if success:
            st.success(f"Remaining Balance: ₹{msg}")
        else:
            st.error(msg)


# ---------------- TRANSACTIONS ---------------- #

elif menu == "Transactions":

    acc = st.text_input("Account")
    pin = st.text_input("PIN", type="password")

    if st.button("Show Transactions"):

        success, user = Bank.login(acc, int(pin))

        if success:
            df = pd.DataFrame(user["transactions"])
            st.dataframe(df)
        else:
            st.error("Invalid Credentials")


# ---------------- PASSBOOK ---------------- #

elif menu == "Download Passbook":

    acc = st.text_input("Account")
    pin = st.text_input("PIN", type="password")

    if st.button("Generate Passbook"):

        success, user = Bank.login(acc, int(pin))

        if success:

            file = generate_passbook(user)

            with open(file, "rb") as f:

                st.download_button(
                    "Download Passbook",
                    f,
                    file_name=file
                )

        else:
            st.error("Invalid Credentials")


# ---------------- UPDATE ---------------- #

elif menu == "Update":

    acc = st.text_input("Account")
    pin = st.text_input("Current PIN", type="password")
    name = st.text_input("New Name")
    email = st.text_input("New Email")
    mobile = st.text_input("New Mobile")
    newpin = st.text_input("New PIN")
    photo = st.file_uploader("New Photo")

    if st.button("Update Account"):

        photo_path = None

        if photo:
            os.makedirs("photos", exist_ok=True)
            photo_path = f"photos/{photo.name}"
            with open(photo_path, "wb") as f:
                f.write(photo.read())

        success, user = Bank.update(
            acc,
            int(pin),
            name,
            email,
            mobile,
            int(newpin) if newpin else None,
            photo_path
        )

        if success:
            st.success("Account Updated Successfully")
        else:
            st.error("Invalid Credentials")


# ---------------- DELETE ---------------- #

elif menu == "Delete":

    acc = st.text_input("Account")
    pin = st.text_input("PIN", type="password")

    if st.button("Delete Account"):

        success = Bank.delete(acc, int(pin))

        if success:
            st.success("Account Deleted Successfully")
        else:
            st.error("Invalid Credentials")