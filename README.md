# AuctionHouse

## Project overview

AuctionHouse is a Django auction application that lets users create auctions, add items, and place bids.

The application simulates a full auction workflow from user registration through bidding and rankings.

## User workflow

1. A visitor signs up or logs in.
2. A logged-in user creates an auction with a title, description, and active time window.
3. The same user adds one or more items to the auction, each with a starting price, category, condition, and optional quantity.
4. Other users browse active auctions and view individual auction pages.
5. From an auction page, users open item detail pages and submit bids.
6. Each bid is recorded, and the system tracks current bid values and winning status.
7. Ranking pages provide summary views of accepted bids and auction performance.

## What the project includes

- Auction model with type, description, start time, and end time
- Item model for auction items, including starting price and condition
- Bid model for tracking user bids on items
- Payment and review models for auction-related records
- User account pages and item/auction views
- Seed data for a populated demo environment

## Setup

1. Create and activate a Python virtual environment (Windows example):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Configure MySQL credentials in `config/settings.py`.

Default settings can be configured using environment variables, for example:

- `MYSQL_DATABASE=auction_db`
- `MYSQL_USER=root`
- `MYSQL_PASSWORD=<your-password>`
- `MYSQL_HOST=localhost`
- `MYSQL_PORT=3306`

> Do not store secrets in the repo. Use environment variables or local settings files instead.

## Database setup and sample data

Run:

```powershell
.venv\Scripts\python.exe manage.py migrate
.venv\Scripts\python.exe manage.py shell -c "from auctions import seed_data; seed_data.seed()"
```

The seed script creates example auctions, items, bids, payments, and reviews so the system has realistic demo content.

## Running the app

```powershell
.venv\Scripts\python.exe manage.py runserver
```

Visit:

- `http://127.0.0.1:8000/` — browse auctions
- `http://127.0.0.1:8000/login/` — log in
- `http://127.0.0.1:8000/signup/` — sign up

## How to use the site

- Browse auctions from the homepage
- Click an auction to see its details
- Open an item page to place a bid
- Use the account pages to manage auctions and view user information
- Check ranking pages for accepted bids and auction summaries

## Verification

Verify core functionality with:

```powershell
.venv\Scripts\python.exe verify_workflow.py
```

This validates:

- homepage loading
- auction and item page rendering
- login and logout
- bid submission

## Purpose

This project demonstrates a complete auction flow in Django, including user accounts, auction/item management, bidding, and demo data. It is designed for local development and learning rather than production deployment.

## Notes

- Active project settings are in `config/settings.py`
- Auction app logic lives in `auctions/`
- Templates are stored in `templates/`

If you want, I can also add a short section listing the main pages and their user actions.