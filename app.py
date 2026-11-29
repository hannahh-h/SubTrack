import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
from datetime import date, timedelta
from calendar import monthrange
from bank_analyser import detect_subscriptions

# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="SubTrack | Smart Subscription Manager",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================
# DARK THEME
# =====================================

st.markdown("""
<style>

/* Main background */
.stApp {
    background: linear-gradient(
        135deg,
        #080D1A 0%,
        #101A30 55%,
        #15122B 100%
    );
    color: #F8FAFC;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #0C1426;
    border-right: 1px solid #25334A;
}

/* Headings */
h1 {
    font-size: 2.5rem !important;
    font-weight: 800 !important;
    letter-spacing: -1px;
    color: #F8FAFC !important;
}

h2, h3 {
    color: #E2E8F0 !important;
}

/* Financial metric cards */
[data-testid="stMetric"] {
    background: linear-gradient(
        145deg,
        #19263D,
        #111C30
    );
    padding: 24px;
    border-radius: 18px;
    border: 1px solid #2B3B56;
    box-shadow: 0 8px 24px rgba(0,0,0,0.15);
}

[data-testid="stMetricLabel"] {
    color: #A9B8D0;
}

[data-testid="stMetricValue"] {
    color: #60A5FA;
    font-size: 1.8rem;
    font-weight: 700;
}

/* Buttons */
div.stButton > button,
div.stFormSubmitButton > button {
    background: linear-gradient(
        90deg,
        #2563EB,
        #7C3AED
    );
    color: white;
    border: none;
    border-radius: 12px;
    padding: 10px 22px;
    font-weight: 600;
}

div.stButton > button:hover,
div.stFormSubmitButton > button:hover {
    background: #1D4ED8;
    color: white;
}

/* Input fields */
div[data-baseweb="input"] {
    border-radius: 10px;
}

/* Tables */
[data-testid="stDataFrame"] {
    border-radius: 14px;
    overflow: hidden;
}

/* Divider */
hr {
    border-color: #27354C;
}

/* Subscription card */
.subscription-card {
    background: linear-gradient(
        145deg,
        #1B2942,
        #111B2D
    );
    border: 1px solid #30405C;
    padding: 22px;
    border-radius: 18px;
    margin-bottom: 15px;
}

.subscription-name {
    font-size: 20px;
    font-weight: 700;
    color: #F8FAFC;
}

.subscription-price {
    font-size: 25px;
    font-weight: 800;
    color: #60A5FA;
}

.subscription-details {
    color: #A9B8D0;
    font-size: 14px;
}

</style>
""", unsafe_allow_html=True)


# =====================================
# DATABASE
# =====================================

