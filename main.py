"""Main entry point for the application."""

import os
import asyncio
from infrastructure.database import Database
from infrastructure.repositories import (
    SQLiteUserRepository,
    SQLiteEventRepository,
    SQLiteRegistrationRepository
)
from application.use_cases import (
    UpdateUserDataUseCase,
    RegisterForEventUseCase,
    UnregisterFromEventUseCase,
    ListEventsUseCase,
    GetUserRegistrationsUseCase
)
from presentation.message_handler import MessageHandler
from presentation.telegram_bot import TelegramBotAdapter


def setup_dependencies():
    """Setup all dependencies and return bot adapter."""
    # Initialize database
    db = Database()
    
    # Initialize repositories
    user_repo = SQLiteUserRepository(db)
    event_repo = SQLiteEventRepository(db)
    registration_repo = SQLiteRegistrationRepository(db)
    
    # Initialize use cases
    update_user_data_uc = UpdateUserDataUseCase(user_repo)
    register_for_event_uc = RegisterForEventUseCase(user_repo, event_repo, registration_repo)
    unregister_from_event_uc = UnregisterFromEventUseCase(event_repo, registration_repo)
    list_events_uc = ListEventsUseCase(event_repo)
    get_user_registrations_uc = GetUserRegistrationsUseCase(registration_repo, event_repo)
    
    # Initialize message handler
    message_handler = MessageHandler(
        update_user_data_uc=update_user_data_uc,
        register_for_event_uc=register_for_event_uc,
        unregister_from_event_uc=unregister_from_event_uc,
        list_events_uc=list_events_uc,
        get_user_registrations_uc=get_user_registrations_uc
    )
    
    # Initialize Telegram bot adapter
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise ValueError("TELEGRAM_BOT_TOKEN environment variable is not set")
    
    bot_adapter = TelegramBotAdapter(token=token, message_handler=message_handler)
    
    return bot_adapter


async def main():
    """Main async function."""
    bot_adapter = setup_dependencies()
    await bot_adapter.start_polling()


if __name__ == "__main__":
    asyncio.run(main())
