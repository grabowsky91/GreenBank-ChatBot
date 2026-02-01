"""
Логика чат-бота для банка
Обработка запросов и генерация ответов
"""

import re
from datetime import datetime, timedelta
from database import Database


class BankBot:
    """Логика банковского чат-бота"""
    
    def __init__(self):
        self.db = Database()
        
        # Ключевые слова для распознавания намерений
        self.intents = {
            'greeting': [
                'привет', 'здравствуй', 'добрый день', 'добрый вечер',
                'доброе утро', 'hi', 'hello', 'hey'
            ],
            'balance': [
                'баланс', 'остаток', 'сколько денег', 'сумма на карте',
                'balance', 'money', 'счёт', 'счет'
            ],
            'deposit': [
                'депозит', 'вклад', 'проценты', 'накопления',
                'deposit', 'savings', 'когда придут проценты'
            ],
            'credit': [
                'кредит', 'займ', 'loan', 'credit', 'ипотека',
                'кредитная карта', 'условия кредита'
            ],
            'contacts': [
                'контакты', 'телефон', 'адрес', 'офис', 'отделение',
                'contacts', 'phone', 'address', 'связаться'
            ],
            'card': [
                'карта', 'card', 'заблокировать', 'потерял',
                'украли', 'выпустить', 'новая карта'
            ],
            'transfer': [
                'перевод', 'transfer', 'отправить деньги',
                'перевести', 'payment'
            ],
            'help': [
                'помощь', 'help', 'что ты умеешь', 'команды',
                'возможности', 'функции'
            ],
            'login': [
                'вход', 'войти', 'login', 'авторизация',
                'authenticate'
            ],
        }
        
        # Шаблоны ответов
        self.responses = {
            'greeting': [
                "Здравствуйте! Чем могу помочь?",
                "Добрый день! Я рад вас видеть. Как я могу помочь?",
                "Привет! Готов ответить на ваши вопросы."
            ],
            'unknown': [
                "Извините, я не совсем понял ваш вопрос. Попробуйте переформулировать.",
                "Не уверен, что понял вас правильно. Могу помочь с балансом, депозитами, кредитами или контактами.",
                "Я могу помочь с вопросами о банковских услугах. Уточните, пожалуйста, ваш запрос."
            ],
        }
    
    def get_response(self, message, user=None):
        """
        Получение ответа на сообщение пользователя
        
        Args:
            message: Текст сообщения
            user: Данные пользователя (если авторизован)
        
        Returns:
            dict: Ответ бота
        """
        message_lower = message.lower().strip()
        
        # Проверка на номер карты (для входа)
        if self.is_card_number(message):
            return {
                'action': 'login',
                'card_number': message.replace(' ', ''),
                'message': 'Проверяю карту...'
            }
        
        # Определение намерения
        intent = self.detect_intent(message_lower)
        
        # Обработка намерения
        if intent == 'greeting':
            return {'message': self.get_greeting_response()}
        
        elif intent == 'login':
            return {
                'message': 'Пожалуйста, введите номер вашей карты (16 цифр).\n\nДля демонстрации используйте: 1234567890123456'
            }
        
        elif intent == 'balance':
            if user:
                return {'message': self.get_balance_info(user)}
            else:
                return {'message': '❌ Для проверки баланса необходимо войти в систему.\n\nВведите номер карты или напишите "вход".'}
        
        elif intent == 'deposit':
            if user:
                return {'message': self.get_deposit_info(user)}
            else:
                return {'message': '❌ Для информации о депозитах необходимо войти в систему.'}
        
        elif intent == 'credit':
            return {'message': self.get_credit_info()}
        
        elif intent == 'contacts':
            return {'message': self.get_contacts_info()}
        
        elif intent == 'card':
            return {'message': self.get_card_info()}
        
        elif intent == 'transfer':
            if user:
                return {'message': self.get_transfer_info()}
            else:
                return {'message': '❌ Для переводов необходимо войти в систему.'}
        
        elif intent == 'help':
            return {'message': self.get_help_info()}
        
        else:
            return {'message': self.get_unknown_response()}
    
    def detect_intent(self, message):
        """Определение намерения пользователя"""
        for intent, keywords in self.intents.items():
            for keyword in keywords:
                if keyword in message:
                    return intent
        return None
    
    def is_card_number(self, text):
        """Проверка, является ли текст номером карты"""
        # Удаляем пробелы
        text = text.replace(' ', '')
        # Проверяем, что это 16 цифр
        return bool(re.match(r'^\d{16}$', text))
    
    def get_greeting_response(self):
        """Приветствие"""
        import random
        return random.choice(self.responses['greeting'])
    
    def get_unknown_response(self):
        """Ответ на неизвестный запрос"""
        import random
        return random.choice(self.responses['unknown'])
    
    def get_balance_info(self, user):
        """Информация о балансе"""
        balance = user['balance']
        card_last4 = user['card_number'][-4:]
        
        return f"""💳 Баланс карты

Карта: **** **** **** {card_last4}
Владелец: {user['name']}

Доступно: {balance:,.2f} ₽

Последние операции:
• {datetime.now().strftime('%d.%m.%Y')} - Пополнение: +5,000.00 ₽
• {(datetime.now() - timedelta(days=2)).strftime('%d.%m.%Y')} - Покупка: -1,250.50 ₽
• {(datetime.now() - timedelta(days=5)).strftime('%d.%m.%Y')} - Перевод: -3,000.00 ₽

Хотите совершить операцию?"""
    
    def get_deposit_info(self, user):
        """Информация о депозитах"""
        deposits = self.db.get_user_deposits(user['id'])
        
        if not deposits:
            return """📊 Депозиты

У вас пока нет активных депозитов.

💰 Откройте депозит сегодня:
• Ставка до 8% годовых
• От 10,000 ₽
• Срок от 3 до 36 месяцев
• Ежемесячная капитализация

Хотите узнать подробнее об условиях?"""
        
        response = "📊 Ваши депозиты\n\n"
        
        for dep in deposits:
            next_payment = datetime.strptime(dep['next_payment'], '%Y-%m-%d')
            days_left = (next_payment - datetime.now()).days
            
            response += f"""Депозит #{dep['id']}
Сумма: {dep['amount']:,.2f} ₽
Ставка: {dep['rate']}% годовых
Следующее начисление: {next_payment.strftime('%d.%m.%Y')} (через {days_left} дн.)
Ожидаемая сумма: {dep['expected_payment']:,.2f} ₽

"""
        
        response += "\nПроценты начисляются автоматически каждый месяц."
        return response
    
    def get_credit_info(self):
        """Информация о кредитах"""
        return """💰 Кредитные продукты GreenBank

1️⃣ Потребительский кредит
   • Ставка от 7.9% годовых
   • Сумма до 3,000,000 ₽
   • Срок до 5 лет
   • Решение за 1 час
   
2️⃣ Ипотека
   • Ставка от 6.5% годовых
   • Сумма до 30,000,000 ₽
   • Первый взнос от 15%
   • Срок до 30 лет
   
3️⃣ Кредитная карта
   • Льготный период 100 дней
   • Лимит до 1,000,000 ₽
   • Кэшбэк до 5%
   • Ставка 19.9% годовых

📞 Для оформления свяжитесь с нами:
   8 (800) 555-35-35"""
    
    def get_contacts_info(self):
        """Контактная информация"""
        return """📞 Контакты GreenBank

🏢 Главный офис:
   г. Москва, ул. Тверская, д. 1
   Время работы: Пн-Пт 9:00-20:00, Сб-Вс 10:00-18:00

☎️ Телефоны:
   8 (800) 555-35-35 - Бесплатный звонок
   +7 (495) 123-45-67 - Москва
   
💬 Онлайн:
   support@greenbank.ru
   Telegram: @greenbank_bot
   
🌐 Сайт:
   www.greenbank.ru

Мы работаем для вас 24/7! 💚"""
    
    def get_card_info(self):
        """Информация о картах"""
        return """💳 Банковские карты

У нас есть карты для любых задач:

🟢 GreenCard Classic
   • Бесплатное обслуживание
   • Кэшбэк 1%
   • Снятие без комиссии до 100,000 ₽/мес
   
🟢 GreenCard Gold
   • 490 ₽/месяц
   • Кэшбэк до 3%
   • Страхование покупок
   • Консьерж-сервис
   
🟢 GreenCard Premium
   • 1,990 ₽/месяц
   • Кэшбэк до 5%
   • VIP-залы в аэропортах
   • Личный менеджер

❓ Если потеряли карту:
   Напишите "заблокировать карту" для немедленной блокировки"""
    
    def get_transfer_info(self):
        """Информация о переводах"""
        return """💸 Переводы и платежи

Вы можете:

📱 Переводы по номеру телефона
   • Моментально
   • Без комиссии внутри банка
   • Комиссия 1% в другие банки

💳 Переводы по номеру карты
   • Мгновенный перевод
   • Комиссия 0-1.5%

🏦 Переводы на счёт
   • По реквизитам
   • 1-3 рабочих дня
   • Без комиссии

📲 Для перевода:
   В мобильном приложении GreenBank или на сайте"""
    
    def get_help_info(self):
        """Справочная информация"""
        return """❓ Справка по командам

Я могу помочь вам с:

💳 Баланс и операции
   Спросите: "баланс", "остаток на карте"

📊 Депозиты
   Спросите: "депозиты", "когда проценты"

💰 Кредиты
   Спросите: "кредиты", "условия кредита"

💳 Карты
   Спросите: "карты", "выпустить карту"

💸 Переводы
   Спросите: "переводы", "как отправить деньги"

📞 Контакты
   Спросите: "контакты", "телефон"

Просто напишите то, что вас интересует! 😊"""