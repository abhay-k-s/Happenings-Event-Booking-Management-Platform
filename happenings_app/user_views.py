import uuid
from django.shortcuts import render,redirect
from django.views.generic import TemplateView,View
from django.contrib.auth.models import User
from happenings_app.models import *
from django.contrib.auth import authenticate,login,logout
from django.http import HttpResponse
from django.views import View
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from django.db.models import Count
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.generic import TemplateView
from .models import Event, UserSignup
from django.db.models import Count
from django.views.generic import TemplateView
from .models import Event, UserSignup 
from django.db.models import Count, Q
from django.views.generic import TemplateView
from django.utils import timezone


class indexView(TemplateView):
    template_name = 'user/index.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.now().date()
        
        current_user = None
        if self.request.user.is_authenticated:
            current_user = UserSignup.objects.filter(user=self.request.user).first()
        context['current_user_signup'] = current_user
        
        context['events'] = Event.objects.filter(
            status='approved', 
            date__gte=today 
        ).order_by('date')
        
        context['trending_events'] = Event.objects.filter(
            status='approved',
            date__gte=today  
        ).annotate(like_count=Count('like'))\
         .filter(like_count__gt=0)\
         .order_by('-like_count', 'date')[:3]
        context['artists'] = Artist.objects.filter(
            Q(event__isnull=True) | Q(event__date__gte=today)
        ).distinct().order_by('-id')[:4]
        
        return context
    


def toggle_like(request, event_id):
    if request.method == "POST" and request.user.is_authenticated:
        try:
            user_signup = UserSignup.objects.get(user=request.user)
        except UserSignup.DoesNotExist:
            return JsonResponse({'error': 'Only registered attendees can like events.'}, status=403)
        event = get_object_or_404(Event, id=event_id)
        if user_signup in event.like.all():
            event.like.remove(user_signup)
            liked = False
        else:
            event.like.add(user_signup)
            liked = True
            
        return JsonResponse({'liked': liked, 'like_count': event.like.count()})
        
    return JsonResponse({'error': 'Unauthorized'}, status=401)



class view_events(TemplateView):
    template_name = 'user/view_events.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        search_query = self.request.GET.get('search')
        today = timezone.now().date()
        events = Event.objects.filter(
            status='approved',
            date__gte=today
        ).order_by('date')

        if search_query:
            events = events.filter(
                Q(title__icontains=search_query) |
                Q(venue__icontains=search_query) |
                Q(description__icontains=search_query) |
                Q(date__icontains=search_query)
            )

        context['events'] = events
        return context
    
class view_details(TemplateView):
    template_name = 'user/view_details.html'

    def get_context_data(self, **kwargs):
        context=super().get_context_data(**kwargs)
        id=self.request.GET['id']
        event=Event.objects.get(id=id)
        context['events']=event
        today = timezone.now().date()
        context['is_early_bird'] = event.early_bird_end_date and today <= event.early_bird_end_date
        return context
    



class book_ticketsView(View):
    template_name = 'user/book_tickets.html'

    def get(self, request):
        event_id = request.GET.get('id')
        event = get_object_or_404(Event, id=event_id)
        
        today = timezone.now().date()
        is_early_bird = event.early_bird_end_date and today <= event.early_bird_end_date
        
        return render(request, self.template_name, {
            'event': event,
            'is_early_bird': is_early_bird
        })

    def post(self, request):
        event_id = request.GET.get('id')
        event = get_object_or_404(Event, id=event_id)
        user = UserSignup.objects.get(user=request.user)
        
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone_number')
        address = request.POST.get('address')
        id_proof = request.FILES.get('id_proof')
        persons = int(request.POST.get('num_persons'))
        ticket_type = request.POST.get('ticket_type')

        today = timezone.now().date()
        is_early_bird = event.early_bird_end_date and today <= event.early_bird_end_date

        if ticket_type == 'VIP':
            price = event.early_bird_vip_price if (is_early_bird and event.early_bird_vip_price) else event.vip_price
            capacity = event.vip_capacity
        else:
            price = event.early_bird_standard_price if (is_early_bird and event.early_bird_standard_price) else event.standard_price
            capacity = event.standard_capacity

        if persons > capacity:
            messages.error(request, "Not enough seats available")
            return redirect(request.path + f"?id={event_id}")

        total_price = price * persons
        
        booking = Booking.objects.create(
            name=name, email=email, phone=phone, address=address, 
            id_proof=id_proof, No_of_persons=persons, Total_price=total_price, 
            seat_type=ticket_type, event=event, user=user
        )

        if ticket_type == 'VIP':
            event.vip_capacity -= persons
        else:
            event.standard_capacity -= persons
        event.save()
        return HttpResponse(f"<script>alert('Event Booked successfully!');window.location='/user/view_bookings/'</script>")
    

