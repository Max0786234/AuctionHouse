from decimal import Decimal, InvalidOperation
from urllib.parse import urlencode

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import get_user_model, authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Max
from django.http import HttpResponseBadRequest
from django.forms import modelformset_factory
from django.urls import reverse
from django.utils.timezone import now
from datetime import date

from .models import Auction, Item, Bid, Profile
from .forms import AuctionForm, ItemForm

User = get_user_model()


def homepage(request):
	auctions = Auction.objects.all()

	auction_type = request.GET.get('auction_type')
	start_date = request.GET.get('start_date')
	end_date = request.GET.get('end_date')
	category = request.GET.get('category')
	min_price = request.GET.get('min_price')
	max_price = request.GET.get('max_price')
	active_only = request.GET.get('active_only')

	if auction_type:
		auctions = auctions.filter(auction_type__iexact=auction_type)

	if start_date:
		auctions = auctions.filter(start_time__date__gte=start_date)

	if end_date:
		auctions = auctions.filter(end_time__date__lte=end_date)

	if category:
		auctions = auctions.filter(item__category__icontains=category).distinct()

	if min_price:
		auctions = auctions.filter(item__starting_price__gte=min_price).distinct()

	if max_price:
		auctions = auctions.filter(item__starting_price__lte=max_price).distinct()

	if active_only:
		now_time = now()
		auctions = auctions.filter(start_time__lte=now_time, end_time__gte=now_time)

	auction_types = Auction.objects.values_list('auction_type', flat=True).distinct()

	return render(request, 'homepage.html', {
		'auctions': auctions,
		'auction_types': auction_types,
	})



def items_list(request):
	category = request.GET.get('category', '')
	min_price = request.GET.get('min_price', None)
	max_price = request.GET.get('max_price', None)

	items = Item.objects.all()

	if category:
		items = items.filter(category__icontains=category)

	if min_price:
		items = items.filter(starting_price__gte=min_price)

	if max_price:
		items = items.filter(starting_price__lte=max_price)

	return render(request, 'item.html', {'items': items})



def signup(request):
	if request.method == 'POST':
		name = request.POST.get('name')
		email = request.POST.get('email')
		phone = request.POST.get('phone')
		password = request.POST.get('password')
		confirm_password = request.POST.get('confirm_password')

		if password != confirm_password:
			messages.error(request, 'Passwords do not match!')
			return redirect('signup')

		if User.objects.filter(email=email).exists():
			messages.error(request, 'Email already exists!')
			return redirect('signup')

		user = User.objects.create_user(username=email, email=email, password=password, first_name=name)
		profile, _ = Profile.objects.get_or_create(user=user)
		profile.phone = phone
		profile.registration_date = date.today()
		profile.save()

		messages.success(request, 'Account created successfully! You are now logged in.')
		user = authenticate(request, username=email, password=password)
		if user:
			login(request, user)
			return redirect('accountHomepage')
		return redirect('login')

	return render(request, 'signup.html')



def user_login(request):
	if request.method == 'POST':
		email = request.POST.get('email')
		password = request.POST.get('password')

		user = authenticate(request, username=email, password=password)
		if user is not None:
			login(request, user)
			messages.success(request, 'Logged in successfully!')
			return redirect('accountHomepage')
		messages.error(request, 'Invalid credentials.')

	return render(request, 'login.html')



def logout_view(request):
	logout(request)
	messages.success(request, 'Logged out successfully.')
	return redirect('homepage')


@login_required
def accountHomepage(request):
	auctions = Auction.objects.all()

	auction_type = request.GET.get('auction_type')
	start_date = request.GET.get('start_date')
	end_date = request.GET.get('end_date')
	category = request.GET.get('category')
	min_price = request.GET.get('min_price')
	max_price = request.GET.get('max_price')
	active_only = request.GET.get('active_only')

	if auction_type:
		auctions = auctions.filter(auction_type__iexact=auction_type)

	if start_date:
		auctions = auctions.filter(start_time__date__gte=start_date)

	if end_date:
		auctions = auctions.filter(end_time__date__lte=end_date)

	if category:
		auctions = auctions.filter(item__category__icontains=category).distinct()

	if min_price:
		auctions = auctions.filter(item__starting_price__gte=min_price).distinct()

	if max_price:
		auctions = auctions.filter(item__starting_price__lte=max_price).distinct()

	if active_only:
		now_time = now()
		auctions = auctions.filter(start_time__lte=now_time, end_time__gte=now_time)

	auction_types = Auction.objects.values_list('auction_type', flat=True).distinct()

	return render(request, 'AccountHomepage.html', {
		'auctions': auctions,
		'auction_types': auction_types,
	})