def get_connection():
    return sqlite3.connect("subscriptions.db")


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS subscriptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                amount REAL NOT NULL,
                billing_cycle TEXT NOT NULL,
                category TEXT NOT NULL,
                renewal_date TEXT NOT NULL,
                usage TEXT NOT NULL
            )
        """)


initialize_database()


# =====================================
# DATABASE FUNCTIONS
# =====================================

def add_subscription(name, amount, cycle, category, renewal, usage):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO subscriptions
            (name, amount, billing_cycle, category, renewal_date, usage)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            name,
            amount,
            cycle,
            category,
            str(renewal),
            usage
        ))


def load_subscriptions():
    with get_connection() as conn:
        return pd.read_sql_query(
            "SELECT * FROM subscriptions ORDER BY id DESC",
            conn
        )


def delete_subscription(subscription_id):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM subscriptions WHERE id = ?",
            (subscription_id,)
        )


def update_subscription(subscription_id, name, amount, cycle,
                        category, renewal, usage):
    with get_connection() as conn:
        conn.execute("""
            UPDATE subscriptions
            SET name = ?, amount = ?, billing_cycle = ?,
                category = ?, renewal_date = ?, usage = ?
            WHERE id = ?
        """, (
            name, amount, cycle, category,
            str(renewal), usage, subscription_id
        ))


# =====================================
# FINANCIAL CALCULATIONS
# =====================================

def monthly_cost(row):
    if row["billing_cycle"] == "Yearly":
        return row["amount"] / 12
    return row["amount"]


def add_months(original_date, months):
    month_index = original_date.month - 1 + months
    year = original_date.year + month_index // 12
    month = month_index % 12 + 1

    day = min(
        original_date.day,
        monthrange(year, month)[1]
    )

    return date(year, month, day)


def next_renewal(renewal_date, billing_cycle):
    renewal = date.fromisoformat(str(renewal_date))
    today = date.today()

    while renewal < today:
        if billing_cycle == "Yearly":
            renewal = add_months(renewal, 12)
        else:
            renewal = add_months(renewal, 1)

    return renewal


def prepare_data(df):
    if df.empty:
        return df

    df = df.copy()

    df["monthly_cost"] = df.apply(
        monthly_cost,
        axis=1
    )

    df["next_renewal"] = df.apply(
        lambda row: next_renewal(
            row["renewal_date"],
            row["billing_cycle"]
        ),
        axis=1
    )

    df["days_remaining"] = df["next_renewal"].apply(
        lambda renewal: (renewal - date.today()).days
    )

    return df


def currency(amount):
    return f"₹{amount:,.2f}"
# =====================================
# SMART SPENDING ANALYZER
# =====================================

def analyze_spending(df):

    if df.empty:
        return [], 100

    insights = []

    total = df["monthly_cost"].sum()

    # Identify rarely used subscriptions
    unused = df[
        df["usage"].isin(["Rarely", "Never"])
    ]

    wasted = unused["monthly_cost"].sum()

    # Calculate health score
    waste_ratio = wasted / total if total > 0 else 0

    health_score = max(
        0,
        round(100 - waste_ratio * 100)
    )

    # Insight 1: Potential savings
    if wasted > 0:
        insights.append(
            f"💰 You could potentially save "
            f"₹{wasted:,.0f}/month or "
            f"₹{wasted * 12:,.0f}/year by reviewing "
            f"rarely used subscriptions."
        )

    # Insight 2: Most expensive subscription
    expensive = df.loc[
        df["monthly_cost"].idxmax()
    ]

    insights.append(
        f"📊 Your most expensive subscription is "
        f"{expensive['name']}, costing "
        f"₹{expensive['monthly_cost']:,.0f}/month "
        f"on a monthly-equivalent basis."
    )

    # Insight 3: Category analysis
    categories = df.groupby(
        "category"
    )["monthly_cost"].sum()

    largest_category = categories.idxmax()

    percentage = (
        categories.max() / total * 100
        if total > 0 else 0
    )

    insights.append(
        f"🎯 {largest_category} accounts for "
        f"{percentage:.1f}% of your "
        f"subscription spending."
    )

    # Insight 4: High spending
    if total > 2000:
        insights.append(
            "⚠️ Your monthly-equivalent subscription "
            "spending exceeds ₹2,000. "
            "Consider reviewing whether each "
            "subscription provides value."
        )

    # Insight 5: Subscription count
    if len(df) >= 5:
        insights.append(
            f"🔍 You currently manage {len(df)} "
            f"subscriptions. Check for overlapping "
            f"services or features."
        )

    # Insight 6: Upcoming renewals
    upcoming = df[
        df["days_remaining"] <= 7
    ]

    if not upcoming.empty:
        insights.append(
            f"🔔 You have {len(upcoming)} "
            f"subscription(s) renewing within "
            f"the next 7 days."
        )

    return insights, health_score


# =====================================
# SIDEBAR
# =====================================

st.sidebar.title("💳 SubTrack")

st.sidebar.caption("SMART SUBSCRIPTION MANAGER")

st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Dashboard",
        "➕ Add Subscription",
        "📋 Manage Subscriptions",
        "💰 Savings Analyzer",
        "🤖 AI Spending Analyzer",
        "📅 Renewal Calendar",
        "📈 Spending Forecast",
        "🏦 Bank Statement Analyzer",
    ]
)

st.sidebar.divider()

st.sidebar.info(
    "Take control of your recurring expenses."
)


# =====================================
# LOAD DATA
# =====================================

df = prepare_data(load_subscriptions())


# =====================================
# DASHBOARD
# =====================================

if page == "🏠 Dashboard":

    st.title("💳 Subscription Dashboard")

    st.caption(
        "Track your subscriptions, spending, and upcoming payments."
    )

    if df.empty:
        st.info(
            "No subscriptions yet. "
            "Go to Add Subscription to get started."
        )

    else:

        monthly_total = df["monthly_cost"].sum()
        yearly_total = monthly_total * 12
        total_subscriptions = len(df)

        unused = df[
            df["usage"].isin(["Rarely", "Never"])
        ]

        potential_savings = unused["monthly_cost"].sum()

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "💰 Monthly Spending",
            currency(monthly_total)
        )

        col2.metric(
            "📅 Yearly Spending",
            currency(yearly_total)
        )

        col3.metric(
            "💳 Subscriptions",
            total_subscriptions
        )

        col4.metric(
            "🎯 Potential Monthly Savings",
            currency(potential_savings)
        )

        st.divider()

        left, right = st.columns(2)

        with left:

            st.subheader("📊 Spending by Category")

            category_data = (
                df.groupby("category", as_index=False)
                ["monthly_cost"].sum()
            )

            fig = px.pie(
                category_data,
                names="category",
                values="monthly_cost",
                hole=0.55,
                color_discrete_sequence=px.colors.qualitative.Set2
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="#0B1120",
                plot_bgcolor="#0B1120"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with right:

            st.subheader("📈 Monthly Cost by Subscription")

            chart_data = df.sort_values(
                "monthly_cost",
                ascending=False
            )

            fig = px.bar(
                chart_data,
                x="name",
                y="monthly_cost",
                color="category",
                labels={
                    "name": "Subscription",
                    "monthly_cost": "Monthly Cost (₹)"
                }
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="#0B1120",
                plot_bgcolor="#0B1120"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        st.divider()

        st.subheader("🔔 Upcoming Renewals")

        upcoming = df[
            df["days_remaining"] <= 30
        ].sort_values("days_remaining")

        if upcoming.empty:
            st.success("No renewals in the next 30 days!")

        else:
            for _, row in upcoming.iterrows():

                days = row["days_remaining"]

                if days == 0:
                    message = "Due today"
                elif days == 1:
                    message = "Due tomorrow"
                else:
                    message = f"Due in {days} days"

                st.warning(
                    f"💳 {row['name']} — "
                    f"{currency(row['amount'])} — "
                    f"{message}"
                )


# =====================================
# ADD SUBSCRIPTION
# =====================================

elif page == "➕ Add Subscription":

    st.title("➕ Add New Subscription")

    st.write(
        "Add a recurring payment to your subscription tracker."
    )

    with st.form("add_subscription_form"):

        name = st.text_input(
            "Subscription Name",
            placeholder="Netflix, Spotify, ChatGPT..."
        )

        amount = st.number_input(
            "Subscription Amount (₹)",
            min_value=0.0,
            step=10.0
        )

        cycle = st.selectbox(
            "Billing Cycle",
            ["Monthly", "Yearly"]
        )

        category = st.selectbox(
            "Category",
            [
                "Entertainment",
                "Productivity",
                "Education",
                "Cloud Storage",
                "Fitness",
                "Finance",
                "Other"
            ]
        )

        renewal = st.date_input(
            "Next Renewal Date",
            value=date.today()
        )

        usage = st.selectbox(
            "How Often Do You Use It?",
            [
                "Daily",
                "Weekly",
                "Rarely",
                "Never"
            ]
        )

        submitted = st.form_submit_button(
            "💾 Save Subscription"
        )

        if submitted:

            if not name.strip():
                st.error("Enter a subscription name.")

            elif amount <= 0:
                st.error("Amount must be greater than zero.")

            else:
                add_subscription(
                    name.strip(),
                    amount,
                    cycle,
                    category,
                    renewal,
                    usage
                )

                st.success(
                    f"✅ {name} added successfully!"
                )

                st.balloons()


# =====================================
# MANAGE SUBSCRIPTIONS
# =====================================

elif page == "📋 Manage Subscriptions":

    st.title("📋 Manage Subscriptions")

    if df.empty:
        st.info("No subscriptions available.")

    else:

        st.dataframe(
            df[
                [
                    "id",
                    "name",
                    "amount",
                    "billing_cycle",
                    "category",
                    "next_renewal",
                    "usage"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        subscription_options = {
            f"{row['name']} (ID: {row['id']})": row["id"]
            for _, row in df.iterrows()
        }

        selected_label = st.selectbox(
            "Select Subscription",
            list(subscription_options.keys())
        )

        selected_id = subscription_options[selected_label]

        selected = df[
            df["id"] == selected_id
        ].iloc[0]

        st.subheader("✏️ Edit Subscription")

        with st.form("edit_subscription_form"):

            new_name = st.text_input(
                "Name",
                value=selected["name"]
            )

            new_amount = st.number_input(
                "Amount (₹)",
                min_value=0.0,
                value=float(selected["amount"])
            )

            cycles = ["Monthly", "Yearly"]

            new_cycle = st.selectbox(
                "Billing Cycle",
                cycles,
                index=cycles.index(selected["billing_cycle"])
            )

            categories = [
                "Entertainment",
                "Productivity",
                "Education",
                "Cloud Storage",
                "Fitness",
                "Finance",
                "Other"
            ]

            new_category = st.selectbox(
                "Category",
                categories,
                index=categories.index(selected["category"])
            )

            new_renewal = st.date_input(
                "Renewal Date",
                value=selected["next_renewal"]
            )

            usage_options = [
                "Daily",
                "Weekly",
                "Rarely",
                "Never"
            ]

            new_usage = st.selectbox(
                "Usage",
                usage_options,
                index=usage_options.index(selected["usage"])
            )

            update_button = st.form_submit_button(
                "💾 Update Subscription"
            )

            if update_button:

                if not new_name.strip() or new_amount <= 0:
                    st.error("Enter a valid name and amount.")

                else:
                    update_subscription(
                        selected_id,
                        new_name.strip(),
                        new_amount,
                        new_cycle,
                        new_category,
                        new_renewal,
                        new_usage
                    )

                    st.success("Subscription updated!")
                    st.rerun()

        st.divider()

        st.subheader("🗑️ Delete Subscription")

        confirm_delete = st.checkbox(
            "I confirm that I want to delete this subscription."
        )

        if st.button("Delete Subscription"):

            if confirm_delete:
                delete_subscription(selected_id)
                st.success("Subscription deleted!")
                st.rerun()
            else:
                st.warning("Confirm deletion first.")

        st.divider()

        st.subheader("📥 Export Subscription Data")

        csv = df.to_csv(index=False)

        st.download_button(
            "Download CSV",
            data=csv,
            file_name="subtrack_subscriptions.csv",
            mime="text/csv"
        )


# =====================================
# SAVINGS ANALYZER
# =====================================

elif page == "💰 Savings Analyzer":

    st.title("💰 Smart Savings Analyzer")

    if df.empty:
        st.info("Add subscriptions to analyze savings.")

    else:

        unused = df[
            df["usage"].isin(["Rarely", "Never"])
        ]

        monthly_savings = unused["monthly_cost"].sum()
        yearly_savings = monthly_savings * 12

        col1, col2 = st.columns(2)

        col1.metric(
            "Potential Monthly Savings",
            currency(monthly_savings)
        )

        col2.metric(
            "Potential Yearly Savings",
            currency(yearly_savings)
        )

        st.divider()

        st.subheader("🔍 Subscription Waste Detector")

        if unused.empty:
            st.success(
                "Great! No subscriptions are marked "
                "as rarely or never used."
            )

        else:
            st.warning(
                f"You have {len(unused)} subscriptions "
                "that may be worth reviewing."
            )

            st.dataframe(
                unused[
                    ["name", "monthly_cost", "usage"]
                ],
                use_container_width=True,
                hide_index=True
            )

        st.divider()

        st.subheader("🧠 Smart Financial Insights")

        category_spending = df.groupby(
            "category"
        )["monthly_cost"].sum()

        largest_category = category_spending.idxmax()

        largest_amount = category_spending.max()

        total = df["monthly_cost"].sum()

        percentage = (largest_amount / total) * 100

        st.info(
            f"📊 {largest_category} accounts for "
            f"{percentage:.1f}% of your monthly "
            "subscription spending."
        )

        if monthly_savings > 0:
            st.info(
                f"💡 Reviewing rarely used subscriptions "
                f"could save approximately "
                f"{currency(yearly_savings)} annually."
            )

        st.caption(
            "Savings are estimates based on your "
            "self-reported usage. Actual savings "
            "depend on cancellation terms."
        )


# =====================================
# RENEWAL CALENDAR
# =====================================
# =====================================
# AI SPENDING ANALYZER
# =====================================

elif page == "🤖 AI Spending Analyzer":

    st.title("🤖 Smart Spending Analyzer")

    st.caption(
        "Personalized insights to help you "
        "understand your subscription expenses."
    )

    if df.empty:
        st.info(
            "Add subscriptions to generate insights."
        )

    else:

        insights, score = analyze_spending(df)

        st.subheader("🎯 Subscription Health Score")

        col1, col2 = st.columns([1, 2])

        with col1:

            st.metric(
                "Health Score",
                f"{score}/100"
            )

        with col2:

            st.progress(score / 100)

            if score >= 80:
                st.success(
                    "Your subscriptions appear "
                    "well utilized."
                )

            elif score >= 50:
                st.warning(
                    "Some subscriptions may "
                    "need reviewing."
                )

            else:
                st.error(
                    "A significant portion of your "
                    "subscription spending may "
                    "be underutilized."
                )

        st.caption(
            "This score is an illustrative usage "
            "metric, not an official financial "
            "health assessment."
        )

        st.divider()

        st.subheader("🧠 Personalized Insights")

        for insight in insights:
            st.info(insight)

        st.divider()

        st.subheader("💰 Potential Savings")

        unused = df[
            df["usage"].isin(["Rarely", "Never"])
        ]

        monthly_savings = unused["monthly_cost"].sum()

        col1, col2 = st.columns(2)

        col1.metric(
            "Monthly Savings Opportunity",
            currency(monthly_savings)
        )

        col2.metric(
            "Annual Savings Opportunity",
            currency(monthly_savings * 12)
        )

        st.divider()

        st.subheader("📊 Subscription Usage")

        usage_data = (
            df.groupby("usage")
            .size()
            .reset_index(name="Count")
        )

        fig = px.pie(
            usage_data,
            names="usage",
            values="Count",
            hole=0.5
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0B1120",
            plot_bgcolor="#0B1120"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.caption(
            "Insights are generated using "
            "rule-based financial analysis, "
            "not a generative AI model."
        )
        # =====================================
# BANK STATEMENT ANALYZER
# =====================================

elif page == "🏦 Bank Statement Analyzer":

    st.title("🏦 Bank Statement Analyzer")

    st.write(
        "Upload a bank statement to automatically "
        "detect recurring subscription payments."
    )

    uploaded_file = st.file_uploader(
        "Upload Bank Statement (CSV)",
        type=["csv"]
    )

    if uploaded_file is not None:

        try:
            transactions = pd.read_csv(uploaded_file)

            st.success("Bank statement uploaded successfully!")

            st.subheader("Transaction Preview")

            st.dataframe(
                transactions.head(10),
                use_container_width=True
            )

            detected = detect_subscriptions(transactions)

            st.subheader("Detected Subscriptions")

            if detected.empty:

                st.warning(
                    "No recurring subscriptions detected."
                )

            else:

                st.success(
                    f"Found {len(detected)} possible "
                    "recurring subscriptions!"
                )

                st.dataframe(
                    detected,
                    use_container_width=True
                )

                monthly_total = detected[
                    "Estimated Monthly Cost"
                ].sum()

                col1, col2 = st.columns(2)

                col1.metric(
                    "Monthly Recurring Expenses",
                    f"₹{monthly_total:,.2f}"
                )

                col2.metric(
                    "Estimated Annual Expenses",
                    f"₹{monthly_total * 12:,.2f}"
                )

                st.info(
                    "These results are estimates based "
                    "on recurring transaction patterns. "
                    "Review them before adding subscriptions."
                )

        except (ValueError, UnicodeError, pd.errors.ParserError) as e:
            st.error(f"Error processing statement: {e}")
            
elif page == "📅 Renewal Calendar":

    st.title("📅 Upcoming Subscription Renewals")

    if df.empty:
        st.info("No subscriptions found.")

    else:

        renewals = df.sort_values(
            "days_remaining"
        )

        for _, row in renewals.iterrows():

            days = row["days_remaining"]

            col1, col2, col3 = st.columns(3)

            col1.write(f"💳 **{row['name']}**")

            col2.write(
                row["next_renewal"].strftime("%d %b %Y")
            )

            if days == 0:
                col3.error("Due today")
            elif days <= 7:
                col3.warning(f"In {days} days")
            else:
                col3.success(f"In {days} days")

            st.divider()


# =====================================
# SPENDING FORECAST
# =====================================

elif page == "📈 Spending Forecast":

    st.title("📈 12-Month Spending Forecast")

    if df.empty:
        st.info("Add subscriptions to generate a forecast.")

    else:

        today = date.today()

        forecast_months = [
            add_months(today.replace(day=1), i)
            for i in range(12)
        ]

        forecast = []

        for month_start in forecast_months:

            if month_start.month == 12:
                month_end = date(
                    month_start.year + 1, 1, 1
                ) - timedelta(days=1)
            else:
                month_end = date(
                    month_start.year,
                    month_start.month + 1,
                    1
                ) - timedelta(days=1)

            total = 0

            for _, row in df.iterrows():

                renewal = row["next_renewal"]

                while renewal <= month_end:

                    if renewal >= month_start:
                        total += row["amount"]

                    if row["billing_cycle"] == "Yearly":
                        renewal = add_months(renewal, 12)
                    else:
                        renewal = add_months(renewal, 1)

            forecast.append({
                "Month": month_start.strftime("%b %Y"),
                "Projected Spending": total
            })

        forecast_df = pd.DataFrame(forecast)

        fig = px.bar(
            forecast_df,
            x="Month",
            y="Projected Spending",
            title="Projected Subscription Payments",
            color="Projected Spending",
            color_continuous_scale="Blues"
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0B1120",
            plot_bgcolor="#0B1120"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.metric(
            "Total Projected Spending (12 Months)",
            currency(
                forecast_df["Projected Spending"].sum()
            )
        )

        st.caption(
            "Forecast assumes subscriptions continue "
            "at their current prices and billing cycles. "
            "It does not account for cancellations "
            "or price changes."
        )


# =====================================
# FOOTER
# =====================================

st.divider()

st.caption(
    "💳 SubTrack | Smart Subscription Manager "
    "| Built with Python & Streamlit"
)