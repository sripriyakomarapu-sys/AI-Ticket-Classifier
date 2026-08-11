# AI Customer Support Ticket Classifier & Response Assistant

## Project Objective

This project converts an unstructured customer support complaint into structured operational information and generates an appropriate customer-facing response.

## Workflow

Customer Ticket
↓
Text Understanding
↓
Issue Classification
↓
Sentiment Analysis
↓
Business Impact
↓
Priority
↓
Department Routing
↓
SLA
↓
Escalation
↓
Internal Action
↓
Customer Response

## Input Design

Required:
- Customer message

Optional:
- Customer type
- Order/case information
- Response tone
- Available support categories

## Output

The system generates:

- Category
- Sub-category
- Sentiment
- Priority
- Business impact
- Responsible department
- SLA
- Escalation requirement
- Escalation reason
- Internal action
- Confidence
- Customer-facing response

## Priority Logic

Critical:
Security risks, emergencies and severe business impact.

High:
Urgent requests, VIP customers and high-impact cases.

Medium:
Service or transaction problems.

Low:
Normal requests and general enquiries.

## Edge Cases

### Ambiguous Ticket

When there is insufficient information to confidently classify the issue, the system marks confidence as Low and recommends human review.

### Multi-Issue Ticket

When multiple categories are detected, the system flags the ticket for human verification.

### Security Issue

Fraud, unauthorized payment, hacking or account takeover keywords increase priority and trigger escalation.

## AI Design

The system follows a hybrid approach.

Deterministic rules are used for:
- Priority
- SLA
- Routing
- Escalation

AI can be used for:
- Understanding customer language
- Generating natural customer responses

This reduces hallucination and makes business decisions predictable and auditable.

## Installation

```bash
pip install -r requirements.txt