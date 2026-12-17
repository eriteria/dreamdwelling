"""Tests for the API the website uses."""

from django.contrib.auth import get_user_model
from django.contrib.gis.geos import Polygon
from django.core.management import call_command
from rest_framework.test import APITestCase

from neighborhoods.models import Neighborhood
from properties.models import Property, PropertyImage, PropertyType, PropertyReview

User = get_user_model()


class ApiTestCase(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.agent = User.objects.create_user(
            email="agent@example.com",
            password="a-long-password",
            first_name="Ada",
            last_name="Agent",
            phone_number="555-0100",
            brokerage="Keystone Homes",
        )
        cls.visitor = User.objects.create_user(
            email="visitor@example.com", password="a-long-password", first_name="Vic", last_name="Visitor"
        )
        cls.house = PropertyType.objects.create(name="House")
        cls.near = cls.create_home("Near", 6.5120, 3.3790, price=60_000_000)
        cls.far = cls.create_home("Far", 6.5790, 3.3560, price=200_000_000)
        PropertyImage.objects.create(property=cls.near, image="https://example.com/a.jpg", is_primary=True)

    @classmethod
    def create_home(cls, title, latitude, longitude, price):
        return Property.objects.create(
            title=title,
            property_type=cls.house,
            address_line1="1 Montgomery Road",
            address_line2="Yaba",
            city="Lagos",
            state="Lagos",
            zip_code="101245",
            latitude=latitude,
            longitude=longitude,
            price=price,
            bedrooms=3,
            bathrooms=2,
            square_feet=1500,
            listed_by=cls.agent,
        )

    def titles(self, response):
        self.assertEqual(response.status_code, 200, response.content)
        return [f["properties"]["title"] for f in response.json()["results"]["features"]]


class SearchTests(ApiTestCase):
    url = "/api/search/properties/"

    def test_finds_homes_within_the_radius(self):
        response = self.client.get(self.url, {"lat": 6.512, "lng": 3.379, "radius": 3})
        self.assertEqual(self.titles(response), ["Near"])

    def test_puts_the_nearest_home_first(self):
        response = self.client.get(self.url, {"lat": 6.579, "lng": 3.356, "radius": 50})
        self.assertEqual(self.titles(response), ["Far", "Near"])

    def test_combines_distance_with_other_filters(self):
        response = self.client.get(self.url, {"lat": 6.512, "lng": 3.379, "radius": 50, "min_price": 100_000_000})
        self.assertEqual(self.titles(response), ["Far"])

    def test_returns_nothing_when_no_home_is_near(self):
        response = self.client.get(self.url, {"lat": 0, "lng": 0})
        self.assertEqual(self.titles(response), [])

    def test_rejects_bad_coordinates(self):
        for params in ({"lat": "x", "lng": 1}, {"lat": 1}, {"lat": 95, "lng": 1}, {"lat": "nan", "lng": 1}):
            with self.subTest(params):
                self.assertEqual(self.client.get(self.url, params).status_code, 400)

    def test_suggests_each_place_once(self):
        response = self.client.get("/api/search/autocomplete/", {"query": "yab"})
        self.assertEqual(response.json(), [{"display": "Yaba, Lagos"}])
        response = self.client.get("/api/search/autocomplete/", {"query": "lagos"})
        self.assertEqual(response.json(), [{"display": "Lagos"}, {"display": "Yaba, Lagos"}])

    def test_a_suggestion_finds_its_homes(self):
        response = self.client.get("/api/properties/", {"search": "Yaba, Lagos"})
        self.assertEqual(len(self.titles(response)), 2)


class PropertyApiTests(ApiTestCase):
    def test_types_and_features_have_their_own_addresses(self):
        response = self.client.get("/api/properties/types/")
        self.assertEqual([t["name"] for t in response.json()["results"]], ["House"])
        self.assertEqual(self.client.get("/api/properties/features/").status_code, 200)

    def test_shows_the_agent_without_private_details(self):
        response = self.client.get(f"/api/properties/{self.near.id}/")
        agent = response.json()["properties"]["listed_by"]
        self.assertEqual(agent["brokerage"], "Keystone Homes")
        self.assertNotContains(response, self.agent.email)
        self.assertNotContains(response, self.agent.phone_number)

    def test_map_data_links_to_the_photo(self):
        homes = {h["title"]: h for h in self.client.get("/api/properties/map_data/").json()}
        self.assertEqual(homes["Near"]["primary_image"], "https://example.com/a.jpg")
        self.assertIsNone(homes["Far"]["primary_image"])

    def test_only_the_lister_can_change_a_home(self):
        url = f"/api/properties/{self.near.id}/"
        self.assertEqual(self.client.patch(url, {"price": 1}).status_code, 401)
        self.client.force_authenticate(self.visitor)
        self.assertEqual(self.client.patch(url, {"price": 1}).status_code, 403)
        self.client.force_authenticate(self.agent)
        self.assertEqual(self.client.patch(url, {"price": 1}).status_code, 200)

    def test_a_visitor_can_review_a_home_once(self):
        url = f"/api/properties/{self.near.id}/add_review/"
        review = {"rating": 5, "comment": "Lovely"}
        self.assertEqual(self.client.post(url, review).status_code, 401)
        self.client.force_authenticate(self.visitor)
        self.assertEqual(self.client.post(url, review).status_code, 201)
        self.assertEqual(self.client.post(url, review).status_code, 400)
        self.assertEqual(PropertyReview.objects.count(), 1)


class AccountTests(ApiTestCase):
    def sign_up(self, email):
        return self.client.post(
            "/api/auth/users/",
            {
                "email": email,
                "password": "a-long-password",
                "re_password": "a-long-password",
                "first_name": "New",
                "last_name": "Person",
            },
        )

    def test_two_people_can_sign_up_and_one_can_sign_in(self):
        for email in ("one@example.com", "two@example.com"):
            self.assertEqual(self.sign_up(email).status_code, 201)
        response = self.client.post(
            "/api/auth/jwt/create/", {"email": "one@example.com", "password": "a-long-password"}
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"JWT {response.json()['access']}")
        self.assertEqual(self.client.get("/api/users/me/").json()["email"], "one@example.com")

    def test_people_only_see_their_own_account(self):
        self.client.force_authenticate(self.visitor)
        self.assertEqual(self.client.get(f"/api/users/{self.agent.id}/").status_code, 404)
        self.assertEqual(self.client.post("/api/users/", {}).status_code, 405)

    def test_favorites(self):
        self.client.force_authenticate(self.visitor)
        url = "/api/favorites/properties/"
        self.assertEqual(self.client.post(url, {"property": self.near.id}).status_code, 201)
        saved = self.client.get(url).json()["results"]
        self.assertEqual(saved[0]["property_details"]["id"], self.near.id)
        self.assertEqual(self.client.delete(f"{url}property/{self.near.id}/").status_code, 204)
        self.assertEqual(self.client.get(url).json()["results"], [])


class NeighborhoodTests(ApiTestCase):
    def test_near_location_and_schools(self):
        Neighborhood.objects.create(
            name="Yaba",
            city="Lagos",
            state="Lagos",
            zip_codes="101245",
            boundary=Polygon.from_bbox((3.37, 6.50, 3.39, 6.52)),
        )
        response = self.client.get("/api/neighborhoods/near_location/", {"lat": 6.51, "lng": 3.40})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Yaba")
        self.assertEqual(self.client.get("/api/neighborhoods/schools/").status_code, 200)


class PageTests(ApiTestCase):
    def test_admin_map(self):
        self.client.force_login(User.objects.create_superuser(email="root@example.com", password="x"))
        response = self.client.get("/admin/properties/property/map-view/")
        self.assertContains(response, "property-data")
        self.assertEqual(self.client.get(f"/admin/properties/property/{self.near.id}/change/").status_code, 200)

    def test_api_docs(self):
        self.assertEqual(self.client.get("/swagger/?format=openapi").status_code, 200)


class SampleDataTests(APITestCase):
    def test_fills_an_empty_database_once(self):
        call_command("seed_demo", homes=12, verbosity=0)
        call_command("seed_demo", homes=12, verbosity=0)
        self.assertEqual(Property.objects.count(), 12)

    def test_every_sample_home_is_inside_its_area(self):
        call_command("seed_demo", verbosity=0)
        for home in Property.objects.all():
            with self.subTest(home.address_line1):
                area = Neighborhood.objects.get(name=home.address_line2)
                self.assertTrue(area.boundary.contains(home.location))
