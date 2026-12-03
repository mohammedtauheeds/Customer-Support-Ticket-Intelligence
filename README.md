# Customer Support Ticket Intelligence

An AI-powered customer support system that automates ticket classification, prioritization, summarization, knowledge retrieval, response generation, ticket management, and support analytics.

---

## 1. Project Overview

Customer Support Ticket Intelligence is an AI-powered application designed to improve the efficiency of customer support operations by automating the processing and analysis of support tickets.

The system analyzes customer-submitted tickets using machine learning and natural language processing techniques. It classifies tickets into categories, predicts their priority, masks personally identifiable information (PII), generates concise summaries, retrieves relevant knowledge base articles, and generates suggested responses.

The project also includes a dashboard and REST API for ticket submission, ticket management, and analytical insights into ticket trends, service-level agreement (SLA) performance, customer issues, and potential network-related spikes.

---

## 2. Problem Statement

Customer support teams often receive a large volume of tickets related to billing, connectivity, service interruptions, plan changes, and other customer issues.

Manually reviewing, categorizing, prioritizing, and responding to these tickets can be time-consuming. Delays in identifying urgent issues may affect customer satisfaction and service quality.

This project addresses these challenges by developing an intelligent ticket-processing system that automates key support operations and provides analytical insights to assist support teams in decision-making.

---

## 3. Project Objectives

- Automate customer support ticket classification.
- Predict ticket priority levels: High, Medium, and Low.
- Protect sensitive customer information through PII masking.
- Generate concise ticket summaries.
- Retrieve relevant knowledge base information using Retrieval-Augmented Generation (RAG).
- Generate knowledge-based suggested customer responses.
- Provide ticket submission and management capabilities through an API.
- Store and manage ticket information using a database.
- Visualize ticket trends and support performance through a dashboard.
- Analyze SLA compliance and potential network-related ticket spikes.
- Discover recurring customer issues using topic discovery techniques.

---

## 4. Key Features

### 4.1 Ticket Classification

Machine learning models automatically classify customer support tickets based on their text content.

The system predicts:

- **Category:** Identifies the type of customer issue.
- **Priority:** Assigns High, Medium, or Low priority.

The classification system uses TF-IDF text features and Logistic Regression.

### 4.2 Priority Prediction

Tickets are assigned priority levels to help support teams identify issues that may require faster attention.

Priority levels:

| Priority | Description |
|---|---|
| High | Urgent or critical customer issues requiring prompt attention |
| Medium | Issues requiring attention within a normal support timeframe |
| Low | Non-urgent issues that can be handled within a longer timeframe |

### 4.3 PII Masking

The system detects and masks personally identifiable information before further ticket processing.

Currently supported masking includes:

- Email addresses
- Phone numbers

This helps reduce the exposure of sensitive customer information during automated processing.

### 4.4 Ticket Summarization

The summarization component generates concise summaries of customer tickets.

This helps support agents understand the customer's problem quickly without having to read the entire ticket.

### 4.5 Knowledge Base Retrieval (RAG)

The system uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from a knowledge base.

The knowledge base contains support articles that are converted into searchable chunks and stored using FAISS embeddings.

When a ticket is processed:

1. The ticket content is used as a search query.
2. Relevant knowledge base chunks are retrieved.
3. Retrieved information is used to support response generation.

### 4.6 Suggested Reply Generation

The system generates suggested responses using retrieved knowledge base information and predefined safety rules.

The generated response is intended to assist support agents and can be reviewed before being sent to customers.

### 4.7 Ticket Management

The application supports ticket management operations, including:

- Ticket submission
- Ticket storage
- Ticket retrieval
- Ticket detail viewing
- Status updates

Ticket statuses include:

- Open
- In Progress
- Resolved

### 4.8 Analytics Dashboard

The dashboard provides visual insights into customer support operations.

It includes:

- Ticket overview
- Ticket management
- SLA analytics
- Ticket trends
- Network spike analysis
- Topic discovery
- City analysis
- Ticket explorer

