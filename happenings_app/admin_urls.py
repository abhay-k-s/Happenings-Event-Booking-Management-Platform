from django.urls import path
from happenings_app.admin_views import *

urlpatterns = [
    path('',indexView.as_view(),name='admin_index'),
    path('verify_organizers', verify_organizersview.as_view(),name='verify_organizers'),
    path('approved_organizers', approved_organizers.as_view(),name='approved_organizers'),
    path('reject_organizers', reject_organizers.as_view(),name='reject_organizers'),
    path('verify_event', verify_eventview.as_view(),name='verify_event'),
    path('approve_event', approve_event.as_view(),name='approve_event'),
    path('reject_event', reject_event.as_view(),name='reject_event'),
    path('view_user_bookings', view_user_bookings.as_view(), name='view_user_bookings'),
    path('view_user', view_user.as_view(), name='view_user'),
    path('view_complaint', view_complaint.as_view(), name='view_complaint'),
    path('announcement', announcementView.as_view(), name='announcement'),
    path('delete_announcement', delete_announcement.as_view(), name='delete_announcement'),
]