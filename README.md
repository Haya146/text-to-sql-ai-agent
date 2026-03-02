# 🦜 Chat with SQL Database

> **Ask your database anything — in Arabic or English.**
> Natural language → SQL → Results, powered by free AI.

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-latest-1C3C3C?style=for-the-badge&logo=chainlink&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-Free_API-F55036?style=for-the-badge&logo=groq&logoColor=white)
![Chainlit](https://img.shields.io/badge/Chainlit-UI-6B4FBB?style=for-the-badge)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

</div>

---

## ✨ What is this?

A fully **Python** application that lets you chat with a relational database using plain natural language. Type a question, and the app will:

1. 🧠 **Generate** a valid SQL query using Llama 3.3 70B (via Groq — free)
2. ⚡ **Execute** it on a live SQLite database
3. 💬 **Explain** the results in your language (Arabic or English)

All three steps are visible live in the chat UI — no black box.

---

## 📸 Preview

```
You:  من هم أكثر 5 عملاء شراءً؟

① Generating SQL...
   SELECT c.first_name || ' ' || c.last_name AS customer_name,
          SUM(o.total_amount) AS total_spent
   FROM customers AS c
   JOIN orders AS o ON o.customer_id = c.id
   GROUP BY c.id
   ORDER BY total_spent DESC
   LIMIT 5;

② Executing on shop.db... ✅ 5 rows returned

③ Interpreting results...

🦜  أكثر 5 عملاء شراءً هم:
    1. Sarah Johnson  — $2,847.50
    2. Ahmed Al-Rashid — $2,210.00
    ...

| customer_name   | total_spent |
|-----------------|-------------|
| Sarah Johnson   | 2847.50     |
| ...             | ...         |
```

---

## 🗂️ Project Structure

```
chat-sql-chainlit/
│
├── app.py              # Main app — Chainlit events + LangChain pipeline
├── database.py         # SQLAlchemy ORM models (4 tables)
├── seed_data.py        # Generate fake data with Faker
├── chainlit.md         # Welcome screen content
├── requirements.txt    # Python dependencies
├── .env                # API keys (never commit this!)
└── shop.db             # SQLite DB — auto-created on first seed
```

---

## 🗄️ Database Schema

```
customers ──< orders ──< order_items >── products
```

| Table | Rows | Key Columns |
|-------|------|-------------|
| `customers` | 50 | id, first_name, last_name, email |
| `products` | 30 | id, name, price, category, in_stock |
| `orders` | 100 | id, customer_id, status, total_amount |
| `order_items` | ~250 | order_id, product_id, quantity, price_per_unit |

---

## ⚙️ Tech Stack

| Layer | Technology | Why |
|-------|-----------|-----|
| **LLM** | Groq — Llama 3.3 70B | Free, fast, great at SQL |
| **AI Framework** | LangChain | Schema reading + prompt chaining |
| **Chat UI** | Chainlit | ChatGPT-style interface in Python |
| **Database** | SQLite | Zero setup, single file |
| **ORM** | SQLAlchemy | Safe query execution |
| **Fake Data** | Faker | Realistic test data |

---

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/your-username/chat-sql-chainlit.git
cd chat-sql-chainlit
```

### 2. Create a virtual environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
pip install tabulate   # for Markdown table rendering
```

### 4. Get a free Groq API Key

1. Go to [console.groq.com](https://console.groq.com)
2. Sign up (free, no credit card needed)
3. Create a new API Key

### 5. Configure environment

Create a `.env` file in the project root:

```env
GROQ_API_KEY=gsk_your_key_here
```

### 6. Seed the database

```bash
python seed_data.py
# ✅ Done! 50 customers, 30 products, 100 orders
```

### 7. Run the app

```bash
chainlit run app.py
```

Open **http://localhost:8000** in your browser. 🎉

---

## 💡 Example Questions

| Arabic | English |
|--------|---------|
| من هم أكثر 5 عملاء شراءً؟ | Who are the top 5 customers by spending? |
| ما هي المنتجات غير المتوفرة؟ | Which products are out of stock? |
| كم أوردر بحالة pending؟ | How many orders are pending? |
| ما متوسط قيمة الأوردر؟ | What is the average order value? |
| اعرض آخر 10 أوردرات مع اسم العميل | Show the last 10 orders with customer names |
| ما هي أكثر فئة منتجات مبيعاً؟ | What is the best-selling product category? |

---

## 🔧 How It Works

```
User Question
      │
      ▼
┌─────────────────────────────────┐
│  LangChain reads DB Schema       │  ← SQLDatabase.from_uri()
│  Builds prompt with schema info  │
│  Groq LLM writes SQL query       │  ← llama-3.3-70b-versatile
└─────────────────────────────────┘
      │
      ▼
┌─────────────────────────────────┐
│  SQLAlchemy executes the query   │  ← shop.db
│  Returns rows as list of dicts   │
└─────────────────────────────────┘
      │
      ▼
┌─────────────────────────────────┐
│  Groq LLM explains the results   │  ← Same language as question
│  Pandas formats a Markdown table │
└─────────────────────────────────┘
      │
      ▼
   Chainlit renders the response
```

---

## 🛠️ Common Issues

| Error | Fix |
|-------|-----|
| `ModuleNotFoundError: langchain.chains` | Import moved — use the updated `app.py` in this repo |
| `no such column: c.first_name` | SQL missing `FROM` — fixed in current prompt version |
| `GROQ_API_KEY not found` | Check your `.env` file exists and has the correct key |
| `no such table: customers` | Run `python seed_data.py` first |
| `tabulate not found` | Run `pip install tabulate` |

---

## 🔄 Switching the LLM

Change the model in `app.py` to any free Groq model:

```python
llm = ChatGroq(
    api_key=api_key,
    model="llama-3.3-70b-versatile",   # default — most capable
    # model="llama-3.1-8b-instant",    # faster, lighter
    # model="mixtral-8x7b-32768",      # good at SQL
    # model="gemma2-9b-it",            # Google's model
    temperature=0
)
```

## 🔌 Connecting a Real Database

Replace `DB_URI` in `app.py` with any SQLAlchemy connection string:

```python
# PostgreSQL
DB_URI = "postgresql://user:password@localhost:5432/mydb"

# MySQL
DB_URI = "mysql+pymysql://user:password@localhost/mydb"
```

No other changes needed — LangChain reads the schema automatically.

---

## 📦 requirements.txt

```
chainlit
langchain
langchain-groq
langchain-community
sqlalchemy
faker
pandas
python-dotenv
```

---

## 🔒 Security Notes

- **Never commit `.env`** — add it to `.gitignore`
- The app executes AI-generated SQL directly. For production, use a **read-only database user**
- Set usage limits on your Groq API key in the [Groq console](https://console.groq.com)

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

<div align="center">

Built with 🦜 LangChain · ⚡ Groq · 💬 Chainlit · 🗄️ SQLite

**[⭐ Star this repo](https://github.com/your-username/chat-sql-chainlit)** if you found it useful!

</div>
