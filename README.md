# DreamDwelling

A real-estate website for Nigeria, where you look for homes on a map. Django and PostGIS answer questions like "which homes are within
5 km of here?", and a Next.js website shows the results.

[![CI](https://github.com/eriteria/dreamdwelling/actions/workflows/ci.yml/badge.svg)](https://github.com/eriteria/dreamdwelling/actions/workflows/ci.yml)

![Homes on a map, with one selected](docs/images/map.png)

| Search | Home details |
| --- | --- |
| ![The list of homes with filters](docs/images/homes.png) | ![One home, with photos and a map](docs/images/details.png) |

## What it does

- **Map:** see every home on a map, filter by place, price, type and rooms, and open a home from its marker
- **Search:** suggestions as you type a place, filters, sorting, and a grid, list or map view
- **Distance search:** the API finds homes within a radius and puts the nearest first
- **Accounts:** sign up, sign in and save homes
- **Admin:** manage homes, photos and open houses, with a map of all listings
- **Dark mode**, and a layout that works on a phone

The homes and people are made up. The streets are real, so every pin is in a place where people live.

## Run it

You need [Docker](https://docs.docker.com/get-started/get-docker/).

```bash
git clone https://github.com/eriteria/dreamdwelling.git
cd dreamdwelling
cp .env.example .env
docker compose up --build
```

For the maps, get a free [Mapbox](https://account.mapbox.com/) token (it starts with `pk.`) and put it in `.env` before you
start. Everything else works without it.

| What | Where |
| --- | --- |
| Website | http://localhost:3000 |
| API documentation | http://localhost:8000/swagger/ |
| Admin | http://localhost:8000/admin/ |

The first start adds 101 sample homes in Lagos, Abuja, Port Harcourt, Ibadan, Enugu and Kano. Sign in with `demo@example.com` and `explore-the-map`. To use the admin, create an
administrator:

```bash
docker compose exec api python manage.py createsuperuser
```

`docker compose down` stops everything, and `docker compose down --volumes` also deletes the data.

## How it fits together

```mermaid
flowchart LR
    B["Browser"] --> W["Website<br/>Next.js, Redux"]
    B --> A["API<br/>Django REST"]
    B --> M["Mapbox<br/>map tiles"]
    A --> D["PostgreSQL<br/>with PostGIS"]
```

| Folder | What is in it |
| --- | --- |
| `backend/properties` | Homes, photos, reviews, open houses and the sample data |
| `backend/search` | Distance search and place suggestions |
| `backend/neighborhoods` | Neighborhood areas, schools and places nearby |
| `backend/favorites`, `backend/users`, `backend/analytics` | Saved homes, accounts, market data |
| `frontend/src/pages` | The pages of the website |
| `frontend/src/features` | Redux state, and the calls to the API |

Example: homes under ₦100 million within 5 km of Yaba, Lagos, nearest first.

```
GET /api/search/properties/?lat=6.512&lng=3.379&radius=5&max_price=100000000
```

## Tests

```bash
docker compose run --rm api python manage.py test

cd frontend
npm ci
npm test
```

GitHub Actions runs both for every pull request, along with linting, type checks and a production build.

## Work on it without Docker

You need Python 3.12, Node.js 22, PostgreSQL with PostGIS, and the GDAL and GEOS libraries. On Windows, GDAL comes with
[OSGeo4W](https://trac.osgeo.org/osgeo4w/); set the two library paths in `backend/.env`.

```bash
cd backend
python -m venv venv && source venv/bin/activate    # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                               # then fill in your database
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

```bash
cd frontend
npm ci
cp .env.local.example .env.local                   # then add your Mapbox token
npm run dev
```

## Not built yet

- Adding and editing homes on the website (the admin and the API can do it)
- Messages to agents and tour bookings
- Password reset
- Neighborhood pages (the API has the data)
- Price estimates (the API returns a rough placeholder)
- A production setup: Docker Compose here is for development

## License

[MIT](LICENSE). The sample photos are from [Unsplash](https://unsplash.com/license), and the street names and positions are from
[OpenStreetMap](https://www.openstreetmap.org/copyright).
