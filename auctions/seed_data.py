import random
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone

from auctions.models import Auction, Item, Bid, Payment, Review, Profile


USER_DATA = [
    {'username': 'alice', 'email': 'alice@example.com', 'first_name': 'Alice', 'last_name': 'Chen', 'phone': '+91 98765 43210'},
    {'username': 'bruce', 'email': 'bruce@example.com', 'first_name': 'Bruce', 'last_name': 'Patel', 'phone': '+91 91234 56789'},
    {'username': 'carmen', 'email': 'carmen@example.com', 'first_name': 'Carmen', 'last_name': 'Roy', 'phone': '+91 99887 66554'},
    {'username': 'dinesh', 'email': 'dinesh@example.com', 'first_name': 'Dinesh', 'last_name': 'Gupta', 'phone': '+91 90123 45678'},
    {'username': 'eva', 'email': 'eva@example.com', 'first_name': 'Eva', 'last_name': 'Kapoor', 'phone': '+91 98712 34567'},
]

AUCTION_TEMPLATES = [
    {
        'auction_type': 'Online Electronics',
        'description': 'A curated sale of premium smartphones, tablets, and smart home devices.',
        'items': [
            {'name': 'iPhone 15 Pro', 'description': 'Latest Apple smartphone with 256GB storage.', 'category': 'Smartphone', 'starting_price': 75000.00},
            {'name': 'Samsung Galaxy S24 Ultra', 'description': 'Flagship phone with a stunning display.', 'category': 'Smartphone', 'starting_price': 65000.00},
            {'name': 'Apple Watch Series 9', 'description': 'Smartwatch with health tracking and cellular.', 'category': 'Wearable', 'starting_price': 35000.00},
        ],
    },
    {
        'auction_type': 'Antique Treasures',
        'description': 'Rare collectibles, antiques, and handcrafted heirlooms.',
        'items': [
            {'name': 'Vintage Brass Clock', 'description': 'Ornate 19th-century mantel clock in working order.', 'category': 'Antique', 'starting_price': 120000.00},
            {'name': 'Mughal Miniature Painting', 'description': 'Frame-ready historical artwork from a private collection.', 'category': 'Art', 'starting_price': 85000.00},
        ],
    },
    {
        'auction_type': 'Luxury Fashion',
        'description': 'Designer handbags, shoes, and accessories from top brands.',
        'items': [
            {'name': 'Gucci Dionysus Bag', 'description': 'Classic leather handbag in mint condition.', 'category': 'Fashion', 'starting_price': 65000.00},
            {'name': 'Louis Vuitton Wallet', 'description': 'Premium leather wallet with monogram design.', 'category': 'Accessories', 'starting_price': 22000.00},
        ],
    },
    {
        'auction_type': 'Real Estate Showcase',
        'description': 'Residential and commercial properties in prime locations.',
        'items': [
            {'name': '3BHK Flat in Gurugram', 'description': 'Modern apartment near shopping malls and metro.', 'category': 'Real Estate', 'starting_price': 13500000.00},
            {'name': 'Retail Space in Bangalore', 'description': 'Ground floor showroom with heavy foot traffic.', 'category': 'Commercial', 'starting_price': 22000000.00},
        ],
    },
    {
        'auction_type': 'Classic Vehicles',
        'description': 'Well-maintained cars, motorcycles, and vintage rides.',
        'items': [
            {'name': 'Toyota Fortuner 2021', 'description': 'Single-owner SUV with low mileage and service history.', 'category': 'Car', 'starting_price': 2600000.00},
            {'name': 'Royal Enfield Classic 500', 'description': 'Vintage-style bike with upgraded exhaust.', 'category': 'Motorcycle', 'starting_price': 180000.00},
        ],
    },
    {
        'auction_type': 'Rare Books & Collectibles',
        'description': 'First editions, signed copies, and collector series books.',
        'items': [
            {'name': 'First Edition Harry Potter', 'description': 'Collector’s item in excellent condition.', 'category': 'Books', 'starting_price': 95000.00},
            {'name': 'Autographed Cricket Memoir', 'description': 'Hardback book signed by legendary players.', 'category': 'Memorabilia', 'starting_price': 28000.00},
        ],
    },
    {
        'auction_type': 'Home & Furniture',
        'description': 'Luxury furniture pieces, home decor, and kitchen essentials.',
        'items': [
            {'name': 'Solid Teak Dining Set', 'description': 'Solid wood 6-seater dining table with chairs.', 'category': 'Furniture', 'starting_price': 120000.00},
            {'name': 'Designer Sofa Set', 'description': 'L-shaped sofa in velvet finish.', 'category': 'Furniture', 'starting_price': 95000.00},
        ],
    },
    {
        'auction_type': 'Art & Sculpture',
        'description': 'Paintings, sculptures, and modern art from local artists.',
        'items': [
            {'name': 'Contemporary Canvas Painting', 'description': 'Vibrant art piece with acrylic texture.', 'category': 'Art', 'starting_price': 45000.00},
            {'name': 'Bronze Sculpture', 'description': 'Abstract bronze sculpture for living room display.', 'category': 'Art', 'starting_price': 38000.00},
        ],
    },
]

