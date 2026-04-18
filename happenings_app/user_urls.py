from django.urls import path
from flask import views
from happenings_app.user_views import *


urlpatterns = [
    path('',indexView.as_view(),name='user_index'),
    path('toggle-like/<int:event_id>/', toggle_like, name='toggle_like'),
    path('view_events/',view_events.as_view(),name='view_events_user'),
    path('view_details/',view_details.as_view(),name='view_details'),
    path('book_tickets/',book_ticketsView.as_view(),name='book_tickets'),
    path('view_bookings/',view_bookings.as_view(),name='view_bookings'),
    path('payment/',paymentView.as_view(),name='payment'),
    path('review/',review.as_view(),name='review'),
    path('ticket_view/<int:id>/',ticket_view.as_view(),name='ticket_view'),
    path('complaint/',complaint.as_view(),name='complaint'),
    path('cancel_booking/',cancel_booking.as_view(),name='cancel_booking'),    
    path('download-ticket/<int:id>/', download_ticket, name='download_ticket'),
    path('view_announcements/', ViewAnnouncements.as_view(), name='view_announcements'),
    path("event/<int:event_id>/highlights/",event_highlights,name="event_highlights"),
    
]
