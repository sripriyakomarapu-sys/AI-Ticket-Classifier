import json
from datetime import datetime
import streamlit as st

# ============================================================
# CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AI Customer Support Ticket Assistant",
    page_icon="🎫",
    layout="wide"
)

# ============================================================
# SUPPORT CATEGORIES + BUSINESS RULES
# ============================================================

CATEGORIES = {
    "Payment": {
        "keywords": [
            "payment", "charged", "charge", "deducted",
            "transaction", "card", "upi", "bank", "billing"
        ],
        "subcategories": {
            "Payment deducted / order pending":
                ["deducted", "charged", "pending", "payment"],

            "Payment failed":
                ["failed", "declined", "rejected"],

            "Duplicate charge":
                ["duplicate", "twice", "double charge", "charged twice"],

            "Refund pending":
                ["refund", "refunded", "money back"],

            "Billing question":
                ["bill", "invoice", "billing", "amount"]
        },
        "department": "Payments / Billing",
        "sla": {
            "Critical": "1 hour",
            "High": "4 hours",
            "Medium": "12 hours",
            "Low": "24 hours"
        }
    },

    "Delivery": {
        "keywords": [
            "delivery", "delivered", "shipping",
            "shipment", "courier", "package",
            "parcel", "late", "arrive"
        ],
        "subcategories": {
            "Late delivery":
                ["late", "delayed", "not arrived", "still waiting"],

            "Package not received":
                ["not received", "didn't receive",
                 "never arrived", "missing package"],

            "Damaged package":
                ["damaged", "broken", "torn"],

            "Tracking issue":
                ["tracking", "track", "shipment"]
        },
        "department": "Logistics / Delivery",
        "sla": {
            "Critical": "2 hours",
            "High": "6 hours",
            "Medium": "12 hours",
            "Low": "24 hours"
        }
    },

    "Refund": {
        "keywords": [
            "refund", "money back",
            "reimbursement", "returned money"
        ],
        "subcategories": {
            "Refund pending":
                ["refund pending", "waiting for refund",
                 "refund not received"],

            "Refund request":
                ["want a refund", "request refund", "need refund"],

            "Refund amount issue":
                ["wrong refund", "partial refund",
                 "refund amount"]
        },
        "department": "Refunds / Billing",
        "sla": {
            "Critical": "2 hours",
            "High": "6 hours",
            "Medium": "24 hours",
            "Low": "48 hours"
        }
    },

    "Account Access": {
        "keywords": [
            "login", "log in", "password",
            "account", "locked", "otp",
            "verification", "sign in", "access"
        ],
        "subcategories": {
            "Cannot log in":
                ["login", "log in", "sign in", "can't access"],

            "Password reset":
                ["password", "reset password", "forgot password"],

            "Account locked":
                ["locked", "blocked"],

            "OTP / verification":
                ["otp", "verification code", "verify"]
        },
        "department": "Account Support",
        "sla": {
            "Critical": "1 hour",
            "High": "4 hours",
            "Medium": "12 hours",
            "Low": "24 hours"
        }
    },

    "Technical": {
        "keywords": [
            "error", "bug", "crash",
            "not working", "broken",
            "technical", "app", "website",
            "server", "slow"
        ],
        "subcategories": {
            "Application error":
                ["error", "crash", "app", "website"],

            "Feature not working":
                ["not working", "doesn't work", "broken"],

            "Performance issue":
                ["slow", "loading", "timeout"]
        },
        "department": "Technical Support",
        "sla": {
            "Critical": "1 hour",
            "High": "4 hours",
            "Medium": "12 hours",
            "Low": "24 hours"
        }
    },

    "Order": {
        "keywords": [
            "order", "purchase",
            "cart", "item", "product"
        ],
        "subcategories": {
            "Order status":
                ["order status", "order pending"],

            "Order change":
                ["change order", "modify order", "cancel order"],

            "Product issue":
                ["wrong item", "missing item", "incorrect item"]
        },
        "department": "Order Support",
        "sla": {
            "Critical": "2 hours",
            "High": "6 hours",
            "Medium": "12 hours",
            "Low": "24 hours"
        }
    },

    "Other": {
        "keywords": [],
        "subcategories": {
            "General enquiry": []
        },
        "department": "General Support",
        "sla": {
            "Critical": "2 hours",
            "High": "8 hours",
            "Medium": "24 hours",
            "Low": "48 hours"
        }
    }
}

# ============================================================
# DETECTION KEYWORDS
# ============================================================

POSITIVE_WORDS = [
    "thank", "thanks", "happy",
    "great", "good", "appreciate",
    "satisfied"
]

