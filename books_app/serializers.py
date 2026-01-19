from rest_framework import serializers
from .models import Message

# ... existing serializers ...

class MessageSerializer(serializers.ModelSerializer):
    sender_username = serializers.CharField(source='sender.username', read_only=True)
    recipient_username = serializers.CharField(source='recipient.username', read_only=True)

    class Meta:
        model = Message
        fields = ['id', 'sender_username', 'recipient_username', 'content', 'created_at', 'is_read']
        read_only_fields = ['sender', 'created_at', 'is_read']

class MessageCreateSerializer(serializers.ModelSerializer):
    recipient_username = serializers.CharField(write_only=True)

    class Meta:
        model = Message
        fields = ['recipient_username', 'content']

    def create(self, validated_data):
        recipient_username = validated_data.pop('recipient_username')
        try:
            recipient = User.objects.get(username=recipient_username)
        except User.DoesNotExist:
            raise serializers.ValidationError({'recipient_username': 'User does not exist'})

        sender = self.context['request'].user
        return Message.objects.create(
            sender=sender,
            recipient=recipient,
            **validated_data
        ) 