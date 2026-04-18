from urllib import request
from django.shortcuts import render,redirect
from django.views.generic import TemplateView,View
from django.contrib.auth.models import User
from happenings_app.models import *
from django.contrib.auth import authenticate,login,logout
from django.http import HttpResponse
from django.utils import timezone
from datetime import datetime
from django.core.mail import send_mail, EmailMessage
from django.conf import settings
from django.contrib import messages
from django.shortcuts import get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView
from django.urls import reverse
import json
from django.db.models import Sum
from django.db.models.functions import ExtractMonth
import datetime
from django.http import HttpResponse
from django.views import View
from reportlab.lib.pagesizes import letter, landscape
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.platypus import Table, TableStyle




class indexView(TemplateView):
    template_name = 'organizers/index.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        organizer = OrganizerSignup.objects.get(user=self.request.user)
        
        current_year = timezone.now().year
        selected_year = int(self.request.GET.get('year', current_year))
        context['selected_year'] = selected_year

        context['active_events_count'] = Event.objects.filter(organizer=organizer, status='approved').count()

        monthly_revenue_query = Booking.objects.filter(
            event__organizer=organizer,
            Status='paid',
            event__date__year=selected_year
        ).annotate(
            month=ExtractMonth('event__date')
        ).values('month').annotate(
            total_revenue=Sum('Total_price')
        ).order_by('month')

        revenue_data = [0] * 12 
        yearly_total = 0
        
        for entry in monthly_revenue_query:
            month_index = entry['month'] - 1 # Convert 1-12 to 0-11 index
            revenue = entry['total_revenue'] or 0
            revenue_data[month_index] = revenue
            yearly_total += revenue

        context['revenue_data_json'] = json.dumps(revenue_data)
        context['yearly_total'] = yearly_total

        available_years = Event.objects.filter(organizer=organizer).dates('date', 'year').reverse()
        years_list = [d.year for d in available_years]
        if current_year not in years_list:
            years_list.insert(0, current_year)
        context['available_years'] = years_list

        return context
    


class eventview(TemplateView):
    template_name = 'organizers/add_event.html'

    def post(self, request, *args, **kwargs):
        title = request.POST["title"]
        venue = request.POST["venue"]
        date = request.POST["date"]
        time = request.POST["time"]
        genre = request.POST["genre"]
        description = request.POST["description"]
        vip_price = request.POST["vip_price"]
        vip_capacity = request.POST["vip_capacity"]
        standard_price = request.POST["standard_price"]
        standard_capacity = request.POST["capacity"]
        image = request.FILES["image"]

        eb_date = request.POST.get("early_bird_date")
        eb_vip = request.POST.get("early_bird_vip")
        eb_std = request.POST.get("early_bird_standard")

        organizer = OrganizerSignup.objects.get(user=request.user)
        
        event = Event.objects.create(
            organizer=organizer, title=title, venue=venue, date=date, 
            time=time, gener=genre, description=description, 
            vip_price=vip_price, vip_capacity=vip_capacity, 
            standard_price=standard_price, standard_capacity=standard_capacity, 
            image=image,
            
            early_bird_end_date=eb_date if eb_date else None,
            early_bird_vip_price=eb_vip if eb_vip else None,
            early_bird_standard_price=eb_std if eb_std else None
        )
        return HttpResponse(f"<script>alert('Event added successfully');window.location='/organizers/'</script>")
    

class view_events(TemplateView):
    template_name = 'organizers/view_events.html'

    def get_context_data(self, **kwargs):
        context=super().get_context_data(**kwargs)
        organizers=OrganizerSignup.objects.get(user=self.request.user)
        events=Event.objects.filter(organizer_id=organizers.id)
        context['events']=events
        return context
    
class remove_event(View):
    def dispatch(self, request, *args, **kwargs):
        id=request.GET['id']
        event=Event.objects.get(id=id)
        event.delete()
        return redirect('view_events')
    