NEGATIVE_WORDS = [
    "angry", "bad", "terrible",
    "frustrated", "disappointed",
    "unhappy", "worst",
    "annoyed", "upset"
]

URGENT_WORDS = [
    "urgent", "immediately",
    "asap", "right now",
    "emergency", "critical",
    "cannot wait", "today"
]

IMPACT_WORDS = [
    "business", "customers",
    "revenue", "sales",
    "production", "deadline",
    "vip", "important"
]

SECURITY_WORDS = [
    "hacked", "fraud",
    "stolen", "unauthorized",
    "account takeover", "scam"
]

# ============================================================
# CATEGORY DETECTION
# ============================================================

def detect_category(text):

    text = text.lower()

    scores = {}

    for category, data in CATEGORIES.items():

        score = 0

        for keyword in data["keywords"]:

            if keyword in text:
                score += 1

        scores[category] = score

    best_category = max(scores, key=scores.get)

    if scores[best_category] == 0:

        return "Other", 0, scores

    return (
        best_category,
        scores[best_category],
        scores
    )


# ============================================================
# SUB CATEGORY
# ============================================================

def detect_subcategory(text, category):

    text = text.lower()

    subcategories = CATEGORIES[category]["subcategories"]

    best_subcategory = "General enquiry"

    best_score = 0

    for subcategory, keywords in subcategories.items():

        score = 0

        for keyword in keywords:

            if keyword in text:
                score += 1

        if score > best_score:

            best_score = score
            best_subcategory = subcategory

    return best_subcategory, best_score


# ============================================================
# SENTIMENT
# ============================================================

def detect_sentiment(text):

    text = text.lower()

    negative = sum(
        1 for word in NEGATIVE_WORDS
        if word in text
    )

    positive = sum(
        1 for word in POSITIVE_WORDS
        if word in text
    )

    if negative > positive:
        return "Negative"

    if positive > negative:
        return "Positive"

    return "Neutral"


# ============================================================
# PRIORITY
# ============================================================

def determine_priority(
    text,
    customer_type,
    category,
    sentiment
):

    text = text.lower()

    score = 0

    reasons = []

    # Urgency
    if any(word in text for word in URGENT_WORDS):

        score += 3

        reasons.append(
            "Urgent language detected"
        )

    # Security
    if any(word in text for word in SECURITY_WORDS):

        score += 4

        reasons.append(
            "Security/fraud risk detected"
        )

    # Business impact
    if any(word in text for word in IMPACT_WORDS):

        score += 2

        reasons.append(
            "Business/customer impact detected"
        )

    # Sentiment
    if sentiment == "Negative":

        score += 1

        reasons.append(
            "Negative customer sentiment"
        )

    # VIP
    if customer_type == "VIP":

        score += 2

        reasons.append(
            "VIP customer"
        )

    # Extra payment/account security risk
    if (
        category in ["Payment", "Account Access"]
        and any(
            word in text
            for word in SECURITY_WORDS
        )
    ):

        score += 2

        reasons.append(
            "High-risk payment/account issue"
        )

    # Final priority
    if score >= 6:

        priority = "Critical"

    elif score >= 4:

        priority = "High"

    elif score >= 2:

        priority = "Medium"

    else:

        priority = "Low"

    return priority, reasons


# ============================================================
# BUSINESS IMPACT
# ============================================================

def determine_impact(text, customer_type):

    text = text.lower()

    if any(
        word in text
        for word in SECURITY_WORDS
    ):

        return "High — security or financial risk"

    if (
        customer_type == "VIP"
        or any(
            word in text
            for word in IMPACT_WORDS
        )
    ):

        return "High — customer/business impact"

    if any(
        word in text
        for word in [
            "cannot",
            "unable",
            "blocked",
            "failed",
            "not received"
        ]
    ):

        return "Medium — service/transaction blocked"

    return "Low — limited impact"


# ============================================================
# INTERNAL ACTION
# ============================================================

def get_internal_action(category):

    actions = {

        "Payment":
            "Verify payment transaction, reconcile payment with order, and check for duplicate or failed transactions.",

        "Delivery":
            "Check shipment tracking, delivery status, and courier exception details.",

        "Refund":
            "Verify refund eligibility, refund transaction status, and processing timeline.",

        "Account Access":
            "Verify account status and authentication issues. Follow account-security checks.",

        "Technical":
            "Reproduce the issue, check service health/error logs, and identify a workaround.",

        "Order":
            "Verify order details, inventory/order state, and requested order changes.",

        "Other":
            "Review the request and route it to the appropriate support queue."
    }

    return actions.get(
        category,
        actions["Other"]
    )


# ============================================================
# CUSTOMER RESPONSE
# ============================================================

