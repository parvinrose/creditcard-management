import json
from channels.generic.websocket import WebsocketConsumer
from asgiref.sync import async_to_sync


class NotificationConsumer(WebsocketConsumer):

    def connect(self):
        if self.scope["user"].is_anonymous:
            self.close()
        else:
            self.group_name = f"user_{self.scope['user'].id}"

            async_to_sync(self.channel_layer.group_add)(
                self.group_name,
                self.channel_name
            )
            self.accept()

    def disconnect(self, close_code):
        async_to_sync(self.channel_layer.group_discard)(
            self.group_name,
            self.channel_name
        )

    def new_notification(self, event):
        self.send(text_data=json.dumps({
            "type": "new_notification",
            "message": event["message"]
        }))
