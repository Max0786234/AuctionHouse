import os
import sys
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django

django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from auctions.models import Auction, Item, Bid


def fail(msg):
    print('FAIL:', msg)
    sys.exit(2)


def ok(msg):
    print('OK:', msg)


def main():
    User = get_user_model()
    client = Client()

    # Ensure test user exists
    email = 'verify_user@example.com'
    password = 'VerifyPass123'
    user, created = User.objects.get_or_create(email=email, defaults={'username': email})
    if created:
        user.set_password(password)
        user.save()

    # 1) Homepage
    r = client.get('/')
    if r.status_code != 200:
        fail(f'Homepage returned {r.status_code}')
    ok('Homepage reachable')

    # 2) Items list
    r = client.get('/items/')
    if r.status_code != 200:
        fail(f'Items list returned {r.status_code}')
    ok('Items list reachable')

    # 3) Login
    r = client.post('/login/', {'email': email, 'password': password}, follow=True)
    if r.status_code != 200:
        fail(f'Login flow returned {r.status_code}')
    ok('Login flow OK')

    # 4) Find an auction and item
    auction = Auction.objects.first()
    if not auction:
        fail('No auctions found in DB')
    ok(f'Found auction id={auction.id}')

    item = Item.objects.filter(auction=auction).first()
    if not item:
        fail('No items found for auction')
    ok(f'Found item id={item.id}')

    # 5) Auction view
    r = client.get(f'/auctionView/?auction_id={auction.id}')
    if r.status_code != 200:
        fail(f'Auction view returned {r.status_code}')
    ok('Auction view OK')

    # 6) Item view
    r = client.get(f'/itemView/?auction_id={auction.id}&item_id={item.id}')
    if r.status_code != 200:
        fail(f'Item view returned {r.status_code}')
    ok('Item view OK')

    # 7) Place a bid
    highest_bid = Bid.objects.filter(auction=auction).order_by('-bid_amount').first()
    current_price = highest_bid.bid_amount if highest_bid else item.starting_price
    min_next = Decimal(current_price) + Decimal('1.00')

    r = client.post(f'/itemView/?auction_id={auction.id}&item_id={item.id}', {'bid_amount': str(min_next)})
    if r.status_code not in (302, 200):
        fail(f'Bid submission returned {r.status_code}')

    # Verify bid saved
    exists = Bid.objects.filter(auction=auction, bidder=user, bid_amount=min_next).exists()
    if not exists:
        fail('Placed bid not found in DB')
    ok('Bid placed and recorded')

    # 8) Logout
    r = client.get('/logout/', follow=True)
    if r.status_code != 200:
        fail('Logout did not return homepage')
    ok('Logout OK')

    print('\nWorkflow verification completed successfully.')


if __name__ == '__main__':
    main()
