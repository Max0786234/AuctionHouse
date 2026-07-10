from django import forms
from .models import Auction, Item

# Auction registration form
class AuctionForm(forms.ModelForm):
    class Meta:
        model = Auction
        fields = ['auction_type', 'description', 'start_time', 'end_time']

    auction_type = forms.CharField(max_length=100, label="Auction Type")
    description = forms.CharField(widget=forms.Textarea, label="Description")
    start_time = forms.DateTimeField(widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}), label="Start Time")
    end_time = forms.DateTimeField(widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}), label="End Time")


# Form for registering items in the auction
class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = ['name', 'description', 'category', 'starting_price']

    name = forms.CharField(max_length=100, label="Item Name")
    description = forms.CharField(widget=forms.Textarea, label="Item Description")
    category = forms.CharField(max_length=100, label="Category")
    
    # Setting a sensible default for starting_price and enforcing positive values
    starting_price = forms.DecimalField(max_digits=10, decimal_places=2, label="Starting Price", initial=1.00)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # You can set a default value here if the starting_price is not passed.
        if not self.instance.pk:  # New Item form
            self.fields['starting_price'].initial = 1.00

    def clean_starting_price(self):
        starting_price = self.cleaned_data.get('starting_price')
        if starting_price is None or starting_price <= 0:
            raise forms.ValidationError("Starting price must be greater than zero.")
        return starting_price
