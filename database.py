"""
База данных для банковского чат-бота
Хранение информации о клиентах и их счетах
"""

import json
from pathlib import Path
from datetime import datetime, timedelta


class Database:
    """Класс для работы с данными клиентов"""
    
    def __init__(self):
        self.data_file = Path("bank_data.json")
        self.data = self.load_data()
    
    def load_data(self):
        """Загрузка данных из файла"""
        if self.data_file.exists():
            with open(self.data_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            # Создание тестовых данных
            return self.create_test_data()
    
    def save_data(self):
        """Сохранение данных в файл"""
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
    
    def create_test_data(self):
        """Создание тестовых данных"""
        test_data = {
            'users': [
                {
                    'id': 1,
                    'name': 'Иван Петров',
                    'card_number': '1234567890123456',
                    'balance': 125430.50,
                    'account_number': '40817810123456789012'
                },
                {
                    'id': 2,
                    'name': 'Мария Сидорова',
                    'card_number': '9876543210987654',
                    'balance': 89250.00,
                    'account_number': '40817810987654321098'
                },
                {
                    'id': 3,
                    'name': 'Алексей Смирнов',
                    'card_number': '5555444433332222',
                    'balance': 256890.75,
                    'account_number': '40817810555544443333'
                }
            ],
            'deposits': [
                {
                    'id': 1,
                    'user_id': 1,
                    'amount': 500000.00,
                    'rate': 8.0,
                    'start_date': '2024-01-15',
                    'end_date': '2025-01-15',
                    'next_payment': '2025-02-15',
                    'expected_payment': 3333.33
                },
                {
                    'id': 2,
                    'user_id': 1,
                    'amount': 300000.00,
                    'rate': 7.5,
                    'start_date': '2024-06-01',
                    'end_date': '2025-06-01',
                    'next_payment': '2025-02-10',
                    'expected_payment': 1875.00
                },
                {
                    'id': 3,
                    'user_id': 3,
                    'amount': 1000000.00,
                    'rate': 8.5,
                    'start_date': '2024-03-01',
                    'end_date': '2027-03-01',
                    'next_payment': '2025-02-05',
                    'expected_payment': 7083.33
                }
            ],
            'credits': [
                {
                    'id': 1,
                    'user_id': 2,
                    'type': 'consumer',
                    'amount': 500000.00,
                    'rate': 7.9,
                    'monthly_payment': 10234.50,
                    'remaining': 375000.00,
                    'next_payment_date': '2025-02-10'
                }
            ],
            'transactions': [
                {
                    'id': 1,
                    'user_id': 1,
                    'type': 'incoming',
                    'amount': 5000.00,
                    'description': 'Пополнение',
                    'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                },
                {
                    'id': 2,
                    'user_id': 1,
                    'type': 'outgoing',
                    'amount': 1250.50,
                    'description': 'Покупка',
                    'date': (datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d %H:%M:%S')
                },
                {
                    'id': 3,
                    'user_id': 1,
                    'type': 'outgoing',
                    'amount': 3000.00,
                    'description': 'Перевод',
                    'date': (datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d %H:%M:%S')
                }
            ]
        }
        
        # Сохранение тестовых данных
        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(test_data, f, ensure_ascii=False, indent=2)
        
        return test_data
    
    def get_user_by_card(self, card_number):
        """Получение пользователя по номеру карты"""
        for user in self.data.get('users', []):
            if user['card_number'] == card_number:
                return user
        return None
    
    def get_user_by_id(self, user_id):
        """Получение пользователя по ID"""
        for user in self.data.get('users', []):
            if user['id'] == user_id:
                return user
        return None
    
    def get_user_deposits(self, user_id):
        """Получение депозитов пользователя"""
        deposits = []
        for deposit in self.data.get('deposits', []):
            if deposit['user_id'] == user_id:
                deposits.append(deposit)
        return deposits
    
    def get_user_credits(self, user_id):
        """Получение кредитов пользователя"""
        credits = []
        for credit in self.data.get('credits', []):
            if credit['user_id'] == user_id:
                credits.append(credit)
        return credits
    
    def get_user_transactions(self, user_id, limit=10):
        """Получение последних транзакций пользователя"""
        transactions = []
        for transaction in self.data.get('transactions', []):
            if transaction['user_id'] == user_id:
                transactions.append(transaction)
        
        # Сортировка по дате (новые первые)
        transactions.sort(key=lambda x: x['date'], reverse=True)
        
        return transactions[:limit]
    
    def update_user_balance(self, user_id, new_balance):
        """Обновление баланса пользователя"""
        for user in self.data['users']:
            if user['id'] == user_id:
                user['balance'] = new_balance
                self.save_data()
                return True
        return False
    
    def add_transaction(self, user_id, transaction_type, amount, description):
        """Добавление новой транзакции"""
        new_id = max([t['id'] for t in self.data.get('transactions', [])] or [0]) + 1
        
        transaction = {
            'id': new_id,
            'user_id': user_id,
            'type': transaction_type,
            'amount': amount,
            'description': description,
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        if 'transactions' not in self.data:
            self.data['transactions'] = []
        
        self.data['transactions'].append(transaction)
        self.save_data()
        
        return transaction
    
    def block_card(self, card_number):
        """Блокировка карты"""
        for user in self.data['users']:
            if user['card_number'] == card_number:
                user['card_blocked'] = True
                self.save_data()
                return True
        return False
    
    def get_all_users(self):
        """Получение всех пользователей"""
        return self.data.get('users', [])