from rest_framework import permissions, status, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import MeetingRecording
from .serializer import LoginSerializer, MeetingRecordingSerializer, RegisterSerializer, UserSerializer


class RegisterView(APIView):
	permission_classes = [permissions.AllowAny]

	def post(self, request):
		serializer = RegisterSerializer(data=request.data)
		serializer.is_valid(raise_exception=True)
		user = serializer.save()
		token, _ = Token.objects.get_or_create(user=user)
		return Response({'token': token.key, 'user': UserSerializer(user).data}, status=status.HTTP_201_CREATED)


class LoginView(APIView):
	permission_classes = [permissions.AllowAny]

	def post(self, request):
		serializer = LoginSerializer(data=request.data)
		serializer.is_valid(raise_exception=True)
		user = serializer.validated_data['user']
		token, _ = Token.objects.get_or_create(user=user)
		return Response({'token': token.key, 'user': UserSerializer(user).data})


class LogoutView(APIView):
	def post(self, request):
		Token.objects.filter(user=request.user).delete()
		return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(APIView):
	def get(self, request):
		return Response(UserSerializer(request.user).data)


class MeetingRecordingViewSet(viewsets.ModelViewSet):
	serializer_class = MeetingRecordingSerializer
	permission_classes = [permissions.IsAuthenticated]
	parser_classes = [MultiPartParser, FormParser]

	def get_queryset(self):
		return MeetingRecording.objects.filter(owner=self.request.user)

	def perform_create(self, serializer):
		serializer.save(owner=self.request.user)


class StatsView(APIView):
	def get(self, request):
		owned_recordings = MeetingRecording.objects.filter(owner=request.user)
		stats = {
			'total_recordings': owned_recordings.count(),
			'recordings_with_notes': owned_recordings.exclude(notes='').count(),
			'owned_recordings': owned_recordings.count(),
		}

		if request.user.is_staff or request.user.is_superuser:
			all_recordings = MeetingRecording.objects.select_related('owner').all()
			per_user = {}

			for recording in all_recordings:
				owner = recording.owner
				owner_key = str(owner.pk)
				if owner_key not in per_user:
					per_user[owner_key] = {
						'user': owner.get_full_name() or owner.username,
						'email': owner.email,
						'recordings': 0,
					}
				per_user[owner_key]['recordings'] += 1

			stats['admin_overview'] = {
				'total_recordings': all_recordings.count(),
				'total_users': len(per_user),
			}
			stats['user_recordings'] = list(per_user.values())

		return Response(stats)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def health_check(request):
	return Response({'status': 'ok'})