class edit_eventView(TemplateView):
    template_name = 'organizers/edit_event.html'
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        event_id = self.request.GET.get('id')
        context['event'] = Event.objects.get(id=event_id)
        return context

    def post(self, request, *args, **kwargs):
        id = request.GET['id']
        event = Event.objects.get(id=id)
        
        # ... existing updates ...
        event.title = request.POST["title"]
        event.venue = request.POST["venue"]
        event.date = request.POST["date"]
        event.time = request.POST["time"]
        event.gener = request.POST["genre"]
        event.description = request.POST["description"]
        event.vip_price = request.POST["vip_price"]
        event.vip_capacity = request.POST["vip_capacity"]
        event.standard_price = request.POST["standard_price"]
        event.standard_capacity = request.POST["capacity"]

        # NEW: Update Early Bird Data
        eb_date = request.POST.get("early_bird_date")
        event.early_bird_end_date = eb_date if eb_date else None
        
        eb_vip = request.POST.get("early_bird_vip")
        event.early_bird_vip_price = eb_vip if eb_vip else None
        
        eb_std = request.POST.get("early_bird_standard")
        event.early_bird_standard_price = eb_std if eb_std else None

        if "image" in request.FILES:
            event.image = request.FILES["image"]
            
        event.save()
        return HttpResponse(f"<script>alert('Event updated successfully');window.location='/organizers/view_events/'</script>")

    
def user_bookings(request):
    organizer = OrganizerSignup.objects.get(user=request.user)
    my_events = Event.objects.filter(organizer=organizer)
    event_id = request.GET.get('event_id')
    if event_id and event_id != "all":
        bookings = Booking.objects.filter(event_id=event_id, event__organizer=organizer)
        selected_event = Event.objects.get(id=event_id)
    else:
        bookings = Booking.objects.filter(event__organizer=organizer)
        selected_event = None
    return render(request, 'organizers/user_bookings.html', {
        'bookings': bookings,
        'my_events': my_events,
        'selected_event': selected_event
    })

class approve_booking(View):
    def dispatch(self, request, *args, **kwargs):
        id=request.GET['id']
        booking=Booking.objects.get(id=id)
        booking.Status='approved'
        booking.save()
        return redirect('user_bookings')
    
class reject_booking(View):
    def dispatch(self, request, *args, **kwargs):
        id=request.GET['id']
        booking=Booking.objects.get(id=id)
        booking.Status='rejected'
        booking.save()
        return redirect('user_bookings')
    
class view_ratings(TemplateView):
    template_name = 'organizers/view_ratings.html'

    def get_context_data(self, **kwargs):
        context=super().get_context_data(**kwargs)
        organizers=OrganizerSignup.objects.get(user=self.request.user)
        bookings=Booking.objects.filter(event__organizer_id=organizers.id,Status='paid')
        ratings=Rating.objects.filter(booking_id__in=bookings)
        context['ratings']=ratings
        return context
    
class add_attendance(TemplateView):
    template_name = 'organizers/add_attendees.html'

    def get_context_data(self, **kwargs):
        context=super().get_context_data(**kwargs)
        context['attendees'] = Booking.objects.all()
        return context
    
    def post(self,request,*args,**kwargs):
        attendee_id = request.POST.get("attendee_name")
        joining_time = request.POST.get("joining_time")
        booking=Booking.objects.get(id=attendee_id)
        Attendee.objects.create(booking=booking,joined_time=joining_time)
        return HttpResponse(f"<script>alert('Attendance added successfully');window.location='/organizers/'</script>")
    

class view_attendees(TemplateView):
    template_name = 'organizers/view_attendees.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        organizer = OrganizerSignup.objects.get(user=self.request.user)
        my_events = Event.objects.filter(organizer=organizer)
        context['my_events'] = my_events
        event_id = self.request.GET.get('event_id')
        attendees = Attendee.objects.filter(booking__event__organizer=organizer)
        if event_id and event_id != "all":
            attendees = attendees.filter(booking__event_id=event_id)
            context['selected_event'] = int(event_id)
            
        context['attendees'] = attendees.order_by('-id')
        return context
    
    

def mark_attendance(request):
    booking_id = request.GET.get('id')
    booking = Booking.objects.get(id=booking_id)
    
    if not Attendee.objects.filter(booking=booking).exists():
        Attendee.objects.create(
            booking=booking,
            joined_time=datetime.now().strftime("%H:%M:%S")
        )
        messages.success(request, f"{booking.name} checked in.")
    
    return redirect('user_bookings')


