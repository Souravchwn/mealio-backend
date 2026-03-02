"""Webhook service for sending notifications to external platforms."""

import httpx
import json
from typing import Dict, Any, Optional
from loguru import logger

from app.config import settings
from app.models.webhook import WebhookType, WebhookEvent


async def send_webhook_notification(
    webhook_type: WebhookType,
    event: WebhookEvent,
    data: Dict[str, Any],
    webhook_url: Optional[str] = None,
    webhook_token: Optional[str] = None,
    chat_id: Optional[str] = None
) -> bool:
    """
    Send webhook notification to external platform.
    
    Args:
        webhook_type: Type of webhook (Telegram/Discord)
        event: Event type
        data: Event data
        webhook_url: Webhook URL (for Discord) or API URL (for Telegram)
        webhook_token: Bot token (for Telegram)
        chat_id: Chat ID (for Telegram)
        
    Returns:
        bool: True if notification sent successfully
    """
    try:
        if webhook_type == WebhookType.TELEGRAM:
            return await send_telegram_notification(event, data, webhook_token, chat_id)
        elif webhook_type == WebhookType.DISCORD:
            return await send_discord_notification(event, data, webhook_url)
        else:
            logger.error(f"Unknown webhook type: {webhook_type}")
            return False
    except Exception as e:
        logger.error(f"Failed to send webhook notification: {str(e)}")
        return False


async def send_telegram_notification(
    event: WebhookEvent,
    data: Dict[str, Any],
    bot_token: Optional[str] = None,
    chat_id: Optional[str] = None
) -> bool:
    """
    Send notification to Telegram.
    
    Args:
        event: Event type
        data: Event data
        bot_token: Telegram bot token
        chat_id: Telegram chat ID
        
    Returns:
        bool: True if notification sent successfully
    """
    token = bot_token or settings.TELEGRAM_BOT_TOKEN
    chat = chat_id or settings.TELEGRAM_CHAT_ID
    
    if not token or not chat:
        logger.warning("Telegram credentials not configured")
        return False
    
    message = format_telegram_message(event, data)
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    
    payload = {
        "chat_id": chat,
        "text": message,
        "parse_mode": "Markdown"
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, timeout=10.0)
            response.raise_for_status()
            logger.info(f"Telegram notification sent for event: {event}")
            return True
    except Exception as e:
        logger.error(f"Failed to send Telegram notification: {str(e)}")
        return False


async def send_discord_notification(
    event: WebhookEvent,
    data: Dict[str, Any],
    webhook_url: Optional[str] = None
) -> bool:
    """
    Send notification to Discord.
    
    Args:
        event: Event type
        data: Event data
        webhook_url: Discord webhook URL
        
    Returns:
        bool: True if notification sent successfully
    """
    url = webhook_url or settings.DISCORD_WEBHOOK_URL
    
    if not url:
        logger.warning("Discord webhook URL not configured")
        return False
    
    embed = format_discord_embed(event, data)
    
    payload = {
        "embeds": [embed]
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, timeout=10.0)
            response.raise_for_status()
            logger.info(f"Discord notification sent for event: {event}")
            return True
    except Exception as e:
        logger.error(f"Failed to send Discord notification: {str(e)}")
        return False


def format_telegram_message(event: WebhookEvent, data: Dict[str, Any]) -> str:
    """Format message for Telegram."""
    if event == WebhookEvent.MEMBER_JOINED:
        return f"🎉 *New Member Joined*\n\n{data.get('member_name')} has joined {data.get('mess_name')}!"
    
    elif event == WebhookEvent.MEMBER_LEFT:
        return f"👋 *Member Left*\n\n{data.get('member_name')} has left {data.get('mess_name')}."
    
    elif event == WebhookEvent.EXPENSE_ADDED:
        return f"💰 *New Expense Added*\n\n{data.get('user_name')} added an expense:\n*Amount:* ₹{data.get('amount')}\n*Category:* {data.get('category')}\n*Description:* {data.get('description')}"
    
    elif event == WebhookEvent.DUTY_ASSIGNED:
        return f"📋 *Duty Assigned*\n\n{data.get('user_name')} has been assigned {data.get('duty_type')} duty for {data.get('date')}."
    
    elif event == WebhookEvent.LOW_STOCK:
        return f"⚠️ *Low Stock Alert*\n\n{data.get('item_name')} is running low!\n*Current:* {data.get('quantity')} {data.get('unit')}\n*Minimum:* {data.get('min_quantity')} {data.get('unit')}"
    
    elif event == WebhookEvent.MEAL_REMINDER:
        return f"🍽️ *Meal Reminder*\n\nReminder for {data.get('meal_type')} today!"
    
    return f"Event: {event}\nData: {json.dumps(data)}"


def format_discord_embed(event: WebhookEvent, data: Dict[str, Any]) -> Dict[str, Any]:
    """Format embed for Discord."""
    color_map = {
        WebhookEvent.MEMBER_JOINED: 0x00FF00,  # Green
        WebhookEvent.MEMBER_LEFT: 0xFF0000,  # Red
        WebhookEvent.EXPENSE_ADDED: 0xFFAA00,  # Orange
        WebhookEvent.DUTY_ASSIGNED: 0x0099FF,  # Blue
        WebhookEvent.LOW_STOCK: 0xFF6600,  # Dark orange
        WebhookEvent.MEAL_REMINDER: 0x9900FF,  # Purple
    }
    
    embed = {
        "color": color_map.get(event, 0x808080),
        "timestamp": data.get("timestamp"),
    }
    
    if event == WebhookEvent.MEMBER_JOINED:
        embed["title"] = "🎉 New Member Joined"
        embed["description"] = f"{data.get('member_name')} has joined {data.get('mess_name')}!"
    
    elif event == WebhookEvent.MEMBER_LEFT:
        embed["title"] = "👋 Member Left"
        embed["description"] = f"{data.get('member_name')} has left {data.get('mess_name')}."
    
    elif event == WebhookEvent.EXPENSE_ADDED:
        embed["title"] = "💰 New Expense Added"
        embed["fields"] = [
            {"name": "Added by", "value": data.get('user_name'), "inline": True},
            {"name": "Amount", "value": f"₹{data.get('amount')}", "inline": True},
            {"name": "Category", "value": data.get('category'), "inline": True},
            {"name": "Description", "value": data.get('description'), "inline": False},
        ]
    
    elif event == WebhookEvent.DUTY_ASSIGNED:
        embed["title"] = "📋 Duty Assigned"
        embed["fields"] = [
            {"name": "Member", "value": data.get('user_name'), "inline": True},
            {"name": "Duty Type", "value": data.get('duty_type'), "inline": True},
            {"name": "Date", "value": data.get('date'), "inline": True},
        ]
    
    elif event == WebhookEvent.LOW_STOCK:
        embed["title"] = "⚠️ Low Stock Alert"
        embed["fields"] = [
            {"name": "Item", "value": data.get('item_name'), "inline": True},
            {"name": "Current Stock", "value": f"{data.get('quantity')} {data.get('unit')}", "inline": True},
            {"name": "Minimum Required", "value": f"{data.get('min_quantity')} {data.get('unit')}", "inline": True},
        ]
    
    elif event == WebhookEvent.MEAL_REMINDER:
        embed["title"] = "🍽️ Meal Reminder"
        embed["description"] = f"Reminder for {data.get('meal_type')} today!"
    
    return embed
