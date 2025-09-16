from django.db import models
from django.contrib.auth.models import User
import uuid

# Create your models here.
class SubscriptionType(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    name = models.CharField(max_length=30)

    def __str__(self):
        return self.name

class SubscriptionStatus(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name

class Subscription(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    subscription_type_id = models.ForeignKey(SubscriptionType, on_delete=models.SET_NULL, null=True)
    price = models.DecimalField(decimal_places=2, max_digits=5, default=0)
    stripe_module_price_id = models.CharField(max_length=50, null=True)
    
    def __str__(self):
        return f'{self.subscription_type_id.name} {self.price}'

class UserSubscriptions(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    subscription_id = models.ForeignKey(Subscription, on_delete=models.SET_NULL, null=True)
    subscription_expires = models.DateField()
    subscription_started = models.DateField()
    subscription_status = models.ForeignKey(SubscriptionStatus, on_delete=models.SET_NULL, null=True)
    stripe_subscription_id = models.CharField(max_length=50)
    is_trial = models.BooleanField(default=False)

    def __str__(self):
        return f'{self.user.username} {self.subscription_id.subscription_type_id.name} {self.subscription_status.name}'

class SubscriptionDuration(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    duration = models.CharField(max_length=50)

    def __str__(self):
        return self.duration

class ReferralLink(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    name = models.CharField(max_length=50)
    registered_users = models.IntegerField(default=0)
    enabled = models.BooleanField(default=True)
    expiry_date = models.DateField()
    subscription_type = models.ForeignKey(SubscriptionType, on_delete=models.CASCADE, null=True, default=None)
    duration = models.ForeignKey(SubscriptionDuration, on_delete=models.CASCADE, null=True, default=None)

    def __str__(self):
        return f'{self.name} - Registered: {self.registered_users} - Expires at: {self.expiry_date}'

class PremiumCode(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    code = models.CharField(max_length=15)
    registered_users = models.IntegerField(default=0)
    enabled = models.BooleanField(default=True)
    expiry_date = models.DateField()
    subscription_type = models.ForeignKey(SubscriptionType, on_delete=models.CASCADE, null=True, default=None)
    duration = models.ForeignKey(SubscriptionDuration, on_delete=models.CASCADE, null=True, default=None)

    def __str__(self):
        return f'{self.code} - Enabled: {self.enabled} - Expires: {self.expiry_date} - Subscription: {self.subscription_type}'

class UsedPremiumCode(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    premium_code = models.ForeignKey(PremiumCode, on_delete=models.CASCADE)

    def __str__(self):
        return f'{self.user} - {self.premium_code}'