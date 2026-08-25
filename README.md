# LEARN-X — AI-Based Root-Cause Learning Diagnosis System

> **"Don't just report the mistake. Trace the learning gap behind it, intervene, and verify."**

---

## 📌 Problem Statement

Traditional educational platforms report a student's final marks or weak topics (e.g., *"You scored 60/100; you are weak in Percentages"*). However, they fail to explain **WHY** the student is making those errors.

When a student repeatedly struggles with Ratio, Percentage, and Profit & Loss, the true cause is often a missing foundational prerequisite — such as **Fractions**.

**LEARN-X** solves this problem by closing the diagnostic learning loop:
`Assess → Detect → Diagnose → Intervene → Re-Test → Verify`

---

## 🚀 Key USP & Features

1. **Closed-Loop Learning Architecture**:
   - **Assess**: Interactive mathematics diagnostic test.
   - **Detect**: AI groups mistakes across topics & difficulty levels.
   - **Diagnose**: Graph-based engine walks prerequisite chains to infer the root prerequisite gap.
   - **Intervene**: Tailored explanation tutorials, worked examples, and practice sets.
   - **Re-Test**: Short 5-question mini assessment on the root concept.
   - **Verify**: Before vs After score comparison confirming verified mastery.

2. **Interactive Knowledge Graph**:
   - Visualizes concept prerequisite flows: `Numbers → Fractions → Ratio → Percentage → Profit & Loss`.
   - Color-coded nodes (Green: Mastered, Amber: Moderate, Red: Weak) with glowing purple aura highlighting the diagnosed **Probable Root Cause**.

3. **Explainable AI Diagnosis Engine**:
   - 100% transparent, explainable 5-factor weighted confidence scoring (Error Frequency, Prerequisite Coverage, Mistake Type Consistency, Difficulty Signal).
   - Zero external API dependencies (Runs locally without paid APIs).

4. **Teacher Analytics Portal**:
   - Class overview metrics (Average score, average mastery, students needing attention).
   - Class-wide concept heatmap (Fractions, Ratio, Percentage, P&L).
   - Student roster search and individual student drill-down.

---

## 🛠️ Technology Stack

- **Frontend**: React 18, Vite, Tailwind CSS v3, Recharts, SVG D3-force layout, Lucide React icons.
- **Backend**: Python 3.11+, FastAPI, Pydantic v2, SQLAlchemy 2.0.
- **Database**: SQLite (default zero-config local dev) or PostgreSQL.
- **Security**: Salted SHA-256 password hashing, JWT authentication (OAuth2 Bearer), Role-based authorization (`student` / `teacher`).
- **DevOps**: Docker, Docker Compose.

---

## 🔑 Demo Accounts (Pre-Seeded)

All demo accounts use password: `demo123`

| Name | Role | Email | Pre-configured Persona |
|------|------|-------|------------------------|
| **Rahul Sharma** | Student | `rahul@demo.com` | Primary Demo Student (Struggles with Fractions/Ratio) |
| **Priya Patel** | Student | `priya@demo.com` | High Performer (85% mastery) |
| **Aman Verma** | Student | `aman@demo.com` | Weak in Percentage & P&L |
| **Sneha Gupta** | Student | `sneha@demo.com` | Weak in Ratio |
| **Arjun Kumar** | Student | `arjun@demo.com` | Weak in Numbers & Fractions |
| **Dr. Ramesh Sharma** | Teacher | `teacher@demo.com` | Teacher Portal & Class Analytics |

---

## 💻 Local Setup & Installation

### Option 1: Running Locally (Fastest)

#### 1. Backend Setup:
```bash
cd backend
py -3 -m pip install -r requirements.txt
py -3 seed.py
py -3 -m uvicorn app.main:app --reload --port 8000
```
Backend API will run at: `http://127.0.0.1:8000`  
Swagger API Docs: `http://127.0.0.1:8000/docs`

#### 2. Frontend Setup:
```bash
cd frontend
npm install
npm run dev
```
Frontend web application will run at: `http://localhost:5173`

---

### Option 2: Running with Docker Compose

```bash
docker-compose up --build
```

---

## 🏆 SIH Hackathon Predictable Demo Flow

1. Open `http://localhost:5173/login`
2. Click **One-Click Quick Login** as **Rahul Sharma** (`rahul@demo.com`)
3. Navigate to **Take Assessment** → Click **⚡ Auto-Fill Rahul's Pattern** → Click **Submit Assessment**
4. View Results → Click **Run AI Root-Cause Diagnosis**
5. Observe the 5-step pipeline: AI diagnoses **Fractions (82% Confidence)** as the root cause triggering errors in Ratio, Percentage, and Profit & Loss!
6. Inspect the interactive **Knowledge Graph** highlighting **Fractions** in purple glow.
7. Click **Start Targeted Intervention** → Review tutorial & worked examples → Solve practice questions.
8. Click **Take Mini Re-Test** → Click **Auto-Fill Improved Answers** → Submit.
9. View **Verify Improvement**: Baseline 60% → Post-Intervention 85% (+25% score jump, +40% concept mastery gain)!
10. Switch User to **Dr. Ramesh Sharma** (`teacher@demo.com`) → Explore class concept heatmap and drill down into Rahul's profile.

---

## ⚙️ AI Diagnosis Engine Scoring Logic

```text
Root Cause Confidence Score = 
    Error Frequency Score       * 0.30  # Error rate in concept & dependents
  + Prerequisite Coverage Score * 0.30  # Fraction of weak topics sharing this root
  + Mistake Type Consistency    * 0.20  # Proportion of conceptual errors
  + Difficulty Signal           * 0.20  # Signal from easy/medium question failures
```

*Note: All diagnoses are explicitly labeled as **probable root causes** based on assessment performance data, ensuring ethical, transparent AI design.*
