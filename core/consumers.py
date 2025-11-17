# core/consumers.py
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async

class QuizConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.quiz_id = self.scope['url_route']['kwargs']['quiz_id']
        self.quiz_group_name = f'quiz_{self.quiz_id}'
        
        await self.channel_layer.group_add(
            self.quiz_group_name,
            self.channel_name
        )
        
        await self.accept()
    
    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.quiz_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        data = json.loads(text_data)
        message_type = data['type']
        
        if message_type == 'user_joined':
            await self.channel_layer.group_send(
                self.quiz_group_name,
                {
                    'type': 'user_joined_message',
                    'user': data['user']
                }
            )
        elif message_type == 'answer_submitted':
            await self.channel_layer.group_send(
                self.quiz_group_name,
                {
                    'type': 'answer_submitted_message',
                    'user': data['user'],
                    'question': data['question']
                }
            )
    
    async def user_joined_message(self, event):
        await self.send(text_data=json.dumps({
            'type': 'user_joined',
            'user': event['user']
        }))
    
    async def answer_submitted_message(self, event):
        await self.send(text_data=json.dumps({
            'type': 'answer_submitted',
            'user': event['user'],
            'question': event['question']
        }))