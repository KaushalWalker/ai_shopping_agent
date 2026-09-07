# 🛍️ AI Shopping Assistant

An **agentic AI shopping assistant** built with LangChain and Groq that can search products, understand user preferences, provide personalized recommendations, and support shopping workflows through tool calling.

The project focuses on building a practical LLM agent rather than a simple chatbot, with **user preference memory, session isolation, guardrails, evaluation, Docker containerization, and AWS deployment**.

---

## 🚀 Features

* 🤖 **Agentic AI** — Uses LangChain tool calling to perform multi-step shopping tasks.
* 🔎 **Product Search** — Searches product data based on user requirements.
* 🎯 **Personalized Recommendations** — Uses stored user preferences such as budget and shopping preferences.
* 🧠 **User Preference Memory** — Stores preferences for personalized interactions.
* 👥 **Session Isolation** — Keeps user interactions separated across sessions.
* 🛡️ **Input Guardrails** — Validates user input before processing.
* 📊 **LLM-as-a-Judge Evaluation** — Evaluates tool-call accuracy and response format.
* 🧪 **Integration Testing** — Tests agent behavior and tool interactions.
* 🐳 **Dockerized** — Application packaged as a Docker container.
* ☁️ **AWS Deployment** — Docker image hosted on Amazon ECR and application deployed on EC2.
* 🔄 **CI/CD** — GitHub Actions automates the application build and deployment workflow.

---

## 🏗️ Architecture

```text
                        ┌─────────────────────┐
                        │      User           │
                        │  Shopping Request   │
                        └──────────┬──────────┘
                                   │
                                   ▼
                        ┌─────────────────────┐
                        │     Streamlit       │
                        │     Web Interface   │
                        └──────────┬──────────┘
                                   │
                                   ▼
                        ┌─────────────────────┐
                        │    LangChain Agent  │
                        │                     │
                        │  Groq LLM + Tools   │
                        └───────┬─────┬───────┘
                                │     │
                   ┌────────────┘     └─────────────┐
                   ▼                                ▼
          ┌─────────────────┐              ┌─────────────────┐
          │ Product Search  │              │ User Preferences│
          │     Tools       │              │    / Memory     │
          └────────┬────────┘              └────────┬────────┘
                   │                                │
                   └────────────┬───────────────────┘
                                ▼
                       ┌──────────────────┐
                       │      SQLite      │
                       │    Database      │
                       └──────────────────┘


                    Evaluation & Quality Layer
                                │
                                ▼
                       ┌──────────────────┐
                       │ LLM-as-a-Judge   │
                       │   Evaluation     │
                       └──────────────────┘


                    Deployment Infrastructure
                                │
                                ▼
              ┌─────────────────────────────────┐
              │          GitHub Actions         │
              │             CI/CD               │
              └────────────────┬────────────────┘
                               │
                               ▼
                       ┌──────────────────┐
                       │      Docker      │
                       └────────┬─────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │    Amazon ECR    │
                       └────────┬─────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │     AWS EC2      │
                       │  Running App     │
                       └──────────────────┘
```

---

## 🧠 How It Works

A typical interaction follows this workflow:

```text
User
  │
  ▼
Shopping request
  │
  ▼
LangChain Agent
  │
  ├── Understands request
  │
  ├── Retrieves user preferences
  │
  ├── Selects appropriate tools
  │
  ├── Searches product data
  │
  ├── Filters/recommends products
  │
  └── Generates response
          │
          ▼
       User
```

The agent can decide which tools are required instead of following a fixed sequence of operations.

---

## 🛠️ Tech Stack

| Category           | Technologies      |
| ------------------ | ----------------- |
| Language           | Python            |
| LLM Framework      | LangChain         |
| LLM                | Groq              |
| Interface          | Streamlit         |
| Database           | SQLite            |
| AI Evaluation      | LLM-as-a-Judge    |
| Testing            | Integration Tests |
| Containerization   | Docker            |
| CI/CD              | GitHub Actions    |
| Container Registry | Amazon ECR        |
| Cloud              | AWS EC2           |
| Version Control    | Git & GitHub      |

---

## 📂 Project Structure

```text
ai_shopping_agent/
│
├── .github/
│   └── workflows/
│       └── ...
│
├── resources/
│   └── product/review resources
│
├── app.py
├── shopping_agent.py
├── setup_db.py
├── guardrails.py
├── eval_response_quality.py
├── eval_tool_calls.py
├── reviews_api.py
│
├── Dockerfile
├── .dockerignore
├── .gitignore
├── requirements.txt
└── README.md
```