---

## 5. System Workflow

The system follows an automated ticket-processing workflow.

```text
Customer Submits Ticket
          |
          v
     Ticket Input
          |
          v
      PII Masking
          |
          v
 Machine Learning Classification
          |
     +----+----+
     |         |
     v         v
  Category   Priority
     |         |
     +----+----+
          |
          v
 Ticket Summarization
          |
          v
 Knowledge Base Retrieval
          |
          v
 Suggested Reply Generation
          |
          v
 Alert Flag Generation
          |
          v
 Database Storage
          |
          v
 API and Dashboard
          |
          v
 Ticket Management & Analytics
```

---

## 6. Machine Learning Approach

### Text Preprocessing

Ticket text is processed and prepared for machine learning classification.

### TF-IDF

Term Frequency-Inverse Document Frequency (TF-IDF) converts textual ticket information into numerical feature representations that can be used by machine learning models.

### Logistic Regression

Logistic Regression is used for text classification.

The classification system predicts:

- Ticket category
- Ticket priority

### Classification Workflow

1. Input ticket subject and body.
2. Preprocess ticket text.
3. Convert text into TF-IDF features.
4. Pass features to the trained classification model.
5. Predict category and priority.
6. Return classification results.

---

## 7. Model Evaluation

### Category Classification

The category classification model achieved the following performance:

| Metric | Result |
|---|---:|
| Accuracy | 93.69% |
| Macro F1-score | 0.93 |
| Weighted F1-score | 0.94 |

The category classification model achieved the project's target macro F1-score of 0.85.

### Priority Classification

Priority classification is more challenging because the priority labels are less easily distinguished by ticket text alone.

Priority classification performance is approximately 49–50% accuracy, with a High-priority recall of approximately 59–60%.

| Metric | Approximate Result |
|---|---:|
| Accuracy | 49–50% |
| High Priority Recall | 59–60% |
| Target High Priority Recall | 90% |

The High-priority recall target has not yet been achieved. Priority classification requires further improvement before it can be relied upon for critical support decisions.

---

## 8. PII Masking

The PII masking component helps protect sensitive information within support ticket text.

The current implementation detects and masks:

| PII Type | Masking |
|---|---|
| Email address | Masked |
| Phone number | Masked |

The masking component has been tested with five test cases, and all five passed.

---

## 9. Ticket Summarization

The ticket summarization module produces concise summaries of customer issues.

The generated summary helps support teams:

- Understand customer problems quickly.
- Reduce the time required to review long ticket descriptions.
- Improve ticket handling efficiency.
- Support faster decision-making.

---

## 10. Knowledge Base and RAG

The project implements a Retrieval-Augmented Generation workflow for knowledge-based support response generation.

### Knowledge Base Processing

- Knowledge base articles are loaded.
- Articles are divided into chunks.
- Text embeddings are generated.
- Embeddings are stored in a FAISS index.
- Relevant chunks are retrieved when a ticket is processed.

### Retrieval Process

The ticket content is used to search the knowledge base.

The system retrieves relevant articles and provides the information to the response-generation component.

This helps generate responses grounded in available support knowledge rather than relying entirely on unsupported answers.

---

## 11. AI Reply Generation

The reply-generation component produces suggested responses for customer support tickets.

The response-generation workflow:

1. Receives the processed ticket.
2. Uses the ticket content and classification context.
3. Retrieves relevant knowledge base information.
4. Generates a suggested response.
5. Applies predefined response safety rules.
6. Returns the suggested reply for review.

The generated replies are suggestions and are not intended to replace human support judgment.

---

## 12. Alert Flags

The integration pipeline generates alert flags for tickets requiring additional attention.

Examples include:

- High-priority tickets
- Low-confidence classifications
- Other conditions configured within the processing pipeline

These flags help identify tickets that may need manual review.

---

## 13. API

The project uses FastAPI to provide REST API functionality for ticket processing and management.

