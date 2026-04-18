from django.db import models
from django.contrib.auth.models import User


class UserType(models.Model):
   user=models.ForeignKey(User,on_delete=models.CASCADE)
   user_type=models.CharField(max_length=50,null=True) 


class UserSignup(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    phone=models.CharField(max_length=10,null=True)
    address=models.TextField(null=True)
    gender=models.CharField(max_length=10,null=True)
    dob=models.DateField(null=True)


class OrganizerSignup(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    phone=models.CharField(max_length=10,null=True)
    address=models.TextField(null=True)
    gender=models.CharField(max_length=10,null=True)
    idproof=models.FileField(upload_to='idproofs/',null=True)

class Event(models.Model):
    organizer=models.ForeignKey(OrganizerSignup,on_delete=models.CASCADE)
    title=models.CharField(max_length=200,null=True)
    venue=models.CharField(max_length=200,null=True)
    date=models.DateField(null=True)
    time=models.CharField(max_length=50,null=True)
    gener=models.CharField(max_length=100,null=True)
    description=models.TextField(null=True)
    vip_price=models.IntegerField(null=True)
    vip_capacity=models.IntegerField(null=True)
    standard_price=models.IntegerField(null=True)
    standard_capacity=models.IntegerField(null=True)
    image=models.ImageField(upload_to='event_images/',null=True)
    status=models.CharField(max_length=50,default='pending')
    like=models.ManyToManyField(UserSignup, related_name='liked_events', blank=True)
    
    early_bird_end_date = models.DateField(null=True, blank=True)
    early_bird_vip_price = models.IntegerField(null=True, blank=True)
    early_bird_standard_price = models.IntegerField(null=True, blank=True)


class Booking(models.Model):
    name=models.CharField(max_length=200,null=True)
    email=models.CharField(max_length=200,null=True)
    phone=models.CharField(max_length=10,null=True)
    address=models.TextField(null=True)
    id_proof=models.FileField(upload_to='booking_idproofs/',null=True)
    No_of_persons=models.IntegerField(null=True)
    Total_price=models.IntegerField(null=True)
    Status=models.CharField(max_length=50,default='pending')
    seat_type=models.CharField(max_length=50,null=True)
    ticket_id=models.CharField(max_length=100,null=True,blank=True)
    booked_on=models.DateTimeField(auto_now_add=True)
    user=models.ForeignKey(UserSignup,on_delete=models.CASCADE)
    event=models.ForeignKey(Event,on_delete=models.CASCADE)


class Complaint(models.Model):
    user=models.ForeignKey(UserSignup,on_delete=models.CASCADE)
    subject=models.CharField(max_length=200,null=True)
    message=models.TextField(null=True)
    created_at=models.DateTimeField(auto_now_add=True)

class Rating(models.Model):
    user=models.ForeignKey(UserSignup,on_delete=models.CASCADE)
    booking=models.ForeignKey(Booking,on_delete=models.CASCADE)
    rating=models.IntegerField(null=True)
    review=models.TextField(null=True)
    created_at=models.DateTimeField(auto_now_add=True)


class Attendee(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE)
    joined_time = models.CharField(max_length=100,null=True)
    left_time = models.CharField(max_length=100,null=True, blank=True)



class Artist(models.Model):
    organizer = models.ForeignKey(OrganizerSignup, on_delete=models.CASCADE)
    event=models.ForeignKey(Event, on_delete=models.CASCADE, related_name='artists', null=True, blank=True)
    name = models.CharField(max_length=150)
    role = models.CharField(max_length=100, null=True, blank=True)
    image = models.ImageField(upload_to='artist_images/', null=True)
    instagram_link = models.URLField(max_length=500, null=True, blank=True)
    spotify_link = models.URLField(max_length=500, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class Anouncement(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)


class EventHighlight(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='highlights')
    media = models.FileField(upload_to='event_highlights/')
    media_type = models.CharField(max_length=10, default='image')
    created_at = models.DateTimeField(auto_now_add=True)
