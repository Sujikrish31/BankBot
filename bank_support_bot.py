
import streamlit as st
import pandas as pd
from groq import Groq

st.set_page_config(page_title="BankBot", page_icon="🏦")

st.title("🏦 BankBot - Banking Assistant")

# Groq API key
key = st.sidebar.text_input(
    "Enter your Groq API key",
    type="password"
)

# Load CSV files
customers = pd.read_csv("customers.csv")
employees = pd.read_csv("employees.csv")

# Select customer
st.sidebar.subheader("Customer Login (Demo)")
name = st.sidebar.selectbox(
    "Select your name",
    customers["Name"].tolist()
)

# Get selected customer's data
customer_data = customers[
    customers["Name"] == name
].iloc[0]

# Session state
if "bookings" not in st.session_state:
    st.session_state.bookings = []

if "messages" not in st.session_state:
    st.session_state.messages = []

if "current_customer" not in st.session_state:
    st.session_state.current_customer = name

# Reset chat when customer changes
if st.session_state.current_customer != name:
    st.session_state.messages = []
    st.session_state.current_customer = name

# Banking rules
rule = f"""
You are BankBot, a banking customer support assistant.

You can answer only questions about:
1. Bank account balance
2. Debit and credit cards
3. Loans
4. Transactions

You are helping customer: {name}

Customer information:
Balance: {customer_data['Balance']}
Card status: {customer_data['Card']}
Loan amount: {customer_data['LoanAmount']}
Transactions: {customer_data['Transactions']}

Rules:
- Answer only banking-related questions.
- Only provide information belonging to the selected customer.
- Never reveal another customer's information.
- Never reveal passwords, OTPs or full account numbers.
- For detailed personal assistance, ask the customer to book a callback.
- Do not invent banking information.
- If a question is unrelated to banking, reply:
"I can only help with bank questions and booking appointments for you."
"""

# Chatbot section
st.subheader("💬 Chat with BankBot")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

user_input = st.chat_input("Ask your banking question...")

if user_input:
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    if not key:
        st.warning("Please enter your Groq API key in the sidebar.")
    else:
        try:
            client = Groq(api_key=key)

            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": rule},
                    *st.session_state.messages
                ],
                temperature=0.2
            )

            answer = response.choices[0].message.content

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer
            })

        except Exception as e:
            st.error(f"Chatbot error: {e}")

    st.rerun()


# Callback appointment booking
st.divider()
st.subheader("📞 Book a Callback with a Bank Officer")

reasons = [
    "Loan enquiry",
    "Card blocked / lost",
    "Account opening",
    "Failed transaction",
    "Fixed deposit",
    "Net banking help",
    "Complaint",
    "Other"
]

# Only available employees
free = employees[
    employees["Available"].astype(str).str.strip().str.lower()
    == "yes"
]

slots = [
    f"{row.Officer} ({row.Department}) - {row.Day} ({row.Time})"
    for row in free.itertuples()
]

if slots:
    with st.form("booking"):
        selected_reason = st.selectbox(
            "Reason for callback",
            reasons
        )

        slot = st.selectbox(
            "Pick an available officer slot",
            slots
        )

        submit = st.form_submit_button("Book Callback")

    if submit:
        phone = customer_data["Phone"]

        st.session_state.bookings.append({
            "Name": name,
            "Phone": phone,
            "Reason": selected_reason,
            "Officer slot": slot,
            "Status": "Requested"
        })

        st.success(
            f"Callback booked for {name} about "
            f"{selected_reason} with {slot}."
        )
else:
    st.info("No bank officers are currently available.")


# Officer availability
with st.expander("View Officer Availability"):
    st.dataframe(employees, hide_index=True)


# Staff booking view
if st.session_state.bookings:
    st.subheader("📋 Callback Requests (Bank Staff View)")

    st.dataframe(
        pd.DataFrame(st.session_state.bookings),
        hide_index=True
    )
