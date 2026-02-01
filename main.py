"""
Bank ChatBot - Главное приложение
Чат-бот для консультации клиентов банка
"""

import customtkinter as ctk
from datetime import datetime
import json
from pathlib import Path
from bot_logic import BankBot
from database import Database

# Настройка темы
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")


class BankChatBot(ctk.CTk):
    """Главное окно чат-бота"""
    
    def __init__(self):
        super().__init__()
        
        # Инициализация бота и базы данных
        self.bot = BankBot()
        self.db = Database()
        self.current_user = None
        
        # Настройка окна
        self.title("GreenBank ChatBot")
        self.geometry("900x700")
        self.resizable(False, False)
        
        # Цвета
        self.colors = {
            'primary': '#2ECC71',      # Зелёный
            'secondary': '#27AE60',    # Тёмно-зелёный
            'bg': '#FFFFFF',           # Белый
            'bg_secondary': '#F0F0F0', # Светло-серый
            'text': '#2C3E50',         # Тёмно-синий
            'text_light': '#7F8C8D',   # Серый
            'user_msg': '#E8F8F5',     # Светло-зелёный
            'bot_msg': '#FFFFFF',      # Белый
        }
        
        self.create_widgets()
        self.show_welcome_message()
    
    def create_widgets(self):
        """Создание интерфейса"""
        
        # Заголовок
        header_frame = ctk.CTkFrame(self, fg_color=self.colors['primary'], height=80)
        header_frame.pack(fill="x", padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # Иконка и название
        title_label = ctk.CTkLabel(
            header_frame,
            text="🏦 GreenBank ChatBot",
            font=("Arial", 28, "bold"),
            text_color="white"
        )
        title_label.pack(side="left", padx=30, pady=20)
        
        # Кнопка выхода
        self.logout_btn = ctk.CTkButton(
            header_frame,
            text="Выйти",
            width=100,
            height=35,
            fg_color=self.colors['secondary'],
            hover_color="#1E8449",
            command=self.logout,
            font=("Arial", 14)
        )
        self.logout_btn.pack(side="right", padx=30, pady=20)
        self.logout_btn.pack_forget()  # Скрываем до входа
        
        # Метка пользователя
        self.user_label = ctk.CTkLabel(
            header_frame,
            text="",
            font=("Arial", 14),
            text_color="white"
        )
        self.user_label.pack(side="right", padx=10, pady=20)
        
        # Основная область
        main_frame = ctk.CTkFrame(self, fg_color=self.colors['bg'])
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Область чата
        chat_container = ctk.CTkFrame(main_frame, fg_color=self.colors['bg_secondary'], corner_radius=15)
        chat_container.pack(fill="both", expand=True, pady=(0, 10))
        
        # Текстовое поле чата (с прокруткой)
        self.chat_display = ctk.CTkTextbox(
            chat_container,
            font=("Arial", 14),
            fg_color=self.colors['bg'],
            text_color=self.colors['text'],
            wrap="word",
            corner_radius=10
        )
        self.chat_display.pack(fill="both", expand=True, padx=10, pady=10)
        self.chat_display.configure(state="disabled")
        
        # Область ввода
        input_frame = ctk.CTkFrame(main_frame, fg_color=self.colors['bg'], height=80)
        input_frame.pack(fill="x")
        input_frame.pack_propagate(False)
        
        # Поле ввода
        self.message_entry = ctk.CTkEntry(
            input_frame,
            placeholder_text="Введите ваше сообщение...",
            font=("Arial", 14),
            height=50,
            corner_radius=25,
            border_width=2,
            border_color=self.colors['primary']
        )
        self.message_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.message_entry.bind("<Return>", lambda e: self.send_message())
        
        # Кнопка отправки
        self.send_button = ctk.CTkButton(
            input_frame,
            text="➤",
            width=60,
            height=50,
            font=("Arial", 20, "bold"),
            fg_color=self.colors['primary'],
            hover_color=self.colors['secondary'],
            corner_radius=25,
            command=self.send_message
        )
        self.send_button.pack(side="right")
        
        # Панель быстрых кнопок
        self.quick_buttons_frame = ctk.CTkFrame(main_frame, fg_color=self.colors['bg'])
        self.quick_buttons_frame.pack(fill="x", pady=(10, 0))
        
        self.create_quick_buttons()
    
    def create_quick_buttons(self):
        """Создание быстрых кнопок"""
        quick_actions = [
            ("💳 Баланс", "баланс"),
            ("📊 Депозиты", "депозиты"),
            ("💰 Кредиты", "кредиты"),
            ("📞 Контакты", "контакты"),
        ]
        
        for i, (text, command) in enumerate(quick_actions):
            btn = ctk.CTkButton(
                self.quick_buttons_frame,
                text=text,
                width=200,
                height=40,
                fg_color=self.colors['bg_secondary'],
                text_color=self.colors['text'],
                hover_color=self.colors['primary'],
                font=("Arial", 13),
                corner_radius=10,
                command=lambda cmd=command: self.quick_action(cmd)
            )
            btn.pack(side="left", padx=5)
    
    def add_message(self, message, is_user=True):
        """Добавление сообщения в чат"""
        self.chat_display.configure(state="normal")
        
        timestamp = datetime.now().strftime("%H:%M")
        
        if is_user:
            # Сообщение пользователя
            self.chat_display.insert("end", f"\n{'─' * 80}\n")
            self.chat_display.insert("end", f"Вы [{timestamp}]:\n", "user_time")
            self.chat_display.insert("end", f"{message}\n", "user_msg")
        else:
            # Сообщение бота
            self.chat_display.insert("end", f"\n{'─' * 80}\n")
            self.chat_display.insert("end", f"🤖 GreenBank Assistant [{timestamp}]:\n", "bot_time")
            self.chat_display.insert("end", f"{message}\n", "bot_msg")
        
        # Настройка тегов
        self.chat_display.tag_config("user_time", foreground=self.colors['text_light'], font=("Arial", 12))
        self.chat_display.tag_config("bot_time", foreground=self.colors['primary'], font=("Arial", 12, "bold"))
        self.chat_display.tag_config("user_msg", foreground=self.colors['text'], font=("Arial", 14))
        self.chat_display.tag_config("bot_msg", foreground=self.colors['text'], font=("Arial", 14))
        
        self.chat_display.configure(state="disabled")
        self.chat_display.see("end")
    
    def send_message(self):
        """Отправка сообщения"""
        message = self.message_entry.get().strip()
        
        if not message:
            return
        
        # Очистка поля ввода
        self.message_entry.delete(0, "end")
        
        # Отображение сообщения пользователя
        self.add_message(message, is_user=True)
        
        # Получение ответа от бота
        response = self.bot.get_response(message, self.current_user)
        
        # Обработка команды входа
        if response.get('action') == 'login':
            card_number = response.get('card_number')
            if self.authenticate_user(card_number):
                return
        
        # Отображение ответа бота
        self.add_message(response['message'], is_user=False)
    
    def quick_action(self, action):
        """Быстрое действие"""
        self.message_entry.delete(0, "end")
        self.message_entry.insert(0, action)
        self.send_message()
    
    def show_welcome_message(self):
        """Приветственное сообщение"""
        welcome = """Добро пожаловать в GreenBank ChatBot! 👋

Я ваш виртуальный помощник. Могу помочь вам с:

• 💳 Проверкой баланса карты
• 📊 Информацией о депозитах и процентах
• 💰 Условиями кредитования
• 📞 Контактами банка
• ❓ Ответами на другие вопросы

Для начала работы введите номер вашей карты или напишите "вход" 
(для демонстрации используйте: 1234567890123456)"""
        
        self.add_message(welcome, is_user=False)
    
    def authenticate_user(self, card_number):
        """Аутентификация пользователя"""
        user = self.db.get_user_by_card(card_number)
        
        if user:
            self.current_user = user
            self.user_label.configure(text=f"👤 {user['name']}")
            self.logout_btn.pack(side="right", padx=30, pady=20)
            
            welcome_msg = f"""Здравствуйте, {user['name']}! ✨

Вы успешно вошли в систему.

📊 Ваш баланс: {user['balance']:,.2f} ₽
💳 Карта: **** **** **** {card_number[-4:]}

Чем могу помочь?"""
            
            self.add_message(welcome_msg, is_user=False)
            return True
        else:
            error_msg = """❌ Карта не найдена в системе.

Для демонстрации используйте тестовую карту: 1234567890123456"""
            self.add_message(error_msg, is_user=False)
            return False
    
    def logout(self):
        """Выход из системы"""
        self.current_user = None
        self.user_label.configure(text="")
        self.logout_btn.pack_forget()
        
        # Очистка чата
        self.chat_display.configure(state="normal")
        self.chat_display.delete("1.0", "end")
        self.chat_display.configure(state="disabled")
        
        self.show_welcome_message()


def main():
    """Запуск приложения"""
    app = BankChatBot()
    app.mainloop()


if __name__ == "__main__":
    main()