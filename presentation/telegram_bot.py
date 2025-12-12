"""Telegram bot adapter using aiogram with FSM."""

import logging
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from presentation.message_handler import MessageHandler


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BotStates(StatesGroup):
    """FSM states for bot."""
    MAIN_MENU = State()
    WAITING_LAST_NAME = State()


class TelegramBotAdapter:
    """Telegram bot adapter with FSM."""
    
    def __init__(self, token: str, message_handler: MessageHandler):
        self.bot = Bot(token=token)
        self.dp = Dispatcher(storage=MemoryStorage())
        self.message_handler = message_handler
        self._register_handlers()
    
    def _register_handlers(self):
        """Register all bot handlers."""
        # Start command
        self.dp.message.register(self._handle_start, Command("start"))
        
        # Main menu button
        self.dp.message.register(self._handle_back_to_menu, F.text == "Вернуться в меню")
        
        # Menu buttons
        self.dp.callback_query.register(self._handle_menu_callback, F.data.startswith("menu_"))
        
        # Last name input handler
        self.dp.message.register(self._handle_last_name_input, BotStates.WAITING_LAST_NAME)
        
        # Event selection handlers
        self.dp.callback_query.register(self._handle_event_select, F.data.startswith("event_"))
        self.dp.callback_query.register(self._handle_event_unregister_select, F.data.startswith("unregister_"))
    
    async def _handle_start(self, message: Message, state: FSMContext):
        """Handle /start command."""
        await state.set_state(BotStates.MAIN_MENU)
        await self._show_main_menu(message.from_user.id)
    
    async def _handle_back_to_menu(self, message: Message, state: FSMContext):
        """Handle 'Вернуться в меню' button."""
        await state.set_state(BotStates.MAIN_MENU)
        await self._show_main_menu(message.from_user.id)
    
    async def _show_main_menu(self, user_id: int):
        """Show main menu with 3 buttons."""
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="Ввести фамилию", callback_data="menu_enter_last_name")],
            [InlineKeyboardButton(text="Выбрать мероприятие", callback_data="menu_select_event")],
            [InlineKeyboardButton(text="Отписаться", callback_data="menu_unregister")]
        ])
        
        # Reply keyboard for "Вернуться в меню"
        reply_keyboard = ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="Вернуться в меню")]],
            resize_keyboard=True
        )
        
        await self.bot.send_message(
            user_id,
            "Главное меню. Выберите действие:",
            reply_markup=keyboard
        )
    
    async def _handle_menu_callback(self, callback: CallbackQuery, state: FSMContext):
        """Handle menu button clicks."""
        await callback.answer()
        user_id = callback.from_user.id
        action = callback.data.split("_", 1)[1]
        
        if action == "enter_last_name":
            await self._start_last_name_input(callback.message, state)
        elif action == "select_event":
            await self._show_events_for_registration(user_id)
        elif action == "unregister":
            await self._show_events_for_unregistration(user_id)
    
    async def _start_last_name_input(self, message: Message, state: FSMContext):
        """Start last name input flow."""
        await state.set_state(BotStates.WAITING_LAST_NAME)
        reply_keyboard = ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="Вернуться в меню")]],
            resize_keyboard=True
        )
        await message.answer("Введите вашу фамилию:", reply_markup=reply_keyboard)
    
    async def _handle_last_name_input(self, message: Message, state: FSMContext):
        """Handle last name input and save."""
        if message.text == "Вернуться в меню":
            await state.set_state(BotStates.MAIN_MENU)
            await self._show_main_menu(message.from_user.id)
            return
        
        last_name = message.text
        
        # Create JSON message for business logic
        json_message = {
            "type": "update_user",
            "user_id": message.from_user.id,
            "last_name": last_name
        }
        
        # Send to message handler
        result = self.message_handler.handle(json_message)
        
        await state.set_state(BotStates.MAIN_MENU)
        
        if result.get("status") == "ok":
            await message.answer(f"✅ Фамилия '{last_name}' успешно сохранена!")
        else:
            error_code = result.get("code", "unknown_error")
            await message.answer(f"❌ Ошибка: {error_code}")
        
        await self._show_main_menu(message.from_user.id)
    
    async def _show_events_for_registration(self, user_id: int):
        """Show available events for registration."""
        json_message = {"type": "list_events"}
        result = self.message_handler.handle(json_message)
        
        if result.get("status") != "ok" or not result.get("events"):
            await self.bot.send_message(user_id, "❌ Нет доступных мероприятий.")
            await self._show_main_menu(user_id)
            return
        
        events = result["events"]
        keyboard_buttons = []
        
        for event in events:
            event_name = event.get("name", "Unknown")
            event_id = event.get("id")
            keyboard_buttons.append([
                InlineKeyboardButton(
                    text=event_name,
                    callback_data=f"event_{event_id}"
                )
            ])
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)
        
        await self.bot.send_message(
            user_id,
            "Выберите мероприятие для регистрации:",
            reply_markup=keyboard
        )
    
    async def _handle_event_select(self, callback: CallbackQuery):
        """Handle event selection for registration."""
        await callback.answer()
        event_id = int(callback.data.split("_", 1)[1])
        user_id = callback.from_user.id
        
        # Create JSON message for business logic
        json_message = {
            "type": "register_event",
            "user_id": user_id,
            "event_id": event_id
        }
        
        # Send to message handler
        result = self.message_handler.handle(json_message)
        
        if result.get("status") == "ok":
            event_name = result.get("event_name", "Unknown")
            await callback.message.answer(
                f"✅ Вы успешно зарегистрированы на мероприятие:\n\n{event_name}"
            )
        else:
            error_code = result.get("code", "unknown_error")
            event_name = result.get("event_name")
            
            if error_code == "already_registered":
                await callback.message.answer(
                    f"❌ Вы уже записаны на это мероприятие: {event_name}"
                )
            else:
                await callback.message.answer(f"❌ Ошибка: {error_code}")
        
        await self._show_main_menu(user_id)
    
    async def _show_events_for_unregistration(self, user_id: int):
        """Show user's registered events for unregistration."""
        # Get user registrations
        json_message = {"type": "get_user_registrations", "user_id": user_id}
        result = self.message_handler.handle(json_message)
        
        if result.get("status") != "ok" or not result.get("events"):
            await self.bot.send_message(user_id, "❌ Вы не зарегистрированы ни на одно мероприятие.")
            await self._show_main_menu(user_id)
            return
        
        events = result["events"]
        keyboard_buttons = []
        
        for event in events:
            event_name = event.get("name", "Unknown")
            event_id = event.get("id")
            keyboard_buttons.append([
                InlineKeyboardButton(
                    text=event_name,
                    callback_data=f"unregister_{event_id}"
                )
            ])
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)
        
        await self.bot.send_message(
            user_id,
            "Выберите мероприятие для отписки:",
            reply_markup=keyboard
        )
    
    async def _handle_event_unregister_select(self, callback: CallbackQuery):
        """Handle event unregistration."""
        await callback.answer()
        event_id = int(callback.data.split("_", 1)[1])
        user_id = callback.from_user.id
        
        # Create JSON message for business logic
        json_message = {
            "type": "unregister_event",
            "user_id": user_id,
            "event_id": event_id
        }
        
        # Send to message handler
        result = self.message_handler.handle(json_message)
        
        if result.get("status") == "ok":
            event_name = result.get("event_name", "Unknown")
            await callback.message.answer(
                f"✅ Вы успешно отписались от мероприятия:\n\n{event_name}"
            )
        else:
            error_code = result.get("code", "unknown_error")
            event_name = result.get("event_name")
            
            if error_code == "not_registered":
                await callback.message.answer(
                    f"❌ Вы не были записаны на это мероприятие: {event_name if event_name else 'Unknown'}"
                )
            else:
                await callback.message.answer(f"❌ Ошибка: {error_code}")
        
        await self._show_main_menu(user_id)
    
    async def start_polling(self):
        """Start bot polling."""
        logger.info("Starting bot...")
        await self.dp.start_polling(self.bot)