### API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Returns API status information |
| GET | `/health` | Checks API health |
| POST | `/tickets` | Submits and processes a new ticket |
| GET | `/tickets` | Retrieves stored tickets |
| PATCH | `/tickets/{ticket_id}/status` | Updates a ticket's status |

### POST `/tickets`

Submits a ticket to the system.

The API processes the ticket through the integrated pipeline, which performs classification, summarization, knowledge retrieval, suggested reply generation, and alert flag generation.

The processed ticket is then saved to the database.

### GET `/tickets`

Retrieves tickets stored in the database.

### PATCH `/tickets/{ticket_id}/status`

Updates the status of an existing ticket.

Supported statuses:

- Open
- In Progress
- Resolved

### API Documentation

FastAPI provides interactive API documentation through Swagger UI.

When the API server is running:

**Swagger UI:** `http://127.0.0.1:8000/docs`

---

## 14. Database

The project uses SQLite for ticket storage.

Ticket information includes:

| Field | Description |
|---|---|
| ID | Unique ticket identifier |
| Customer Name | Customer's name |
| Customer Email | Customer's email |
| Subject | Ticket subject |
| Description | Ticket description |
| Category | Predicted ticket category |
| Priority | Predicted priority |
| Summary | Generated ticket summary |
| Suggested Reply | AI-generated suggested response |
| Status | Current ticket status |
| Created At | Ticket creation timestamp |

The database supports ticket storage, retrieval, and status management.

---

## 15. Dashboard

The project includes a Streamlit dashboard that provides a graphical interface for ticket processing, management, and analytics.

### Dashboard Modules

#### Overview

Provides a high-level view of customer support operations.

Includes:

- Total tickets
- First-response SLA compliance
- Resolution SLA compliance
- Overall SLA compliance
- SLA-breached tickets
- Potential network spike days
- Discovered topics
- Monthly ticket volume

#### Ticket Management

Allows support teams to:

- View submitted tickets
- Expand ticket details
- Review summaries
- View suggested replies
- Update ticket status

#### SLA Analytics

Provides priority-wise SLA performance and response/resolution time analysis.

#### Ticket Trends

Visualizes ticket volume over time.

#### Network Spikes

Identifies potential abnormal increases in network-related support tickets.

The detected spikes are statistical indicators and do not independently confirm an actual network outage.

#### Topic Discovery

Uses topic discovery techniques to identify recurring themes within customer support tickets.

#### City Analysis

Analyzes ticket distribution across cities.

#### Ticket Explorer

Allows users to explore and search through ticket records.

---

## 16. Dataset Analytics

The project analyzes **10,815 customer support tickets**.

### SLA Performance

| SLA Metric | Compliance |
|---|---:|
| First Response SLA | 95.17% |
| Resolution SLA | 82.92% |
| Overall SLA | 78.92% |

### SLA Breaches

| Metric | Result |
|---|---:|
| Total Tickets | 10,815 |
| Tickets meeting both SLAs | 8,535 |
| Tickets breaching at least one SLA | 2,280 |

### Average Ticket Handling Times

| Metric | Average |
|---|---:|
| First Response Time | 40.75 minutes |
| Resolution Time | 20.33 hours |

### Priority-wise SLA Analysis

| Priority | First Response Compliance | Resolution Compliance | Overall Compliance |
|---|---:|---:|---:|
| High | 90.22% | 91.25% | 82.54% |
| Medium | 95.10% | 74.40% | 70.69% |
| Low | 100.00% | 88.45% | 88.45% |

Medium-priority tickets show comparatively lower resolution SLA compliance, indicating an area where support operations may benefit from further investigation.

---

## 17. Network Spike Detection

The project includes an analytical component for identifying potential network-related ticket spikes.

The system analyzes ticket volumes over time to detect abnormal increases in network-related issues.

Potential spikes can help identify dates that may require further investigation.

These findings represent statistical anomalies in ticket volume and should not be interpreted as confirmed service outages without additional evidence.

