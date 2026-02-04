"""RabbitMQ connection manager and utilities."""
import json
import logging
from typing import Any, Callable, Awaitable

import aio_pika
from aio_pika.abc import AbstractIncomingMessage

from app.core.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)


class RabbitMQClient:
    """RabbitMQ client wrapper using aio-pika."""
    
    def __init__(self):
        self.connection = None
        self.channel = None
        self.url = settings.rabbitmq_url

    async def connect(self):
        """Connect to RabbitMQ."""
        try:
            self.connection = await aio_pika.connect_robust(self.url)
            self.channel = await self.connection.channel()
            # Declare common exchanges if needed
            logger.info("Connected to RabbitMQ")
        except Exception as e:
            logger.error(f"Failed to connect to RabbitMQ: {str(e)}")
            # Don't raise here to allow app startup without MQ (graceful degradation)

    async def close(self):
        """Close connection."""
        if self.connection:
            await self.connection.close()
            logger.info("Closed RabbitMQ connection")

    async def publish(self, queue_name: str, message: dict[str, Any]):
        """Publish a message to a queue."""
        if not self.channel:
            logger.warning("RabbitMQ channel not available. Message not sent.")
            return

        try:
            # Declare queue to ensure it exists
            queue = await self.channel.declare_queue(queue_name, durable=True)
            
            await self.channel.default_exchange.publish(
                aio_pika.Message(
                    body=json.dumps(message).encode(),
                    delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
                ),
                routing_key=queue_name,
            )
            logger.debug(f"Published message to {queue_name}: {message}")
        except Exception as e:
            logger.error(f"Failed to publish message: {str(e)}")

    async def consume(self, queue_name: str, callback: Callable[[dict[str, Any]], Awaitable[None]]):
        """Consume messages from a queue."""
        if not self.channel:
            logger.warning("RabbitMQ channel not available. Consumer not started.")
            return

        try:
            # Declare queue
            queue = await self.channel.declare_queue(queue_name, durable=True)
            
            async def on_message(message: AbstractIncomingMessage):
                async with message.process():
                    try:
                        body = json.loads(message.body.decode())
                        logger.info(f"Received message from {queue_name}: {body}")
                        await callback(body)
                    except Exception as e:
                        logger.error(f"Error processing message: {str(e)}")
                        # Depending on policy, might want to reject/nack
            
            await queue.consume(on_message)
            logger.info(f"Started consuming from {queue_name}")
        except Exception as e:
            logger.error(f"Failed to start consumer: {str(e)}")


mq_client = RabbitMQClient()
