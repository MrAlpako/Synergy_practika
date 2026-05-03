const API_URL = 'http://localhost:8000/api';

// Загрузка всех данных при старте
async function loadData() {
    await loadTransactions();
    await loadBalance();
}

// Загрузка транзакций
async function loadTransactions() {
    try {
        const response = await fetch(`${API_URL}/transactions`);
        const transactions = await response.json();
        const tbody = document.getElementById('transactionsTableBody');
        if (transactions.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="text-center">Нет транзакций</td></tr>';
            return;
        }
        tbody.innerHTML = transactions.map(t => `
            <tr>
                <td><span class="badge ${t.type === 'Доход' ? 'bg-success' : 'bg-danger'}">${t.type}</span></td>
                <td>${t.category}</td>
                <td class="${t.type === 'Доход' ? 'text-success' : 'text-danger'} fw-bold">${t.amount} ₽</td>
                <td>${t.date}</td>
                <td>${t.description || '-'}</td>
                <td><button class="btn btn-sm btn-outline-danger" onclick="deleteTransaction(${t.id})">Удалить</button></td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Ошибка загрузки:', error);
        document.getElementById('transactionsTableBody').innerHTML = '<tr><td colspan="6" class="text-center text-danger">Ошибка сервера</td></tr>';
    }
}

// Загрузка баланса
async function loadBalance() {
    try {
        const response = await fetch(`${API_URL}/balance`);
        const data = await response.json();
        document.getElementById('balanceValue').innerHTML = `${data.balance.toFixed(2)} ₽`;
        document.getElementById('incomeValue').innerHTML = `${data.income.toFixed(2)} ₽`;
        document.getElementById('expenseValue').innerHTML = `${data.expense.toFixed(2)} ₽`;
        
        // Цвет баланса
        const balanceElem = document.getElementById('balanceValue');
        if (data.balance >= 0) balanceElem.className = "fw-bold text-success";
        else balanceElem.className = "fw-bold text-danger";
    } catch (error) {
        console.error('Balance error:', error);
    }
}

// Добавление транзакции
document.getElementById('transactionForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const newTransaction = {
        type: document.getElementById('type').value,
        category: document.getElementById('category').value,
        amount: parseFloat(document.getElementById('amount').value),
        date: document.getElementById('date').value,
        description: document.getElementById('description').value
    };
    
    try {
        const response = await fetch(`${API_URL}/transactions`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(newTransaction)
        });
        if (response.ok) {
            // Очищаем форму
            document.getElementById('category').value = '';
            document.getElementById('amount').value = '';
            document.getElementById('description').value = '';
            document.getElementById('date').valueAsDate = new Date();
            loadData(); // Перезагружаем данные
        } else {
            alert('Ошибка при добавлении');
        }
    } catch (error) {
        alert('Сетевая ошибка');
    }
});

// Удаление транзакции
window.deleteTransaction = async (id) => {
    if (confirm('Удалить запись?')) {
        try {
            await fetch(`${API_URL}/transactions/${id}`, { method: 'DELETE' });
            loadData();
        } catch (error) {
            alert('Ошибка удаления');
        }
    }
};

// Установка сегодняшней даты по умолчанию
document.getElementById('date').valueAsDate = new Date();

// Загрузка при старте
loadData();