---

## 18. Topic Discovery

Topic discovery is used to identify recurring customer issues and themes across support tickets.

The dashboard presents discovered topics to help understand common problems, identify patterns, and support operational decision-making.

---

## 19. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Pandas | Data processing and analysis |
| Scikit-learn | Machine learning and text classification |
| TF-IDF | Text feature extraction |
| Logistic Regression | Ticket classification |
| Sentence Transformers | Text embedding generation |
| FAISS | Vector similarity search |
| Streamlit | Interactive dashboard |
| FastAPI | REST API |
| SQLite | Database storage |
| Plotly | Interactive visualizations |

---

## 20. Project Structure

```text
Customer-Support-Ticket-Intelligence/
│
├── 01_initial_data/
│   └── Dataset files
│
├── 02_evaluation/
│   └── Evaluation results
│
├── 03_database/
│   ├── database.py
│   └── tickets.db
│
├── 04_source_code/
│   ├── analytics/
│   ├── classification/
│   ├── integration/
│   ├── api/
│   ├── dashboard/
│   ├── pii_masking/
│   ├── summarization/
│   ├── rag/
│   └── reply_generation/
│
├── README.md
└── requirements.txt
```

*Note: The directory structure shown above represents the main project organization. Refer to the actual repository for the complete file structure.*

---

## 21. Installation and Setup

### Prerequisites

- Python 3.10 or compatible version
- pip
- Git (optional, for cloning the repository)

### Step 1: Clone the Repository

```bash
git clone <repository-url>
```

Navigate to the project folder:

```bash
cd Customer-Support-Ticket-Intelligence
```

### Step 2: Create a Virtual Environment

On Windows:

```bash
python -m venv .venv
```

### Step 3: Activate the Virtual Environment

PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 22. How to Run the Project

The project consists of an API server and a Streamlit dashboard.

Both must be started separately.

### Start the FastAPI Server

Open a terminal in the project root and run:

```bash
uvicorn api.main:app --reload --app-dir 04_source_code
```

The API server will be available at:

`http://127.0.0.1:8000`

### Start the Streamlit Dashboard

Open a second terminal in the project root.

Activate the virtual environment if it is not already activated:

```powershell
.\.venv\Scripts\Activate.ps1
```

Run the dashboard:

```bash
streamlit run 04_source_code/dashboard/app.py
```

The dashboard will be available at:

`http://localhost:8501`

### Application URLs

| Component | URL |
|---|---|
| Streamlit Dashboard | http://localhost:8501 |
| FastAPI | http://127.0.0.1:8000 |
| API Health Check | http://127.0.0.1:8000/health |
| Swagger UI | http://127.0.0.1:8000/docs |

---

## 23. Usage Instructions

### Submit a Ticket

1. Open the Streamlit dashboard.
2. Navigate to ticket submission.
3. Enter customer and ticket details.
4. Submit the ticket.
5. Review the predicted category and priority.
6. Review the generated summary.
7. Review the suggested response and alert flags.

### Manage Tickets

1. Navigate to Ticket Management.
2. Select or expand a ticket.
3. Review its details.
4. Update its status.
5. View the updated ticket in the corresponding status category.

### Analyze Support Operations

Use the dashboard modules to explore:

- SLA performance
- Ticket volume trends
- Network-related spikes
- Topic discovery
- City-wise ticket distribution
- Individual ticket records

---

## 24. Limitations

- Priority classification performance is lower than category classification performance.
- The High-priority recall target has not yet been achieved.
- Classification predictions may be incorrect and require human review.
- PII masking currently focuses on email addresses and phone numbers.
- Suggested replies depend on the retrieved knowledge base content.
- Network spike detection identifies statistical anomalies, not confirmed outages.
- Generated summaries and responses may require verification before use.
- The application is a prototype and may require additional testing before production deployment.

---

## 25. Future Enhancements

