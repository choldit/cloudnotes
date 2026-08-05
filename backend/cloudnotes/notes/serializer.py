from django.contrib.auth import authenticate, get_user_model
from rest_framework import serializers

from .models import MeetingRecording


User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source='first_name', required=False, allow_blank=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'name', 'is_staff', 'is_superuser']


class RegisterSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)

    def create(self, validated_data):
        email = validated_data['email'].lower()
        user = User.objects.create_user(
            username=email,
            email=email,
            password=validated_data['password'],
            first_name=validated_data['name'],
        )
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs['email'].lower()
        user = authenticate(username=email, password=attrs['password'])
        if not user:
            raise serializers.ValidationError('Invalid email or password.')
        attrs['user'] = user
        return attrs


class MeetingRecordingSerializer(serializers.ModelSerializer):
    owner_name = serializers.CharField(source='owner.first_name', read_only=True)
    owner_email = serializers.CharField(source='owner.email', read_only=True)

    class Meta:
        model = MeetingRecording
        fields = [
            'id',
            'title',
            'audio',
            'notes',
            'transcript',
            'summary',
            'takeaways',
            'owner_name',
            'owner_email',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'transcript', 'summary', 'takeaways', 'created_at', 'updated_at', 'owner_name', 'owner_email']

    def create(self, validated_data):
        owner = self.context['request'].user
        notes = validated_data.get('notes', '').strip()
        title = validated_data['title']
        audio = validated_data['audio']

        transcript = f'Transcript placeholder for {title}. Uploaded audio file: {audio.name}. {notes or "No notes were provided."}'
        summary = f'{title} was uploaded successfully and is ready for transcription review.'
        takeaways = [
            f'Review the {title} recording.',
            'Confirm owners and deadlines before the next meeting.',
            'Replace the placeholder transcript with AI output.',
        ]

        return MeetingRecording.objects.create(
            owner=owner,
            title=title,
            audio=audio,
            notes=notes,
            transcript=transcript,
            summary=summary,
            takeaways=takeaways,
        )