def generate_response(
    category,
    priority
):

    if category == "Payment":

        body = (
            "We understand that you are experiencing "
            "an issue with your payment and order status. "
            "Our support team will verify the transaction "
            "and order details."
        )

    elif category == "Delivery":

        body = (
            "We understand your concern about the delivery. "
            "Our support team will check the shipment "
            "and latest delivery status."
        )

    elif category == "Refund":

        body = (
            "We understand your concern about the refund. "
            "Our support team will verify the refund status "
            "and applicable processing timeline."
        )

    elif category == "Account Access":

        body = (
            "We understand that you are having trouble "
            "accessing your account. Our support team will "
            "check the account and verification status."
        )

    elif category == "Technical":

        body = (
            "We understand that you are experiencing "
            "a technical issue. Our support team will "
            "investigate the reported behavior."
        )

    elif category == "Order":

        body = (
            "We understand your concern regarding your order. "
            "Our support team will review the order details "
            "and determine the appropriate next step."
        )

    else:

        body = (
            "Thank you for contacting us. "
            "We have received your request and our support "
            "team will review the details."
        )

    if priority in ["Critical", "High"]:

        closing = (
            "Your ticket has been marked as a high-priority "
            "case for prompt review. We will provide the "
            "next appropriate update."
        )

    else:

        closing = (
            "We appreciate your patience while our team "
            "reviews the case."
        )

    return (
        "Hello,\n\n"
        + body
        + "\n\n"
        + closing
        + "\n\nRegards,\nCustomer Support Team"
    )


# ============================================================
# COMPLETE ANALYSIS
# ============================================================

def analyze_ticket(
    ticket,
    customer_type
):

    category, category_score, all_scores = \
        detect_category(ticket)

    subcategory, subcategory_score = \
        detect_subcategory(
            ticket,
            category
        )

    sentiment = detect_sentiment(ticket)

    priority, priority_reasons = \
        determine_priority(
            ticket,
            customer_type,
            category,
            sentiment
        )

    impact = determine_impact(
        ticket,
        customer_type
    )

    # Multi issue detection
    active_categories = [
        category_name
        for category_name, score
        in all_scores.items()
        if category_name != "Other"
        and score > 0
    ]

    multi_issue = len(active_categories) >= 2

    # Ambiguity detection
    ambiguous = (
        category_score == 0
        or (
            category_score == 1
            and subcategory_score == 0
        )
    )

    # Escalation
    escalation = (
        priority in ["Critical", "High"]
        or any(
            word in ticket.lower()
            for word in SECURITY_WORDS
        )
    )

    if escalation:

        escalation_reason = (
            "High priority or security risk "
            "requires prompt review."
        )

    else:

        escalation_reason = (
            "Standard handling within the defined SLA."
        )

    # Confidence
    if ambiguous:

        confidence = "Low"

    elif multi_issue:

        confidence = (
            "Medium — multiple issues detected"
        )

    else:

        confidence = "High"

    # Response
    response = generate_response(
        category,
        priority
    )

    return {

        "category": category,

        "subcategory": subcategory,

        "sentiment": sentiment,

        "priority": priority,

        "impact": impact,

        "department":
            CATEGORIES[category]["department"],

        "sla":
            CATEGORIES[category]["sla"][priority],

        "escalation":
            "Yes" if escalation else "No",

        "escalation_reason":
            escalation_reason,

        "internal_action":
            get_internal_action(category),

        "confidence":
            confidence,

        "multi_issue":
            multi_issue,

        "ambiguous":
            ambiguous,

        "priority_reasons":
            priority_reasons
            if priority_reasons
            else ["Standard priority rules"],

        "response":
            response
    }


# ============================================================
# STREAMLIT INTERFACE
# ============================================================

st.title(
    "🎫 AI Customer Support Ticket Classifier"
)

st.subheader(
    "Response Assistant"
)

st.caption(
    "Hybrid AI decision-support system using "
    "business rules + optional AI response generation."
)

# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.header("⚙️ Ticket Settings")

    customer_type = st.selectbox(
        "Customer Type",
        [
            "Standard",
            "VIP"
        ]
    )

    response_tone = st.selectbox(
        "Response Tone",
        [
            "Professional",
            "Friendly",
            "Concise"
        ]
    )

    st.divider()

    st.markdown(
        "### 📌 Priority Rules"
    )

    st.write(
        "🔴 Critical — Security/emergency"
    )

    st.write(
        "🟠 High — Urgent/VIP/high impact"
    )

    st.write(
        "🟡 Medium — Service blocked"
    )

    st.write(
        "🟢 Low — Normal request"
    )


# ============================================================
# SAMPLE TICKETS
# ============================================================

