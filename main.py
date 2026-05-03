from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional
import sqlite3
from datetime import date
import os

app = FastAPI()

# Настройка CORS для Frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Инициализация базы данных ---
DB_NAME = "finance.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            date TEXT NOT NULL,
            description TEXT
        )
    """)
    # Добавим тестовые данные для демонстрации, если таблица пуста
    cursor.execute("SELECT COUNT(*) FROM transactions")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO transactions (type, category, amount, date, description) VALUES (?, ?, ?, ?, ?)",
                       ("Доход", "Зарплата", 50000, "2026-03-01", "Основная работа"))
        cursor.execute("INSERT INTO transactions (type, category, amount, date, description) VALUES (?, ?, ?, ?, ?)",
                       ("Расход", "Еда", 3500, "2026-03-02", "Супермаркет"))
        cursor.execute("INSERT INTO transactions (type, category, amount, date, description) VALUES (?, ?, ?, ?, ?)",
                       ("Расход", "Транспорт", 1500, "2026-03-03", "Такси и метро"))
    conn.commit()
    conn.close()

init_db()

# --- Модели данных (Pydantic) ---
class Transaction(BaseModel):
    type: str
    category: str
    amount: float
    date: str
    description: Optional[str] = None

class TransactionResponse(Transaction):
    id: int

# --- API Endpoints ---

@app.get("/api/transactions", response_model=List[TransactionResponse])
def get_transactions():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT id, type, category, amount, date, description FROM transactions ORDER BY date DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

@app.post("/api/transactions", response_model=TransactionResponse)
def create_transaction(transaction: Transaction):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO transactions (type, category, amount, date, description)
        VALUES (?, ?, ?, ?, ?)
    """, (transaction.type, transaction.category, transaction.amount, transaction.date, transaction.description))
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return {**transaction.dict(), "id": new_id}

@app.delete("/api/transactions/{transaction_id}")
def delete_transaction(transaction_id: int):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM transactions WHERE id = ?", (transaction_id,))
    conn.commit()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Транзакция не найдена")
    conn.close()
    return {"message": "Транзакция удалена"}

@app.get("/api/balance")
def get_balance():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT SUM(amount) FROM transactions WHERE type = 'Доход'")
    income = cursor.fetchone()[0] or 0.0
    cursor.execute("SELECT SUM(amount) FROM transactions WHERE type = 'Расход'")
    expense = cursor.fetchone()[0] or 0.0
    conn.close()
    return {"income": income, "expense": expense, "balance": income - expense}

# Запуск (для локального теста: uvicorn main:app --reload)

# Раскомментируйте для раздачи статики, если запускаете через python main.py
# if __name__ == "__main__":
#     import uvicorn
#     # Создаем папку static, если её нет
#     if not os.path.exists("static"):
#         os.makedirs("static")
#     # Монтируем статику при старте
#     app.mount("/", StaticFiles(directory="static", html=True), name="static")
#     uvicorn.run(app, host="0.0.0.0", port=8000)
