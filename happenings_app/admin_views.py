from django.shortcuts import render, redirect
from django.views.generic import TemplateView, View
from django.contrib.auth.models import User
from happenings_app.models import *
from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponse

from django.shortcuts import render
from django.views.generic import TemplateView
from django.db.models import Sum
from django.utils import timezone
import datetime

from django.shortcuts import render
from django.views.generic import TemplateView
from django.db.models import Sum
from django.utils import timezone
import datetime

class indexView(TemplateView):
    template_name = 'admin/index.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        today = timezone.now()
        
        total_earnings_dec = Booking.objects.aggregate(Sum('Total_price'))['Total_price__sum'] or 0
        total_earnings = float(total_earnings_dec)

        bookings_count = Booking.objects.count()
        users_count = UserSignup.objects.count()
        organizers_count = OrganizerSignup.objects.count()

        earnings_growth = 12.5 
        bookings_growth = 8.4

        chart_labels = []
        chart_data = []

        for i in range(5, -1, -1):
            target_date = today - datetime.timedelta(days=i*30)
            val_dec = Booking.objects.filter(
                booked_on__year=target_date.year, 
                booked_on__month=target_date.month
            ).aggregate(Sum('Total_price'))['Total_price__sum'] or 0
            
            chart_data.append(float(val_dec)) 
            chart_labels.append(target_date.strftime('%b'))

        traffic_data = [int(users_count), int(organizers_count), int(bookings_count)]
        recent_bookings = Booking.objects.select_related('user', 'event').order_by('-booked_on')[:5]
        recent_complaints = Complaint.objects.select_related('user').order_by('-created_at')[:5]

        print("Bookings found:", len(recent_bookings))
        print("Complaints found:", len(recent_complaints))

        context.update({
            'total_earnings': total_earnings,
            'earnings_growth': earnings_growth,
            'bookings_count': bookings_count,
            'bookings_growth': bookings_growth,
            'users_count': users_count,
            'organizers_count': organizers_count,
            'chart_labels': chart_labels,
            'chart_data': chart_data,
            'traffic_data': traffic_data,
            
            'recent_bookings': recent_bookings,
            'recent_complaints': recent_complaints,
        })
        return context


class verify_organizersview(TemplateView):
    template_name = 'admin/verify_organizers.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['all_organizers'] = OrganizerSignup.objects.select_related('user').all().order_by('-id')
        return context    
    

class approved_organizers(View):
    def dispatch(self, request, *args, **kwargs):
        id=request.GET['id']
        user=User.objects.get(id=id)
        user.last_name='1'
        user.save()
        return redirect('verify_organizers')
        
class reject_organizers(View):
    def dispatch(self, request, *args, **kwargs):
        id=request.GET['id']
        user=User.objects.get(id=id)
        user.last_name='2'
        user.save()
        return redirect('verify_organizers')

class verify_eventview(TemplateView):
    template_name='admin/verify_event.html'

    def get_context_data(self, **kwargs):
        context=super().get_context_data(**kwargs)
        events= Event.objects.all()
        context['events']=events
        return context
    
class approve_event(View):
    def dispatch(self, request, *args, **kwargs):
        id=request.GET['id']
        event=Event.objects.get(id=id)
        event.status='approved'
        event.save()
        return redirect('verify_event')
class reject_event(View):
    def dispatch(self, request, *args, **kwargs):
        id=request.GET['id']
        event=Event.objects.get(id=id)
        event.status='rejected'
        event.save()
        return redirect('verify_event')
    
class view_user_bookings(TemplateView):
    template_name = 'admin/view_user_bookings.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['bookings'] = Booking.objects.select_related('user', 'event').all().order_by('-booked_on')
        return context
    

class view_user(TemplateView):
    template_name = 'admin/view_user.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        users = UserSignup.objects.select_related('user').all().order_by('-id')
        context['users'] = users
        context['total_users'] = users.count()  
        return context
    
    
class view_complaint(TemplateView):
    template_name='admin/view_complaint.html'

    def get_context_data(self, **kwargs):
        context=super().get_context_data(**kwargs)
        complaints=Complaint.objects.all()
        context['complaints']=complaints
        return context


class announcementView(TemplateView):
    template_name = 'admin/announcement.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['announcements'] = Anouncement.objects.select_related('user').all().order_by('-created_at')
        return context
    
    def post(self, request, *args, **kwargs):
        title = request.POST.get('title')
        message = request.POST.get('message')
        user = request.user 

        Anouncement.objects.create(
            user=user,
            title=title,
            message=message
        )
        return redirect('announcement')
    
class delete_announcement(View):
    def dispatch(self, request, *args, **kwargs):
        id = request.GET.get('id')
        Anouncement.objects.filter(id=id).delete()
        return redirect('announcement')