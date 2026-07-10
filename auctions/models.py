from django.db import models
from django.conf import settings


class User(models.Model):
	# Legacy local User model (kept for historical migrations). Prefer using Django auth user.
	name = models.CharField(max_length=100)
	email = models.EmailField(unique=True)
	phone = models.CharField(max_length=20)
	password = models.CharField(max_length=255)
	registration_date = models.DateField()

	def __str__(self):
		return self.name


class Admin(models.Model):
	# Link admin to Django auth user model
	user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
	role = models.CharField(max_length=50)
	privileges = models.TextField()

	def __str__(self):
		return f"{getattr(self.user, 'get_full_name', lambda: getattr(self.user, 'username', str(self.user)))()} - {self.role}"


class Auction(models.Model):
	auction_type = models.CharField(max_length=50)
	description = models.TextField()
	start_time = models.DateTimeField()
	end_time = models.DateTimeField()

	def __str__(self):
		return f"{self.auction_type} - {self.id}"


class Item(models.Model):
	auction = models.ForeignKey(Auction, on_delete=models.CASCADE)
	name = models.CharField(max_length=1000)
	description = models.TextField()
	starting_price = models.DecimalField(max_digits=12, decimal_places=2)
	category = models.CharField(max_length=100)
	item_condition = models.CharField(max_length=100)

	def __str__(self):
		return self.name


class Bid(models.Model):
	auction = models.ForeignKey(Auction, on_delete=models.CASCADE)
	bidder = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
	bid_amount = models.DecimalField(max_digits=14, decimal_places=2)
	bid_time = models.DateTimeField()
	status = models.CharField(max_length=50)

	def __str__(self):
		return f"Bid by {self.bidder} - {self.bid_amount}"


class Payment(models.Model):
	user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
	auction = models.ForeignKey(Auction, on_delete=models.CASCADE)
	amount = models.DecimalField(max_digits=14, decimal_places=2)
	payment_method = models.CharField(max_length=50)
	payment_status = models.CharField(max_length=50)
	transaction_date = models.DateTimeField()

	def __str__(self):
		return f"{self.user} - {self.amount} - {self.payment_status}"


class Review(models.Model):
	reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews_given')
	reviewee = models.ForeignKey(Item, on_delete=models.CASCADE)
	review_score = models.IntegerField()
	content = models.TextField()
	date_posted = models.DateTimeField()

	def __str__(self):
		return f"{self.reviewer} → {self.reviewee.name} ({self.review_score})"


class Profile(models.Model):
	user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
	phone = models.CharField(max_length=20, blank=True, null=True)
	registration_date = models.DateField(blank=True, null=True)

	def __str__(self):
		return f"Profile for {self.user}"


from django.db.models.signals import post_save
from django.dispatch import receiver


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_or_update_user_profile(sender, instance, created, **kwargs):
	if created:
		Profile.objects.create(user=instance)
	else:
		try:
			instance.profile.save()
		except Exception:
			# If profile doesn't exist, create it
			Profile.objects.get_or_create(user=instance)