- Improve priority classification accuracy.
- Increase High-priority recall.
- Explore advanced transformer-based text classification models.
- Expand PII detection capabilities.
- Improve knowledge base coverage.
- Enhance response generation quality.
- Add authentication and role-based access control.
- Improve production monitoring and logging.
- Introduce additional operational analytics.
- Integrate with real-world customer support platforms.

---

## 26. Conclusion

Customer Support Ticket Intelligence combines machine learning, natural language processing, knowledge retrieval, API integration, database management, and dashboard analytics into a unified customer support solution.

The system automates key ticket-processing tasks and provides analytical insights into support operations, helping support teams organize customer issues, understand recurring problems, monitor service performance, and make more informed decisions.

The project demonstrates the practical application of AI and data analytics to customer support automation.

---

## Author

**Customer Support Ticket Intelligence**  
Final Project

---

# Staff Portal Upgrade (team-based workspace)

This version adds a modern Streamlit staff portal with staff-ID/password sign-in, team-scoped ticket queues, admin ticket routing, staff account management, and an SQLite database. Existing classification, summarization, knowledge-base reply generation, and analytics modules are retained.

## First-time setup (Windows PowerShell)

Run these commands from the project root (the folder containing `requirements.txt`):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

The SQLite database is created automatically at `03_database/support_tickets.db`. On first launch, the supplied `01_initial_data/cleaned ticket24-25.csv` historical tickets are imported once. The import does not copy customer names or email addresses from that historical file; it stores the customer reference, ticket text, category, priority, status and routing fields.

## Start the application

Open **two terminals**, activate the same `.venv` in each, and make sure both terminals are in the project root.

Terminal 1 — AI API:

```powershell
uvicorn api.main:app --reload --app-dir 04_source_code
```

Terminal 2 — staff dashboard:

```powershell
streamlit run 04_source_code/dashboard/app.py
```

Open `http://localhost:8501`.

The dashboard's ticket queue reads from SQLite and enforces team scope in its database queries. The unauthenticated API no longer exposes a list-all-tickets or status-update endpoint. New ticket intake continues to use the existing AI API pipeline.

## Initial demo sign-in accounts

These accounts are created only when the staff table is empty. Sign in with a Staff ID and password:

| Role / team | Staff ID | Initial password |
|---|---|---|
| Administrator | `ADM001` | `Admin@12345` |
| No Internet Team | `NIN001` | `Team@12345` |
| Slow Internet Team | `SLW001` | `Team@12345` |
| Payment Team | `PAY001` | `Team@12345` |
| Billing Team | `BIL001` | `Team@12345` |
| Device Support Team | `DEV001` | `Team@12345` |
| Field Service Team | `FLD001` | `Team@12345` |

**Important:** These are demo credentials for local evaluation. Change the administrator password immediately from **My Profile** and replace all demo passwords before any real staff use. Do not expose this local demo application to the public internet as-is.

## Ticket routing

The predicted category determines the default team:

| Predicted category | Team |
|---|---|
| No Internet / Connection Down | No Internet Team |
| Slow Speed | Slow Internet Team |
| Payment Failure | Payment Team |
| Billing Dispute | Billing Team |
| Router / Device Issue | Device Support Team |
| New Connection | New Connection Team |
| Relocation / Shifting | Field Service Team |
| Technician Complaint | Field Service Team |
| Plan Change / Upgrade | Account Support Team |
| Disconnection Request | Account Support Team |
| Static IP / Business | Business Support Team |
| OTT / Add-on Services | Account Support Team |
| Other / unrecognised category | General Support Team |

Staff accounts see only tickets assigned to their own team and can update the status of those tickets. Administrators can view all tickets, reassign tickets, and create or deactivate staff accounts.

## Production deployment note

This is a local project/demo implementation. Before real company deployment, use HTTPS, managed secrets, secure password-reset and account-recovery processes, audit logs, database backups, session expiry, rate limiting, and a production-grade identity provider/database. The initial demo credentials must not be used in production.