from django.core.mail import send_mail

def broadcast_event_message(request, event_id):
    if request.method == "POST":
        subject = request.POST.get('subject')
        message_body = request.POST.get('message')
        event = Event.objects.get(id=event_id)
        
        recipient_list = Booking.objects.filter(
            event=event, 
            Status__in=['paid', 'approved']
        ).values_list('email', flat=True).distinct()

        if recipient_list:
            try:
                # Send the email
                send_mail(
                    subject=f"[{event.title}] {subject}",
                    message=message_body,
                    from_email=settings.EMAIL_HOST_USER,
                    recipient_list=list(recipient_list),
                    fail_silently=False,
                )
                messages.success(request, f"Broadcast sent to {len(recipient_list)} attendees!")
            except Exception as e:
                messages.error(request, f"Mail Error: {str(e)}")
        else:
            messages.warning(request, "No registered attendees found to message.")

    return redirect('user_bookings')




def broadcast_event_message(request, event_id):
    if request.method == "POST":
        event = get_object_or_404(Event, id=event_id)
        subject = request.POST.get('subject')
        message_body = request.POST.get('message')
        
        print(f"\n--- INITIATING BROADCAST FOR: {event.title} ---")
        
        recipient_list = list(Booking.objects.filter(
            event=event, 
            Status__in=['paid', 'approved']
        ).values_list('email', flat=True).distinct())

        print(f"1. Recipients found: {len(recipient_list)}")
        print(f"2. Email list: {recipient_list}")

        if recipient_list:
            try:
                print("3. Attempting to contact Google SMTP...")
                email = EmailMessage(
                    subject=f"[{event.title.upper()}] {subject}",
                    body=message_body,
                    from_email=settings.EMAIL_HOST_USER,
                    to=[settings.EMAIL_HOST_USER],
                    bcc=recipient_list,
                )
                email.send(fail_silently=False) 
                
                print("4. SUCCESS: Email dispatched to SMTP server!\n")
                messages.success(request, f"Broadcast sent to {len(recipient_list)} attendees.")
            
            except Exception as e:
                print(f"❌ CRITICAL SMTP ERROR: {str(e)}\n")
                messages.error(request, f"Mail Error: {str(e)}")
        else:
            print("⚠️ WARNING: Recipient list is empty. No emails sent.\n")
            messages.warning(request, "No verified attendees found.")

    return redirect(f'/organizers/user_bookings/?event_id={event_id}')





class ManageArtistsView(LoginRequiredMixin, ListView):
    model = Artist
    template_name = 'organizers/manage_artists.html'
    context_object_name = 'artists'

    def get_queryset(self):
        organizer = get_object_or_404(OrganizerSignup, user=self.request.user)
        return Artist.objects.filter(organizer=organizer).order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        organizer = get_object_or_404(OrganizerSignup, user=self.request.user)
        context['my_events'] = Event.objects.filter(organizer=organizer).order_by('-date')
        return context

    def post(self, request, *args, **kwargs):
        organizer = get_object_or_404(OrganizerSignup, user=request.user)
        
        name = request.POST.get('name')
        role = request.POST.get('role')
        image = request.FILES.get('image')
        instagram = request.POST.get('instagram_link')
        spotify = request.POST.get('spotify_link')
        event_id = request.POST.get('event_id')
        linked_event = None
        if event_id:
            linked_event = get_object_or_404(Event, id=event_id, organizer=organizer)

        Artist.objects.create(
            organizer=organizer,
            event=linked_event, 
            name=name,
            role=role,
            image=image,
            instagram_link=instagram,
            spotify_link=spotify
        )
        
        messages.success(request, f"{name} has been added to your roster.")
        return redirect('manage_artists')
    

class DeleteArtistView(LoginRequiredMixin, View):
    def get(self, request, id, *args, **kwargs):
        artist = get_object_or_404(Artist, id=id, organizer__user=request.user)
        artist_name = artist.name
        
        artist.delete()
        messages.success(request, f"{artist_name} removed from roster.")
        
        return redirect('manage_artists')
    


