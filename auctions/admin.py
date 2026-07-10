from django.contrib import admin
from .models import Admin, Auction, Item, Bid, Payment, Review, Profile

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'phone', 'registration_date')
    search_fields = ('user__username', 'user__email', 'phone')
    list_filter = ('registration_date',)

@admin.register(Admin)
class AdminCustomAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'role')
    search_fields = ('user__username', 'role')

@admin.register(Auction)
class AuctionAdmin(admin.ModelAdmin):
    list_display = ('id', 'auction_type', 'start_time', 'end_time')
    search_fields = ('auction_type',)
    list_filter = ('start_time', 'end_time')

@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'auction', 'starting_price', 'category', 'item_condition')
    search_fields = ('name', 'category')
    list_filter = ('category', 'item_condition')

@admin.register(Bid)
class BidAdmin(admin.ModelAdmin):
    list_display = ('id', 'auction', 'bidder', 'bid_amount', 'bid_time', 'status')
    search_fields = ('bidder__username', 'auction__description')
    list_filter = ('status', 'bid_time')

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'auction', 'amount', 'payment_method', 'payment_status', 'transaction_date')
    search_fields = ('user__username',)
    list_filter = ('payment_method', 'payment_status', 'transaction_date')

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('id', 'reviewer', 'reviewee', 'review_score', 'date_posted')
    search_fields = ('reviewer__username', 'reviewee__name')
    list_filter = ('review_score', 'date_posted')

# 🖋 Optional: Customize the admin site branding
admin.site.site_header = "Auction House Admin"
admin.site.site_title = "Auction House Management"
admin.site.index_title = "Welcome to Auction House Admin Panel"