class view_bookings(TemplateView):
    template_name = 'user/view_bookings.html'

    def get_context_data(self, **kwargs):
        context=super().get_context_data(**kwargs)
        user=UserSignup.objects.get(user=self.request.user)
        bookings=Booking.objects.filter(user_id=user)
        context['bookings']=bookings
        return context

class paymentView(TemplateView):
    template_name = 'user/payment.html'

    def get_context_data(self, **kwargs):
        context=super().get_context_data(**kwargs)
        id=self.request.GET['id']
        booking=Booking.objects.get(id=id)
        context['booking']=booking
        return context

    def post(self, request, *args, **kwargs):
        id=self.request.GET['id']
        booking=Booking.objects.get(id=id)
        booking.Status='paid'
        booking.ticket_id=f"TICKET-{uuid.uuid4().hex[:8].upper()}"
        booking.save()
        return redirect('ticket_view',booking.id)


class ticket_view(TemplateView):
    template_name = 'user/ticket.html'

    def get_context_data(self, **kwargs):
        context=super().get_context_data(**kwargs)
        id=self.kwargs['id']
        booking=Booking.objects.get(id=id)
        context['booking']=booking
        return context

   
class review(TemplateView):
    template_name = 'user/ratings.html'

class complaint(TemplateView):
    template_name = 'user/complaint.html'

    def post(self,request,*args,**kwargs):
        user=UserSignup.objects.get(user=request.user)
        subject=request.POST["subject"]
        message=request.POST["message"]
        complaint_obj=Complaint.objects.create(user=user,subject=subject,message=message)
        complaint_obj.save()
        return HttpResponse(f"<script>alert('Complaint submitted successfully');window.location='/user/'</script>")
    

class review(TemplateView):
    template_name = 'user/ratings.html'

    def get_context_data(self, **kwargs):
        context=super().get_context_data(**kwargs)
        id=self.request.GET['id']
        booking=Booking.objects.get(id=id)
        context['booking']=booking
        return context

    def post(self,request,*args,**kwargs):
        user=UserSignup.objects.get(user=request.user)
        id=self.request.GET['id']
        booking=Booking.objects.get(id=id)
        rating_value=request.POST["rating"]
        review_text=request.POST["comment"]
        if Rating.objects.filter(user=user, booking=booking).exists():
            return HttpResponse(f"<script>alert('You have already reviewed this booking');window.location='/user/view_bookings/'</script>")
        rating_obj=Rating.objects.create(user=user,booking=booking,rating=rating_value,review=review_text)
        rating_obj.save()
        return HttpResponse(f"<script>alert('Review submitted successfully');window.location='/user/view_bookings/'</script>")


from django.shortcuts import get_object_or_404
from django.views import View
from django.http import HttpResponse
from .models import Booking 

class cancel_booking(View):
    def get(self, request, *args, **kwargs):
        id = self.request.GET.get('id')
        booking = get_object_or_404(Booking, id=id)
        if booking.Status == 'Cancelled':
            return HttpResponse("<script>alert('This booking is already cancelled.');window.location='/user/view_bookings/'</script>")
        event = booking.event
        if booking.seat_type == 'VIP':
            event.vip_capacity += booking.No_of_persons
        else:
            event.standard_capacity += booking.No_of_persons
        event.save()
        booking.Status = 'Cancelled'
        booking.save()
        return HttpResponse("<script>alert('Booking cancelled successfully. Your refund has been initiated and will reflect in 5-7 business days.');window.location='/user/view_bookings/'</script>")

from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from .models import Booking
import io