PAYMENT_METHODS = ['Credit Card', 'UPI', 'Net Banking', 'Wallet']
REVIEW_MESSAGES = [
    'Excellent condition and fast delivery.',
    'The item matched the description perfectly.',
    'Great seller communication and packaging.',
    'Highly recommended, would bid again.',
    'Good value for money and prompt support.',
]


def seed():
    User = get_user_model()

    if Auction.objects.exists():
        print('⚠️ Auction data already exists. Seed skipped to avoid duplicates.')
        return

    # Create users and profiles
    users = []
    for user_info in USER_DATA:
        user, created = User.objects.get_or_create(
            email=user_info['email'],
            defaults={
                'username': user_info['username'],
                'first_name': user_info['first_name'],
                'last_name': user_info['last_name'],
            }
        )
        if created:
            user.set_password('SamplePass123')
            user.save()
        profile, _ = Profile.objects.get_or_create(user=user)
        profile.phone = user_info['phone']
        profile.registration_date = timezone.now().date() - timedelta(days=random.randint(30, 300))
        profile.save()
        users.append(user)

    # Create auctions, items, bids, payments, and reviews
    now = timezone.now()
    for idx, template in enumerate(AUCTION_TEMPLATES):
        auction_start = now - timedelta(days=idx * 2)
        auction_end = auction_start + timedelta(days=7)
        auction, _ = Auction.objects.get_or_create(
            auction_type=template['auction_type'],
            description=template['description'],
            defaults={'start_time': auction_start, 'end_time': auction_end}
        )
        if auction.start_time != auction_start or auction.end_time != auction_end:
            auction.start_time = auction_start
            auction.end_time = auction_end
            auction.save()

        for item_template in template['items']:
            item, _ = Item.objects.get_or_create(
                auction=auction,
                name=item_template['name'],
                defaults={
                    'description': item_template['description'],
                    'starting_price': item_template['starting_price'],
                    'category': item_template['category'],
                    'item_condition': 'Excellent',
                }
            )

            bidders = [random.choice(users) for _ in range(3)]
            current_price = float(item.starting_price)
            for bid_index, bidder in enumerate(bidders, start=1):
                current_price += random.uniform(0.05, 0.20) * float(item.starting_price)
                status = 'accepted' if bid_index == len(bidders) else random.choice(['pending', 'rejected'])
                bid = Bid.objects.create(
                    auction=auction,
                    bidder=bidder,
                    bid_amount=round(current_price, 2),
                    bid_time=auction_start + timedelta(hours=bid_index * 12),
                    status=status,
                )

                if status == 'accepted':
                    Payment.objects.get_or_create(
                        user=bidder,
                        auction=auction,
                        amount=bid.bid_amount,
                        defaults={
                            'payment_method': random.choice(PAYMENT_METHODS),
                            'payment_status': 'Completed',
                            'transaction_date': bid.bid_time + timedelta(hours=2),
                        }
                    )

            for _ in range(2):
                reviewer = random.choice(users)
                if reviewer == bidders[-1]:
                    continue
                Review.objects.get_or_create(
                    reviewer=reviewer,
                    reviewee=item,
                    defaults={
                        'review_score': random.randint(3, 5),
                        'content': random.choice(REVIEW_MESSAGES),
                        'date_posted': auction_end + timedelta(days=random.randint(1, 5)),
                    }
                )

    print('✅ Seeded sample users, auctions, items, bids, payments, and reviews.')