---

## ⚙️ Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/KaushalWalker/ai_shopping_agent.git

cd ai_shopping_agent
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

On Linux/macOS:

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file:

```env
GROQ_API_KEY=your_groq_api_key
```

Add any other API credentials required by the tools in your local configuration.

> **Never commit `.env` or API keys to GitHub.**

---

## 🗄️ Database Setup

The project uses SQLite for storing application data and user preferences.

Initialize the database using:

```bash
python setup_db.py
```

This creates the required database tables before starting the application.

---

## ▶️ Run the Application

Start the Streamlit application:

```bash
streamlit run app.py
```

The application will be available locally at:

```text
http://localhost:8501
```

---

## 🐳 Run with Docker

### Build the image

```bash
docker build -t ai-shopping-agent .
```

### Run the container

```bash
docker run -p 8501:8501 --env-file .env ai-shopping-agent
```

Then open:

```text
http://localhost:8501
```

---

## 🔄 CI/CD Pipeline

The project uses **GitHub Actions** to automate the deployment workflow.

```text
Developer
    │
    ▼
git push
    │
    ▼
GitHub Repository
    │
    ▼
GitHub Actions
    │
    ├── Build Docker Image
    │
    ├── Authenticate with AWS
    │
    ├── Push Image
    │
    ▼
Amazon ECR
    │
    ▼
AWS EC2
    │
    └── Run Updated Container
```

This reduces manual deployment steps and provides a repeatable deployment process.

---

## ☁️ AWS Deployment

The application is containerized using Docker and deployed using AWS infrastructure.

### Deployment components

**Amazon ECR**

Used as the container registry for storing Docker images.

**Amazon EC2**

Runs the containerized Streamlit application.

**Security Groups**

Configured to allow the required application traffic to reach the EC2 instance.

---

## 🧪 Evaluation

The project includes automated evaluation scripts for measuring agent behavior.

### Tool-call evaluation

```bash
python eval_tool_calls.py
```

Evaluates whether the agent selects and uses the appropriate tools.

### Response quality evaluation

```bash
python eval_response_quality.py
```

Uses an LLM-as-a-Judge approach to evaluate generated responses against defined criteria.

The evaluation layer helps identify issues that traditional unit tests may not capture in LLM-based applications.

---

## 🛡️ Guardrails

The application includes input guardrails to prevent invalid or inappropriate requests from reaching the agent unnecessarily.

The guardrail layer acts before the main agent workflow:

```text
User Input
    │
    ▼
Guardrails
    │
    ├── Valid Input ──────► Agent
    │
    └── Invalid Input ────► Rejected / Handled
```

---

## 🎯 Example Use Cases

### Product Recommendation

```text
User:
I need running shoes under ₹3000.

Agent:
→ Understands budget
→ Searches available products
→ Filters relevant products
→ Returns recommendations
```

### Preference-Aware Recommendation

```text
User:
Recommend something similar to what I usually buy.

Agent:
→ Retrieves user preferences
→ Searches relevant products
→ Generates personalized recommendations
```

### Multi-Step Shopping Workflow

```text
User Request
     ↓
Understand Requirements
     ↓
Retrieve Preferences
     ↓
Search Products
     ↓
Evaluate Results
     ↓
Recommend Products
```

---

## 📈 What This Project Demonstrates

This project demonstrates practical experience with:

* Agentic AI application development
* LLM tool calling
* LangChain agent workflows
* Prompt engineering
* User preference memory
* Session isolation
* LLM evaluation
* Guardrails
* Integration testing
* SQLite database integration
* Docker containerization
* GitHub Actions CI/CD
* Amazon ECR
* AWS EC2 deployment
* Cloud-based application troubleshooting

---

## 🔮 Future Improvements

* Replace SQLite with PostgreSQL for production-scale persistence.
* Add a persistent Docker volume for local SQLite deployments.
* Add automated deployment verification and health checks.
* Add monitoring and application logging.
* Improve product ranking using semantic search.
* Add authentication and user accounts.
* Add automated test execution as a CI pipeline stage.
* Introduce infrastructure-as-code for reproducible cloud deployments.

---

## 👨‍💻 Author

**Kaushal Jambhle**

Physics Graduate | AI/ML Engineer

GitHub: [KaushalWalker](https://github.com/KaushalWalker)

---

## 📄 License

This project is intended for educational and portfolio purposes.
