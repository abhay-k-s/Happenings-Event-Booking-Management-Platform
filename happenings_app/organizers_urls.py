from django.urls import path
from flask import views
from happenings_app.organizers_views import *

urlpatterns = [
    path('', indexView.as_view(), name='organizers_index'),
    
    path('add_event/', eventview.as_view(), name='eventview'),
    path('view_events/', view_events.as_view(), name='view_events'),
    path('remove_event/', remove_event.as_view(), name='remove_event'),
    path('edit_event/', edit_eventView.as_view(), name='edit_event'),
    
    path('user_bookings/', user_bookings, name='user_bookings'),
    path('approve_booking/', approve_booking.as_view(), name='approve_booking'),
    path('reject_booking/', reject_booking.as_view(), name='reject_booking'),
    
    path('view_ratings/', view_ratings.as_view(), name='view_ratings_organizers'),
    path('add_attendees/', add_attendance.as_view(), name='add_attendees'),
    path('view_attendees/', view_attendees.as_view(), name='view_attendees'),

    path('mark_attendance/', mark_attendance, name='mark_attendance'),
    path('broadcast_message/<int:event_id>/', broadcast_event_message, name='broadcast_event_message'),

    path('manage-artists/',ManageArtistsView.as_view(), name='manage_artists'),
    path('delete-artist/<int:id>/',DeleteArtistView.as_view(), name='delete_artist'),
    path('event/<int:event_id>/highlights/', manage_highlights.as_view(), name='manage_highlights'),
    path('delete-highlight/<int:id>/', delete_highlight.as_view(), name='delete_highlight'),
    path('export-log-pdf/', export_attendees_pdf.as_view(), name='export_attendees_pdf'),
]