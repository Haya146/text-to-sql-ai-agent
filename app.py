import chainlit as cl
import pandas as pd
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text


from langchain_groq import ChatGroq
from langchain_community.utilities import SQLDatabase
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

from database import init_db

load_dotenv()
init_db()

DB_URI = "sqlite:///./shop.db"


def clean_sql(raw: str) -> str:
    sql = raw.strip()
    for tag in ["SQLQuery:", "sql:", "```sql", "```", "SQLResult:"]:
        sql = sql.replace(tag, " ")
    lines = [l.strip() for l in sql.splitlines() if l.strip()]
    # خد أول سطر SELECT كامل أو كل الـ query لو متعددة أسطر
    full_query = " ".join(lines).strip()
    # تأكد إن فيه FROM — لو مش موجود ارجع الـ query كلها
    if full_query.upper().startswith("SELECT") and "FROM" not in full_query.upper():
        raise ValueError(f"SQL ناقص — مفيش FROM clause:\n{full_query}")
    return full_query


def run_sql(sql: str):
    engine = create_engine(DB_URI)
    try:
        with engine.connect() as conn:
            result = conn.execute(text(sql))
            cols = list(result.keys())
            rows = [dict(zip(cols, r)) for r in result.fetchall()]
        return rows, None
    except Exception as e:
        return [], str(e)


def make_markdown_table(rows: list, max_rows=15) -> str:
    if not rows:
        return ""
    df = pd.DataFrame(rows[:max_rows])
    return df.to_markdown(index=False)


@cl.on_chat_start
async def on_start():
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        await cl.Message(
            content="⚠️ **مش لاقي GROQ_API_KEY!**\n\nحط الـ key في ملف `.env`:\n```\nGROQ_API_KEY=gsk_xxxx\n```\nاحصل عليه مجاناً من [console.groq.com](https://console.groq.com)",
        ).send()
        return

    lc_db = SQLDatabase.from_uri(
        DB_URI,
        include_tables=["customers", "products", "orders", "order_items"],
        sample_rows_in_table_info=2
    )

    llm = ChatGroq(
        api_key=api_key,
        model="llama-3.3-70b-versatile",
        temperature=0
    )

    schema_info = lc_db.get_table_info()

    sql_prompt = PromptTemplate.from_template("""You are a SQLite expert. Write a COMPLETE and VALID SQLite SQL query.

DATABASE SCHEMA:
{schema}

STRICT RULES:
- Output ONLY the SQL query — no explanation, no backticks, no markdown, no prefix like "SQLQuery:"
- The query MUST be complete: always include SELECT, FROM, and any needed JOINs/WHERE/GROUP BY
- NEVER write a SELECT without a FROM clause
- NEVER reference a column without its table alias (e.g. c.first_name not just first_name)
- For customer full name always JOIN customers and use: c.first_name || ' ' || c.last_name AS customer_name
- Always use table aliases: customers AS c, orders AS o, products AS p, order_items AS oi
- Limit results to 50 rows unless user asks for more

EXAMPLE of a correct query:
SELECT c.first_name || ' ' || c.last_name AS customer_name, COUNT(o.id) AS order_count
FROM customers AS c
JOIN orders AS o ON o.customer_id = c.id
GROUP BY c.id
ORDER BY order_count DESC
LIMIT 5;

USER QUESTION: {question}

SQL QUERY:""")

    answer_prompt = PromptTemplate.from_template("""You are a helpful data analyst.

User asked: {question}
SQL used: {query}
Results: {result}

Answer in the same language the user wrote in (Arabic or English).
Be concise, friendly, and give useful insights. If empty results, say so clearly.""")

    sql_chain = (
        {"schema": lambda _: schema_info, "question": RunnablePassthrough()}
        | sql_prompt
        | llm
        | StrOutputParser()
    )

    answer_chain = answer_prompt | llm | StrOutputParser()

    cl.user_session.set("sql_chain", sql_chain)
    cl.user_session.set("answer_chain", answer_chain)

    await cl.Message(
        content="""# 🦜 أهلاً! أنا مساعدك لقاعدة البيانات

| الجدول | المحتوى |
|--------|---------|
| `customers` | 50 عميل |
| `products` | 30 منتج |
| `orders` | 100 أوردر |
| `order_items` | تفاصيل كل أوردر |

**جرب:**
- من هم أكثر 5 عملاء شراءً؟
- ما هي المنتجات غير المتوفرة؟
- What's the total revenue per category?
""",
        author="🦜 SQL Assistant"
    ).send()


@cl.on_message
async def on_message(message: cl.Message):
    sql_chain = cl.user_session.get("sql_chain")
    answer_chain = cl.user_session.get("answer_chain")

    if not sql_chain:
        await cl.Message(content="⚠️ أعد تشغيل التطبيق وتأكد من وجود GROQ_API_KEY في .env").send()
        return

    question = message.content

    async with cl.Step(name="① يكتب SQL Query", type="tool") as step1:
        try:
            raw_sql = await cl.make_async(sql_chain.invoke)(question)
            sql = clean_sql(raw_sql)
            step1.output = f"```sql\n{sql}\n```"
        except Exception as e:
            step1.output = f"❌ خطأ: {e}"
            await cl.Message(content=f"❌ فشل في كتابة الـ SQL: {e}").send()
            return

    async with cl.Step(name="② ينفّذ على shop.db", type="tool") as step2:
        rows, err = run_sql(sql)
        if err:
            step2.output = f"❌ SQL Error: {err}"
            await cl.Message(content=f"❌ خطأ في تنفيذ الـ SQL:\n```\n{err}\n```").send()
            return
        step2.output = f"✅ رجع **{len(rows)} صف**"
        if rows:
            step2.output += f"\n\n{make_markdown_table(rows, max_rows=5)}"

    async with cl.Step(name="③ يفسّر النتائج", type="llm") as step3:
        answer = await cl.make_async(answer_chain.invoke)({
            "question": question,
            "query": sql,
            "result": str(rows[:20])
        })
        step3.output = answer

    final_content = answer
    if rows:
        table_md = make_markdown_table(rows, max_rows=20)
        final_content += f"\n\n---\n📊 **النتائج ({len(rows)} صف):**\n\n{table_md}"

    await cl.Message(content=final_content, author="🦜 SQL Assistant").send()