"""
Fill an empty database with sample homes, agents and one demo account.

The data is the same every time. It does nothing when there are homes already,
so it is safe to run on every start.
"""

import random
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.gis.geos import Polygon
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from favorites.models import Favorite
from neighborhoods.models import Neighborhood
from properties.demo_places import AREAS
from properties.models import (
    Feature,
    OpenHouse,
    Property,
    PropertyImage,
    PropertyReview,
    PropertyType,
)

User = get_user_model()

DEMO_EMAIL = "demo@example.com"
DEMO_PASSWORD = "explore-the-map"

AGENTS = [
    ("Adaeze", "Okonkwo", "Okonkwo & Partners"),
    ("Tunde", "Bakare", "Keystone Homes"),
    ("Halima", "Sani", "Northgate Realty"),
    ("Ebiere", "Dokubo", "Riverside Properties"),
]
FEATURES = {
    "Indoor": ["Fitted kitchen", "Walk-in closet", "Family lounge", "All rooms en suite"],
    "Outdoor": ["Garden", "Balcony", "Swimming pool", "Boys' quarters"],
    "Power and water": ["Borehole", "Inverter", "Prepaid meter", "Standby generator"],
    "Security": ["Gated estate", "CCTV", "Gatehouse"],
}
HOUSES = ["1512917774080-9991f1c4c750", "1523217582562-09d0def993a6", "1613977257363-707ba9348227",
          "1600047509807-ba8f99d2cdde", "1580587771525-78b9dba3b914", "1564013799919-ab600027ffc6",
          "1600585154340-be6161a56a0c", "1613490493576-7fde63acd811", "1600566753190-17f0baa2a6c3",
          "1600596542815-ffad4c1539a9"]
FLATS = ["1512915922686-57c11dde9b6b", "1574362848149-11496d93a7c7", "1545324418-cc1a3fa10c00",
         "1515263487990-61b07816b324", "1460317442991-0ec209397118"]
# name: bedrooms, square feet per bedroom, price in naira (fixed part, then per bedroom), outside photos
TYPES = {
    "Detached duplex": ((4, 6), 750, (70_000_000, 35_000_000), HOUSES),
    "Terrace duplex": ((3, 4), 620, (40_000_000, 28_000_000), HOUSES),
    "Bungalow": ((2, 4), 560, (25_000_000, 22_000_000), HOUSES),
    "Flat": ((1, 3), 480, (15_000_000, 22_000_000), FLATS),
}
LIVING = ["1493809842364-78817add7ffb", "1502672260266-1c1ef2d93688", "1522708323590-d24dbb6b0267",
          "1560185127-6ed189bf02f4", "1560448204-e02f11c3d0e2", "1600607687939-ce8a6c25118c"]
KITCHEN = ["1484154218962-a197022b5858", "1556911220-bff31c812dba"]
BEDROOM = ["1505693416388-ac5ce068fe85", "1522771739844-6a9f6d5f14af"]
BATHROOM = ["1552321554-5fefe8c9ef14", "1584622650111-993a426fbf0a"]
ADJECTIVES = ["Bright", "Quiet", "Spacious", "Renovated", "Modern", "Newly built"]
COMMENTS = [
    "Lovely light in the living room, and close to the market.",
    "The kitchen is even better in person.",
    "Good size for a family. The street is quiet.",
]


def photo(photo_id):
    return f"https://images.unsplash.com/photo-{photo_id}?w=1200&q=70"


