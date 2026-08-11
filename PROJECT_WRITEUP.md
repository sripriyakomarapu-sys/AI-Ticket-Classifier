# Project 2 — AI Customer Support Ticket Classifier & Response Assistant

## 1. Objective

The objective of this project is to convert an unstructured customer complaint into structured operational information and generate a suitable customer-facing response.

## 2. Input Design

The system accepts:

- Customer message
- Customer type
- Order/case information
- Response tone

The customer message is the primary required input.

## 3. Decision / Analysis Logic

The system analyzes the ticket in multiple stages:

1. Category classification
2. Sub-category classification
3. Sentiment detection
4. Business impact assessment
5. Priority determination
6. Department routing
7. SLA determination
8. Escalation decision
9. Confidence assessment

## 4. Priority Logic

Priority is determined using business rules.

Urgent language increases priority.

Security/fraud issues receive high priority.

VIP customers receive additional priority.

Negative sentiment contributes to priority but does not automatically determine severity.

## 5. Sentiment vs Severity

Sentiment represents the customer's emotional state.

Severity represents the operational/business impact.

For example, an angry customer with a simple information request can have negative sentiment but low severity.

## 6. Generation Logic

After classification, the system generates a customer-facing response.

The response uses the classification result so that the generated message is relevant to the issue.

The system avoids promising refunds, deadlines or resolutions that are not confirmed.

## 7. Validation and Edge Cases

### Ambiguous tickets

If insufficient information is available, confidence is reduced and human review is recommended.

### Multi-issue tickets

If multiple issue categories are detected, the system flags the ticket for human verification.

### Security issues

Unauthorized payments, fraud and hacking-related keywords trigger escalation.

### VIP customers

VIP customers receive increased priority, but VIP status alone does not automatically make every ticket Critical.

## 8. User-Facing Tool

The Streamlit interface provides:

- Ticket input
- Customer type selection
- Test tickets
- Internal classification
- Priority
- SLA
- Escalation
- Internal action
- Customer response
- JSON export

## 9. Architecture

Customer Ticket
↓
Classification Engine
↓
Decision Engine
↓
Priority + SLA + Escalation
↓
Response Generator
↓
Customer Response

## 10. Future Enhancements

- LLM integration
- CRM integration
- Database storage
- Authentication
- Analytics
- Email notifications
- Real-time SLA monitoring