def download_ticket(request, id):
    booking = Booking.objects.get(id=id)
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    p.setFillColor(colors.HexColor("#050505"))
    p.rect(0, 0, width, height, fill=1)
    
    p.setStrokeColor(colors.transparent)
    glow_color = colors.HexColor("#6366f1")
    for i in range(1, 10):
        alpha = 0.02 / i
        p.setFillColor(glow_color, alpha=alpha)
        p.circle(0, height, (i * 0.8) * inch, fill=1)

    card_w = 4.2 * inch
    card_h = 7.0 * inch
    x = (width - card_w) / 2
    y = (height - card_h) / 2

    p.setFillColor(colors.HexColor("#0f111a"))
    p.setStrokeColor(colors.HexColor("#2a2d3e"))
    p.setLineWidth(1.2)
    p.roundRect(x, y, card_w, card_h, 40, fill=1, stroke=1)

    p.setFillColor(colors.HexColor("#161a27"))
    p.roundRect(x, y + card_h - 1.8*inch, card_w, 1.8*inch, 40, fill=1, stroke=0)
    p.rect(x, y + card_h - 1.8*inch, card_w, 0.5*inch, fill=1, stroke=0) # Flatten bottom

    p.setFillColor(colors.HexColor("#6366f1"))
    p.setFont("Helvetica-Bold", 9)
    p.drawCentredString(width/2, y + card_h - 0.6*inch, "HAPPENINGS • PREMIUM PASS")
    
    p.setFillColor(colors.white)
    p.setFont("Helvetica-Bold", 26)
    p.drawCentredString(width/2, y + card_h - 1.1*inch, booking.event.title.upper())
    
    p.setFillColor(colors.HexColor("#6366f1"))
    p.setFont("Helvetica-Bold", 10)
    p.drawCentredString(width/2, y + card_h - 1.45*inch, f"@{booking.event.venue.upper()}")

    p.setDash(3, 3)
    p.setStrokeColor(colors.HexColor("#2a2d3e"))
    p.line(x + 0.3*inch, y + card_h - 2.0*inch, x + card_w - 0.3*inch, y + card_h - 2.0*inch)
    p.setDash(1, 0) 

    left_col = x + 0.5*inch
    right_col = x + 2.4*inch
    row1 = y + card_h - 2.6*inch
    row2 = y + card_h - 3.4*inch
    def draw_block(p, x_p, y_p, label, val, val_color=colors.white):
        p.setFillColor(colors.HexColor("#64748b"))
        p.setFont("Helvetica-Bold", 7)
        p.drawString(x_p, y_p, label)
        p.setFillColor(val_color)
        p.setFont("Helvetica-Bold", 13)
        p.drawString(x_p, y_p - 0.25*inch, str(val))

    draw_block(p, left_col, row1, "ATTENDEE", booking.name)
    draw_block(p, right_col, row1, "ACCESS TIER", booking.seat_type, colors.HexColor("#6366f1"))
    draw_block(p, left_col, row2, "GROUP SIZE", f"{booking.No_of_persons} GUESTS")
    draw_block(p, right_col, row2, "INVESTMENT", f"Rs. {booking.Total_price}")
    p.setFillColor(colors.HexColor("#0a0c14"))
    p.roundRect(x + 0.4*inch, y + 2.4*inch, card_w - 0.8*inch, 0.6*inch, 12, fill=1, stroke=0)
    p.setFillColor(colors.HexColor("#64748b"))
    p.setFont("Helvetica-Bold", 7)
    p.drawString(x + 0.6*inch, y + 2.8*inch, "TICKET ID")
    p.setFillColor(colors.white)
    p.setFont("Courier-Bold", 14)
    p.drawString(x + 0.6*inch, y + 2.55*inch, booking.ticket_id)
    qr_url = f"https://api.qrserver.com/v1/create-qr-code/?size=200x200&data={booking.ticket_id}&bgcolor=ffffff"
    p.setFillColor(colors.white)
    p.roundRect(width/2 - 0.8*inch, y + 0.6*inch, 1.6*inch, 1.6*inch, 15, fill=1, stroke=0)
    try:
        p.drawImage(qr_url, width/2 - 0.7*inch, y + 0.7*inch, width=1.4*inch, height=1.4*inch)
    except:
        p.setFillColor(colors.black)
        p.drawCentredString(width/2, y + 1.2*inch, "[QR CODE]")
    p.setFillColor(colors.HexColor("#10b981"))
    p.setFont("Helvetica-Bold", 10)
    p.drawCentredString(width/2, y + 0.3*inch, "● VERIFIED TRANSACTION")

    p.showPage()
    p.save()
    buffer.seek(0)
    
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Ticket_{booking.ticket_id}.pdf"'
    return response


class ViewAnnouncements(TemplateView):
    template_name = 'user/view_announcement.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['announcements'] = Anouncement.objects.all().order_by('-created_at')
        return context
    


def event_highlights(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    if event.date > timezone.now().date():
        return render(request, "user/highlights_not_available.html", {"event": event})
    highlights = EventHighlight.objects.filter(event=event)
    return render(request, "user/event_highlights.html", {"event": event,"highlights": highlights})