@login_required
def account_items_list(request):
	category = request.GET.get('category', '')
	min_price = request.GET.get('min_price', None)
	max_price = request.GET.get('max_price', None)

	items = Item.objects.all()

	if category:
		items = items.filter(category__icontains=category)

	if min_price:
		items = items.filter(starting_price__gte=min_price)

	if max_price:
		items = items.filter(starting_price__lte=max_price)

	return render(request, 'accountItem.html', {'items': items})


@login_required
def account_view(request):
	profile = getattr(request.user, 'profile', None)
	return render(request, 'account.html', {
		'profile': profile,
	})


@login_required
def register_auction(request):
	auction_form = AuctionForm(request.POST or None)
	num_items = int(request.GET.get('num_items', 1))
	num_items = max(1, min(num_items, 5))

	ItemFormSet = modelformset_factory(Item, form=ItemForm, extra=num_items, max_num=5)
	formset = ItemFormSet(request.POST or None, queryset=Item.objects.none())

	if request.method == 'POST' and auction_form.is_valid() and formset.is_valid():
		auction = auction_form.save()
		for form in formset:
			if form.cleaned_data:
				item = form.save(commit=False)
				item.auction = auction
				item.save()
		return redirect('accountHomepage')

	return render(request, 'registerAuction.html', {
		'auction_form': auction_form,
		'formset': formset,
		'num_items': num_items,
	})


def auction_detail(request):
	auction_id = request.GET.get('auction_id')
	auction = get_object_or_404(Auction, id=auction_id)
	items = Item.objects.filter(auction=auction)
	highest_bid = Bid.objects.filter(auction=auction).order_by('-bid_amount').first()
	return render(request, 'auctionView.html', {
		'auction': auction,
		'items': items,
		'highest_bid': highest_bid,
	})


def _get_item_bid_context(auction, item):
	highest_bid = Bid.objects.filter(auction=auction).order_by('-bid_amount').first()
	current_price = highest_bid.bid_amount if highest_bid else item.starting_price
	min_next_bid = current_price + Decimal('1.00')
	recent_bids = Bid.objects.filter(auction=auction).order_by('-bid_time')[:5]
	return {
		'highest_bid': highest_bid,
		'current_price': current_price,
		'min_next_bid': min_next_bid,
		'recent_bids': recent_bids,
	}


def _process_bid_submission(request, auction, item):
	if request.method != 'POST':
		return None

	if not request.user.is_authenticated:
		messages.error(request, 'Please log in to place a bid.')
		return redirect(f"{reverse('login')}?next={request.path}")

	bid_amount_raw = request.POST.get('bid_amount', '').strip()
	try:
		bid_amount = Decimal(bid_amount_raw)
	except (InvalidOperation, TypeError):
		messages.error(request, 'Enter a valid bid amount.')
		return None

	if bid_amount <= 0:
		messages.error(request, 'Bid amount must be greater than zero.')
		return None

	bid_field = Bid._meta.get_field('bid_amount')
	max_digits = bid_field.max_digits
	decimal_places = bid_field.decimal_places
	quantize_exp = Decimal('1.' + '0' * decimal_places)

	try:
		bid_amount = bid_amount.quantize(quantize_exp)
	except (InvalidOperation, ValueError):
		messages.error(request, f'Bid must have at most {decimal_places} decimal places.')
		return None

	integer_digits = len(bid_amount.as_tuple().digits) - decimal_places
	if integer_digits > (max_digits - decimal_places):
		max_whole = 10 ** (max_digits - decimal_places) - 1
		messages.error(request, f'Bid amount cannot exceed {max_whole:,}.')
		return None

	highest_bid = Bid.objects.filter(auction=auction).order_by('-bid_amount').first()
	current_price = highest_bid.bid_amount if highest_bid else item.starting_price
	min_next_bid = current_price + Decimal('1.00')

	if bid_amount < min_next_bid:
		messages.error(request, f'Your bid must be at least ₹{min_next_bid}.')
		return None

	new_bid = Bid.objects.create(
		auction=auction,
		bidder=request.user,
		bid_amount=bid_amount,
		bid_time=now(),
		status='accepted'
	)

	Bid.objects.filter(auction=auction).exclude(pk=new_bid.pk).update(status='outbid')
	messages.success(request, f'Your bid of ₹{bid_amount} has been placed successfully.')
	query_string = urlencode({'auction_id': auction.id, 'name': item.name})
	return redirect(f'{request.path}?{query_string}')


