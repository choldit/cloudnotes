from django.contrib import admin

from .models import MeetingRecording


@admin.register(MeetingRecording)
class MeetingRecordingAdmin(admin.ModelAdmin):
	list_display = ('title', 'owner', 'created_at')
	search_fields = ('title', 'owner__username', 'owner__email')
	list_filter = ('created_at',)
