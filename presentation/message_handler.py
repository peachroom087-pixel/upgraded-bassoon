"""Message handler that converts JSON messages to use case calls."""

import logging
from typing import Dict, Any
from pydantic import ValidationError
from application.use_cases import (
    UpdateUserDataUseCase,
    RegisterForEventUseCase,
    UnregisterFromEventUseCase,
    ListEventsUseCase,
    GetUserRegistrationsUseCase
)
from application.dto import (
    UpdateUserCommand,
    RegisterEventCommand,
    UnregisterEventCommand,
    ListEventsCommand,
    GetUserRegistrationsCommand,
    ErrorResponse
)
from presentation.dto import (
    UpdateUserInput,
    RegisterEventInput,
    UnregisterEventInput,
    ListEventsInput
)

logger = logging.getLogger(__name__)


class MessageHandler:
    """Handles JSON messages from Telegram adapter and calls appropriate use cases."""
    
    def __init__(self,
                 update_user_data_uc: UpdateUserDataUseCase,
                 register_for_event_uc: RegisterForEventUseCase,
                 unregister_from_event_uc: UnregisterFromEventUseCase,
                 list_events_uc: ListEventsUseCase,
                 get_user_registrations_uc: GetUserRegistrationsUseCase):
        self.update_user_data_uc = update_user_data_uc
        self.register_for_event_uc = register_for_event_uc
        self.unregister_from_event_uc = unregister_from_event_uc
        self.list_events_uc = list_events_uc
        self.get_user_registrations_uc = get_user_registrations_uc
    
    def handle(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """Handle incoming JSON message with Pydantic validation."""
        msg_type = message.get('type')
        
        try:
            if msg_type == 'update_user':
                return self._handle_update_user(message)
            elif msg_type == 'register_event':
                return self._handle_register_event(message)
            elif msg_type == 'unregister_event':
                return self._handle_unregister_event(message)
            elif msg_type == 'list_events':
                return self._handle_list_events(message)
            elif msg_type == 'get_user_registrations':
                return self._handle_get_user_registrations(message)
            else:
                logger.error(f"Unknown message type: {msg_type}")
                return {
                    "status": "error",
                    "code": "unknown_type",
                    "event_name": None
                }
        except ValidationError as e:
            logger.error(f"Validation error: {e.errors()}")
            return {
                "status": "error",
                "code": "validation_error",
                "event_name": None
            }
        except Exception as e:
            logger.exception("Unexpected error in message handler")
            return {
                "status": "error",
                "code": "internal_error",
                "event_name": None
            }
    
    def _handle_update_user(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """Handle user update with validation."""
        # Validate Telegram input
        telegram_input = UpdateUserInput(**message)
        
        # Convert to application command
        command = UpdateUserCommand(
            type="update_user",
            user_id=telegram_input.user_id,
            last_name=telegram_input.last_name
        )
        
        # Execute use case
        result = self.update_user_data_uc.execute(command)
        return result.model_dump()
    
    def _handle_register_event(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """Handle event registration with validation."""
        # Validate Telegram input
        telegram_input = RegisterEventInput(**message)
        
        # Convert to application command
        command = RegisterEventCommand(
            type="register_event",
            user_id=telegram_input.user_id,
            event_id=telegram_input.event_id
        )
        
        # Execute use case
        result = self.register_for_event_uc.execute(command)
        return result.model_dump()
    
    def _handle_unregister_event(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """Handle event unregistration with validation."""
        # Validate Telegram input
        telegram_input = UnregisterEventInput(**message)
        
        # Convert to application command
        command = UnregisterEventCommand(
            type="unregister_event",
            user_id=telegram_input.user_id,
            event_id=telegram_input.event_id
        )
        
        # Execute use case
        result = self.unregister_from_event_uc.execute(command)
        return result.model_dump()
    
    def _handle_list_events(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """Handle list events."""
        # Validate Telegram input
        telegram_input = ListEventsInput(**message)
        
        # Convert to application command
        command = ListEventsCommand(type="list_events")
        
        # Execute use case
        result = self.list_events_uc.execute(command)
        return result.model_dump()
    
    def _handle_get_user_registrations(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """Handle get user registrations."""
        user_id = message.get("user_id")
        if not user_id:
            return {
                "status": "error",
                "code": "validation_error",
                "event_name": None
            }
        
        # Convert to application command
        command = GetUserRegistrationsCommand(
            type="get_user_registrations",
            user_id=user_id
        )
        
        # Execute use case
        result = self.get_user_registrations_uc.execute(command)
        return result.model_dump()