def viewItem(request):
	auction_id = request.GET.get('auction_id')
	item_id = request.GET.get('item_id')
	item_name = request.GET.get('name')
	if not auction_id or not (item_id or item_name):
		return HttpResponseBadRequest('Missing auction_id or item identifier in query string.')

	auction = get_object_or_404(Auction, id=auction_id)
	if item_id:
		item = get_object_or_404(Item, auction=auction, id=item_id)
	else:
		item = get_object_or_404(Item, auction=auction, name=item_name)

	bid_response = _process_bid_submission(request, auction, item)
	if bid_response:
		return bid_response

	context = _get_item_bid_context(auction, item)
	context.update({'item': item, 'auction': auction})
	return render(request, 'itemView.html', context)


@login_required
def accountViewItem(request):
	auction_id = request.GET.get('auction_id')
	item_id = request.GET.get('item_id')
	item_name = request.GET.get('name')
	if not auction_id or not (item_id or item_name):
		return HttpResponseBadRequest('Missing auction_id or item identifier in query string.')

	auction = get_object_or_404(Auction, id=auction_id)
	if item_id:
		item = get_object_or_404(Item, auction=auction, id=item_id)
	else:
		item = get_object_or_404(Item, auction=auction, name=item_name)

	bid_response = _process_bid_submission(request, auction, item)
	if bid_response:
		return bid_response

	context = _get_item_bid_context(auction, item)
	context.update({'item': item, 'auction': auction})
	return render(request, 'accountItemView.html', context)


@login_required
def account_auction_detail(request):
	auction_id = request.GET.get('auction_id')
	auction = get_object_or_404(Auction, id=auction_id)
	items = Item.objects.filter(auction=auction)
	highest_bid = Bid.objects.filter(auction=auction).order_by('-bid_amount').first()
	return render(request, 'accountAuctionView.html', {
		'auction': auction,
		'items': items,
		'highest_bid': highest_bid,
	})


def ranking_view(request):
	highest_bids = Bid.objects.values('auction').annotate(max_bid=Max('bid_amount'))
	ranking_data = []
	for entry in highest_bids:
		try:
			top_bid = Bid.objects.select_related('auction', 'bidder').get(
				auction_id=entry['auction'],
				bid_amount=entry['max_bid'],
			)
			ranking_data.append(top_bid)
		except Bid.DoesNotExist:
			continue

	ranking_data_sorted = sorted(ranking_data, key=lambda bid: bid.bid_amount, reverse=True)
	return render(request, 'rankSystem1.html', {'ranking_data': ranking_data_sorted})


@login_required
def account_ranking_view(request):
	highest_bids = Bid.objects.values('auction').annotate(max_bid=Max('bid_amount'))
	ranking_data = []
	for entry in highest_bids:
		try:
			top_bid = Bid.objects.select_related('auction', 'bidder').get(
				auction_id=entry['auction'],
				bid_amount=entry['max_bid'],
			)
			ranking_data.append(top_bid)
		except Bid.DoesNotExist:
			continue

	ranking_data_sorted = sorted(ranking_data, key=lambda bid: bid.bid_amount, reverse=True)
	return render(request, 'accountRanking1.html', {'ranking_data': ranking_data_sorted})


def rank_page(request):
	ranking_data = Bid.objects.filter(status='accepted').select_related('auction', 'bidder').all()
	item_data = Item.objects.select_related('auction').all()
	calculated_data = []
	for bid in ranking_data:
		auction = bid.auction
		user = bid.bidder
		item = next((i for i in item_data if i.auction == auction), None)
		if item:
			roi = (bid.bid_amount - item.starting_price) / bid.bid_amount if bid.bid_amount > item.starting_price else 0
			calculated_data.append({'user': user, 'item': item, 'auction': auction, 'bid': bid, 'roi': roi})

	sorted_data = sorted(calculated_data, key=lambda x: x['roi'], reverse=True)
	return render(request, 'rankSystem2.html', {'ranking_data': sorted_data})


@login_required
def account_rank_page(request):
	ranking_data = Bid.objects.filter(status='accepted').select_related('auction', 'bidder').all()
	item_data = Item.objects.select_related('auction').all()
	calculated_data = []
	for bid in ranking_data:
		auction = bid.auction
		user = bid.bidder
		item = next((i for i in item_data if i.auction == auction), None)
		if item:
			roi = (bid.bid_amount - item.starting_price) / bid.bid_amount if bid.bid_amount > item.starting_price else 0
			calculated_data.append({'user': user, 'item': item, 'auction': auction, 'bid': bid, 'roi': roi})

	sorted_data = sorted(calculated_data, key=lambda x: x['roi'], reverse=True)
	return render(request, 'accountRanking2.html', {'ranking_data': sorted_data})