class manage_highlights(TemplateView):
    template_name = 'organizers/manage_highlights.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        event_id = self.kwargs['event_id']
        
        context['event'] = Event.objects.get(id=event_id)
        context['highlights'] = EventHighlight.objects.filter(event_id=event_id).order_by('-created_at')
        return context
    
    def post(self, request, *args, **kwargs):
        event_id = self.kwargs['event_id']
        event = Event.objects.get(id=event_id)
        
        files = request.FILES.getlist('media_files')
        
        if files:
            for f in files:
                file_type = 'video' if f.content_type.startswith('video') else 'image'
                EventHighlight.objects.create(event=event, media=f, media_type=file_type)
            
            redirect_url = reverse('manage_highlights', kwargs={'event_id': event_id})
            return HttpResponse(f"<script>alert('Successfully uploaded {len(files)} files');window.location='{redirect_url}'</script>")
        else:
            redirect_url = reverse('manage_highlights', kwargs={'event_id': event_id})
            return HttpResponse(f"<script>alert('Please select files to upload.');window.location='{redirect_url}'</script>")


class delete_highlight(View):
    def dispatch(self, request, *args, **kwargs):
        highlight_id = self.kwargs['id']
        highlight = EventHighlight.objects.get(id=highlight_id)
        
        event_id = highlight.event.id
        highlight.delete()
        
        redirect_url = reverse('manage_highlights', kwargs={'event_id': event_id})
        return redirect(redirect_url)

from django.utils import timezone
class export_attendees_pdf(View):
    def get(self, request, *args, **kwargs):
        organizer = OrganizerSignup.objects.get(user=request.user)
        event_id = request.GET.get('event_id', 'all')

        attendees = Attendee.objects.filter(booking__event__organizer=organizer).order_by('-id')
        report_subtitle = "Global Deployment: All Events"

        if event_id and event_id != "all":
            attendees = attendees.filter(booking__event_id=event_id)
            try:
                event_obj = Event.objects.get(id=event_id)
                report_subtitle = f"Event Target: {event_obj.title.upper()}"
            except Event.DoesNotExist:
                pass

        today = timezone.now().date()

        # 2. PDF Response Setup
        response = HttpResponse(content_type='application/pdf')
        filename = f"Attendee_Log_{today}.pdf"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'

        p = canvas.Canvas(response, pagesize=landscape(letter))
        width, height = landscape(letter)

        # --- Header Branding ---
        p.setFont("Helvetica-Bold", 20)
        p.setFillColor(colors.HexColor("#6366f1")) 
        p.drawString(50, height - 50, "HAPPENINGS - LIVE ATTENDEE LOG")
        
        p.setFont("Helvetica-Bold", 12)
        p.setFillColor(colors.black)
        p.drawString(50, height - 70, report_subtitle)
        
        p.setFont("Helvetica", 9)
        p.setFillColor(colors.gray)
        p.drawString(50, height - 85, f"Generated on: {today.strftime('%d %B, %Y')} | Authorized by: {organizer.user.first_name}")
        p.line(50, height - 95, width - 50, height - 95)

        data = [["SL", "Attendee Name", "Event", "Tier (Pax)", "Contact Info", "Check-In Time"]]
        
        for i, record in enumerate(attendees, 1):
            
            if record.joined_time:
                if isinstance(record.joined_time, str):
                    joined_time = record.joined_time  
                else:
                    joined_time = record.joined_time.strftime("%H:%M:%S") 
            else:
                joined_time = "N/A"
            
            data.append([
                i, 
                record.booking.name[:25], 
                record.booking.event.title[:20], 
                f"{record.booking.seat_type} ({record.booking.No_of_persons})", 
                record.booking.phone,
                joined_time
            ])

        table = Table(data, colWidths=[30, 160, 160, 100, 140, 100])
        style = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#0f111a")), 
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor("#6366f1")), 
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('TOPPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.white]) 
        ])
        table.setStyle(style)

        table.wrapOn(p, width, height)
        y_position = height - 150 - (len(data) * 25)
        if y_position < 50: y_position = 50 
        
        table.drawOn(p, 50, y_position)

        # --- Footer ---
        p.setFont("Helvetica-Oblique", 8)
        p.setFillColor(colors.gray)
        p.drawString(50, 30, "Confidential: This document is strictly for internal organizer administration.")

        p.showPage()
        p.save()
        return response