sample_tickets = {

    "Payment — deducted but pending":
        "The payment was deducted from my account yesterday, "
        "but my order still shows as pending. I have already "
        "contacted support once and need this resolved urgently.",

    "Delivery — late":
        "My package was supposed to arrive two days ago "
        "and it still has not arrived. Please check the delivery status.",

    "Refund — pending":
        "I returned the product last week but I still have "
        "not received my refund. Please tell me what is happening.",

    "Account — locked":
        "I cannot log in because my account is locked after "
        "several failed attempts. I need access as soon as possible.",

    "Technical — app error":
        "The mobile app crashes whenever I try to open my orders. "
        "This started today and I cannot view my purchases.",

    "Security — unauthorized payment":
        "I see an unauthorized payment on my account. "
        "I did not make this transaction and I think my account "
        "may be compromised.",

    "Ambiguous — multiple issues":
        "My payment was deducted, the order is still pending, "
        "and the app also keeps showing an error when I try to track it."
}


selected_ticket = st.selectbox(
    "🧪 Quick Test Ticket",
    [
        "Custom Ticket"
    ] + list(sample_tickets.keys())
)

if selected_ticket == "Custom Ticket":

    default_text = ""

else:

    default_text = \
        sample_tickets[selected_ticket]


# ============================================================
# INPUT
# ============================================================

ticket = st.text_area(
    "Customer Message / Ticket",
    value=default_text,
    height=180,
    placeholder=(
        "Enter the customer's complaint here..."
    )
)

order_info = st.text_input(
    "Order / Case Information (Optional)",
    placeholder="ORD-10245"
)


# ============================================================
# ANALYZE BUTTON
# ============================================================

if st.button(
    "🔍 Analyze Ticket",
    type="primary",
    use_container_width=True
):

    if not ticket.strip():

        st.error(
            "Please enter a customer ticket."
        )

    else:

        with st.spinner(
            "Analyzing customer ticket..."
        ):

            result = analyze_ticket(
                ticket,
                customer_type
            )

            st.session_state["result"] = result

            st.session_state["ticket"] = ticket

            st.session_state["time"] = \
                datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )


# ============================================================
# DISPLAY RESULTS
# ============================================================

if "result" in st.session_state:

    result = st.session_state["result"]

    st.divider()

    st.header(
        "📊 Internal Classification"
    )

    # First row
    col1, col2, col3, col4 = \
        st.columns(4)

    col1.metric(
        "Category",
        result["category"]
    )

    col2.metric(
        "Sub-category",
        result["subcategory"]
    )

    col3.metric(
        "Priority",
        result["priority"]
    )

    col4.metric(
        "Confidence",
        result["confidence"]
    )

    # Second row
    col1, col2, col3, col4 = \
        st.columns(4)

    col1.metric(
        "Sentiment",
        result["sentiment"]
    )

    col2.metric(
        "Impact",
        result["impact"].split(" — ")[0]
    )

    col3.metric(
        "Department",
        result["department"]
    )

    col4.metric(
        "SLA",
        result["sla"]
    )

    # ========================================================
    # ESCALATION + ACTION
    # ========================================================

    left, right = st.columns(2)

    with left:

        st.subheader(
            "🚨 Escalation"
        )

        st.write(
            "**Required:** "
            + result["escalation"]
        )

        st.write(
            "**Reason:** "
            + result["escalation_reason"]
        )

        st.subheader(
            "🧠 Priority Reasoning"
        )

        for reason in \
            result["priority_reasons"]:

            st.write(
                "• " + reason
            )

    with right:

        st.subheader(
            "🛠️ Recommended Internal Action"
        )

        st.info(
            result["internal_action"]
        )

        if result["multi_issue"]:

            st.warning(
                "Multiple issues detected. "
                "Human verification is recommended."
            )

        if result["ambiguous"]:

            st.warning(
                "Ticket is ambiguous. "
                "Confidence has been reduced."
            )

    # ========================================================
    # CUSTOMER RESPONSE
    # ========================================================

    st.divider()

    st.header(
        "💬 Customer-Facing Response"
    )

    st.text_area(
        "Generated Response",
        value=result["response"],
        height=220
    )

    # ========================================================
    # EXPORT
    # ========================================================

    report = {

        "ticket":
            st.session_state["ticket"],

        "customer_type":
            customer_type,

        "analysis":
            result,

        "generated_at":
            st.session_state["time"]
    }

    st.download_button(

        "⬇️ Export Analysis as JSON",

        data=json.dumps(
            report,
            indent=4
        ),

        file_name="ticket_analysis.json",

        mime="application/json"
    )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "AI Customer Support Ticket Classifier & Response Assistant "
    "| Hybrid rule-based + AI-ready architecture"
)