from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from .models import MeetingRecording


User = get_user_model()


class RecordingPrivacyTests(APITestCase):
	def setUp(self):
		self.user_one = User.objects.create_user(username='alice@example.com', email='alice@example.com', password='password123', first_name='Alice')
		self.user_two = User.objects.create_user(username='bob@example.com', email='bob@example.com', password='password123', first_name='Bob')
		self.admin_user = User.objects.create_user(username='admin@example.com', email='admin@example.com', password='password123', first_name='Admin')
		self.admin_user.is_staff = True
		self.admin_user.save()
		self.user_one_token = Token.objects.create(user=self.user_one)
		self.user_two_token = Token.objects.create(user=self.user_two)
		self.admin_token = Token.objects.create(user=self.admin_user)

	def auth(self, token):
		self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')

	def sample_audio(self):
		return SimpleUploadedFile('meeting.mp3', b'fake-audio-bytes', content_type='audio/mpeg')

	def test_only_owner_can_list_recordings(self):
		MeetingRecording.objects.create(
			owner=self.user_one,
			title='Team sync',
			audio=self.sample_audio(),
			notes='Discuss roadmap',
			transcript='Transcript',
			summary='Summary',
			takeaways=['Follow up'],
		)

		self.auth(self.user_two_token)
		response = self.client.get('/api/recordings/')

		self.assertEqual(response.status_code, 200)
		self.assertEqual(response.data, [])

	def test_anonymous_user_cannot_upload_recording(self):
		response = self.client.post(
			'/api/recordings/',
			data={
				'title': 'Unauthorized upload',
				'notes': 'Should be rejected',
				'audio': self.sample_audio(),
			},
			format='multipart',
		)

		self.assertEqual(response.status_code, 401)

	def test_owner_can_upload_and_retrieve_own_recording(self):
		self.auth(self.user_one_token)
		response = self.client.post(
			'/api/recordings/',
			data={
				'title': 'Planning review',
				'notes': 'Need action items',
				'audio': self.sample_audio(),
			},
			format='multipart',
		)

		self.assertEqual(response.status_code, 201)
		recording_id = response.data['id']

		detail = self.client.get(f'/api/recordings/{recording_id}/')
		self.assertEqual(detail.status_code, 200)
		self.assertEqual(detail.data['title'], 'Planning review')
		self.assertTrue(detail.data['takeaways'])

	def test_other_user_cannot_retrieve_recording(self):
		recording = MeetingRecording.objects.create(
			owner=self.user_one,
			title='Private review',
			audio=self.sample_audio(),
			notes='Confidential',
			transcript='Transcript',
			summary='Summary',
			takeaways=['Next step'],
		)

		self.auth(self.user_two_token)
		response = self.client.get(f'/api/recordings/{recording.id}/')

		self.assertEqual(response.status_code, 404)

	def test_stats_are_limited_to_logged_in_user(self):
		MeetingRecording.objects.create(
			owner=self.user_one,
			title='Alice private',
			audio=self.sample_audio(),
			notes='Alice note',
			transcript='Transcript',
			summary='Summary',
			takeaways=['Next step'],
		)
		MeetingRecording.objects.create(
			owner=self.user_two,
			title='Bob private',
			audio=self.sample_audio(),
			notes='',
			transcript='Transcript',
			summary='Summary',
			takeaways=['Next step'],
		)

		self.auth(self.user_one_token)
		response = self.client.get('/api/stats/')

		self.assertEqual(response.status_code, 200)
		self.assertEqual(response.data['total_recordings'], 1)
		self.assertEqual(response.data['owned_recordings'], 1)
		self.assertNotIn('admin_overview', response.data)

	def test_admin_can_see_overview_for_all_users(self):
		MeetingRecording.objects.create(
			owner=self.user_one,
			title='Alice private',
			audio=self.sample_audio(),
			notes='Alice note',
			transcript='Transcript',
			summary='Summary',
			takeaways=['Next step'],
		)
		MeetingRecording.objects.create(
			owner=self.user_two,
			title='Bob private',
			audio=self.sample_audio(),
			notes='',
			transcript='Transcript',
			summary='Summary',
			takeaways=['Next step'],
		)

		self.auth(self.admin_token)
		response = self.client.get('/api/stats/')

		self.assertEqual(response.status_code, 200)
		self.assertEqual(response.data['admin_overview']['total_recordings'], 2)
		self.assertEqual(response.data['admin_overview']['total_users'], 2)
		self.assertEqual(len(response.data['user_recordings']), 2)