class Command(BaseCommand):
    help = "Create sample homes and a demo account in an empty database"

    def add_arguments(self, parser):
        parser.add_argument("--homes", type=int, help="how many to create (default: all)")

    @transaction.atomic
    def handle(self, *args, **options):
        if Property.objects.exists():
            self.stdout.write("There are homes already, so no sample data was added.")
            return

        rng = random.Random(7)
        agents = [
            User.objects.create_user(
                email=f"{first}.{last}@example.com".lower(),
                first_name=first,
                last_name=last,
                brokerage=brokerage,
                is_agent=True,
            )
            for first, last, brokerage in AGENTS
        ]
        demo = User.objects.create_user(
            email=DEMO_EMAIL, password=DEMO_PASSWORD, first_name="Demo", last_name="Visitor"
        )
        types = {
            name: PropertyType.objects.get_or_create(name=name)[0] for name in TYPES
        }
        features = [
            Feature.objects.get_or_create(name=name, category=category)[0]
            for category, names in FEATURES.items()
            for name in names
        ]
        for area, city, state, postal_code, _, streets in AREAS:
            lats = [lat for _, lat, _ in streets]
            lngs = [lng for _, _, lng in streets]
            Neighborhood.objects.create(
                name=area,
                city=city,
                state=state,
                zip_codes=postal_code,
                boundary=Polygon.from_bbox(
                    (min(lngs) - 0.002, min(lats) - 0.002, max(lngs) + 0.002, max(lats) + 0.002)
                ),
            )

        # One home per street, taking one from each area in turn
        places = [
            (area[:5], area[5][i])
            for i in range(max(len(area[5]) for area in AREAS))
            for area in AREAS
            if i < len(area[5])
        ][: options["homes"]]
        photos = {"HOUSES": 0, "FLATS": 0}
        homes = [
            self.create_home(rng, number, place, types, features, agents, photos)
            for number, place in enumerate(places)
        ]
        for home in rng.sample(homes, min(4, len(homes))):
            Favorite.objects.create(user=demo, property=home)
        for home in homes[::3]:
            PropertyReview.objects.create(
                property=home, user=demo, rating=rng.choice([4, 5]), comment=rng.choice(COMMENTS)
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Added {len(homes)} homes. Sign in with {DEMO_EMAIL} / {DEMO_PASSWORD}"
            )
        )

    def create_home(self, rng, number, place, types, features, agents, photos):
        (area, city, state, postal_code, level), (street, lat, lng) = place
        name = rng.choice(list(TYPES))
        bedrooms, feet_per_bedroom, (fixed, per_bedroom), outside = TYPES[name]
        beds = rng.randint(*bedrooms)
        square_feet = round(beds * feet_per_bedroom * rng.uniform(0.9, 1.2), -1)
        value = round((fixed + beds * per_bedroom) * level * rng.uniform(0.85, 1.15), -6)
        for_rent = rng.random() < 0.35
        now = timezone.now()
        home = Property.objects.create(
            title=f"{rng.choice(ADJECTIVES)} {beds}-bedroom {name.lower()}",
            description=(
                f"A {beds}-bedroom {name.lower()} in {area}, {city}, with {square_feet:,.0f} square feet of living "
                "space, a fitted kitchen and good natural light. Close to schools, shops and main roads."
            ),
            property_type=types[name],
            status=rng.choices(["available", "pending", "sold"], weights=[8, 1, 1])[0],
            listing_type="rent" if for_rent else "sale",
            address_line1=f"{rng.randint(1, 60)} {street}",
            address_line2=area,
            city=city,
            state=state,
            zip_code=postal_code,
            latitude=lat,
            longitude=lng,
            # A year's rent is about 4% of what the home would sell for
            price=round(value * 0.04, -5) if for_rent else value,
            price_per_sqft=None if for_rent else round(Decimal(value) / Decimal(square_feet), 2),
            bedrooms=beds,
            bathrooms=max(1, beds - rng.randint(0, 1)),
            square_feet=square_feet,
            year_built=rng.randint(1995, 2025),
            parking_spaces=rng.randint(1, 4),
            has_air_conditioning=rng.random() < 0.8,
            pets_allowed=rng.random() < 0.5,
            listed_by=agents[number % len(agents)],
            published_at=now,
            views_count=rng.randint(5, 400),
        )
        home.features.set(rng.sample(features, 5))
        # Take the photos in turn, so homes next to each other look different
        pool = "FLATS" if outside is FLATS else "HOUSES"
        front = outside[photos[pool] % len(outside)]
        photos[pool] += 1
        rooms = [
            ("Outside", front),
            ("Living room", rng.choice(LIVING)),
            ("Kitchen", rng.choice(KITCHEN)),
            ("Bedroom", rng.choice(BEDROOM)),
            ("Bathroom", rng.choice(BATHROOM)),
        ]
        PropertyImage.objects.bulk_create(
            PropertyImage(
                property=home, image=photo(photo_id), caption=caption, is_primary=order == 0, order=order
            )
            for order, (caption, photo_id) in enumerate(rooms)
        )
        if number % 4 == 0:
            start = now.replace(hour=11, minute=0, second=0, microsecond=0) + timedelta(days=7 + number % 14)
            OpenHouse.objects.create(
                property=home, start_time=start, end_time=start + timedelta(hours=2), hosted_by=home.listed_by
            )
        return home
