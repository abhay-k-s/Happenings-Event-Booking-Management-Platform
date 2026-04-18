from django.shortcuts import render,redirect
from django.views.generic import TemplateView,View
from django.contrib.auth.models import User
from happenings_app.models import *
from django.contrib.auth import authenticate,login,logout
from django.http import HttpResponse
from django.utils import timezone
from django.views.generic import TemplateView
from django.utils import timezone
from django.db.models import Count  
from .models import Event

from django.utils import timezone
from django.db.models import Count

class indexView(TemplateView):
    template_name = 'index.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.now().date()
        
        upcoming_events = Event.objects.filter(
            date__gte=today, 
            status='approved'
        ).order_by('date')

        context['events'] = upcoming_events
        context['next_event'] = upcoming_events.first() 

        context['trending_events'] = upcoming_events.annotate(
            like_count=Count('like')
        ).filter(
            like_count__gt=0
        ).order_by('-like_count', 'date')[:3]
        
        return context    

class viewmoreView(TemplateView):
    template_name = 'viewmore.html'

    def get_context_data(self, **kwargs):
        context=super().get_context_data(**kwargs)
        event_id=self.request.GET['id']
        context['events']=Event.objects.get(id=event_id)
        return context

class loginView(TemplateView):
    template_name = 'login.html'


    def post(self,request,*args,**kwargs):
        username=request.POST["username"]
        password=request.POST["password"]
        user=authenticate(username=username,password=password)
        if user is not None:
            if user.last_name=='1':
                login(request,user)
                if user.is_superuser:
                    return redirect('/admin/')
                elif UserType.objects.get(user=user).user_type=='user':
                    return redirect('/user/')
                elif UserType.objects.get(user=user).user_type=='organizer':
                    return redirect('/organizers/')
            else:
                return HttpResponse(f"<script>alert('Account not verified');window.location='/login'</script>")
        else:
            return HttpResponse(f"<script>alert('invalid username or password');window.location='/login'</script>") 
            
        

class signupView(TemplateView):
    template_name = 'signup.html'

    def post(self,request,*args,**kwargs):
        Fullname=request.POST["name"]
        Email=request.POST["email"]
        Phone=request.POST["phone_number"]
        Address=request.POST["address"]
        DateOfBirth=request.POST["dob"]
        Gender=request.POST["gender"]
        Username=request.POST["username"]
        Password=request.POST["password"]
        ConfirmPassword=request.POST["password2"]
        if Password != ConfirmPassword:
            return HttpResponse(f"<script>alert('passwords do not match');window.location='/signup'</script>")
        elif User.objects.filter(username=Username).exists():
            return HttpResponse(f"<script>alert('username already taken');window.location='/signup'</script>")
        else:
            user=User.objects.create_user(username=Username,password=Password,email=Email,first_name=Fullname,last_name='1')
            user.save()
            usersignup=UserSignup.objects.create(user=user,phone=Phone,address=Address,dob=DateOfBirth,gender=Gender)
            usersignup.save()
            usertype=UserType.objects.create(user=user,user_type='user')
            usertype.save()
            return HttpResponse(f"<script>alert('signup successful');window.location='/login'</script>")

           
class organizerSignupView(TemplateView):
    template_name = 'organizer_signup.html'

    def post(self,request,*args,**kwargs):
        Fullname=request.POST["name"]
        Email=request.POST["email"]
        Phone=request.POST["phone_number"]
        Address=request.POST["address"]
        Gender=request.POST["gender"]
        Idproof=request.FILES["id_proof"]
        Username=request.POST["username"]
        Password=request.POST["password"]
        ConfirmPassword=request.POST["password2"]
        if Password != ConfirmPassword:
            return HttpResponse(f"<script>alert('passwords do not match');window.location='/organizer_signup'</script>")
        elif User.objects.filter(username=Username).exists():
            return HttpResponse(f"<script>alert('username already taken');window.location='/organizer_signup'</script>")
        else:
            user=User.objects.create_user(username=Username,password=Password,email=Email,first_name=Fullname,last_name='0')
            user.save()
            organizersignup=OrganizerSignup.objects.create(user=user,phone=Phone,address=Address,gender=Gender,idproof=Idproof)
            organizersignup.save()
            usertype=UserType.objects.create(user=user,user_type='organizer')
            usertype.save()
            return HttpResponse(f"<script>alert('signup successful');window.location='/login'</script>")
        

        
