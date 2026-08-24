# BookSwap

A book marketplace for university students. Students list textbooks they are done with, and other students can buy them, trade for them, or both — a listing can be marked for sale, for swap, or open to either.

The idea came from a fairly ordinary problem: course books are expensive, they get used for one semester, and then they sit on a shelf while somebody two floors down is paying full price for the same edition.

## How it is put together

The project is split in two halves that talk to each other over HTTP.

The **frontend** is a set of plain HTML pages with CSS and JavaScript — no framework. Each page handles one screen: browsing listings, viewing a single book, adding a listing, the profile page, messages, login and registration.

The **backend** is a Django project exposing a REST API through Django REST Framework. It handles the database, authentication, and all the business logic. The frontend never touches the database directly; it only calls the API.

Keeping the two separate means the same API could serve a mobile app later without changing anything on the server side.

## The data model

Four models carry the whole application.

**Book** is the main one. Besides the obvious fields — title, author, ISBN, publisher, year, language, description, cover image — it has two that define how the marketplace behaves:

- `condition` — New, Like New, Very Good, Good, or Acceptable
- `listing_type` — For Sale, For Swap, or For Sale or Swap

Price is optional, because a swap-only listing does not need one.

**Category** groups books by subject. The slug is generated automatically from the name when a category is saved, so URLs stay clean without anyone having to type them.

**Message** connects a sender and a recipient with a text body and a read flag, which is what lets a buyer ask the seller a question before committing to anything.

**Wishlist** links a user to a book they are interested in. It has a composite unique constraint on the pair, so the same book cannot end up in one person's wishlist twice.

One detail worth pointing out: the delete behaviour on the two foreign keys of `Book` is deliberately different. `seller` uses `CASCADE` — if an account is deleted, its listings go with it. `category` uses `PROTECT` — you cannot delete a category while books still belong to it, because that would orphan them. Getting these two wrong is one of the easier ways to lose data in a Django project.

## API

The API is built with DRF's router, so the three main resources get standard CRUD endpoints:

```
GET/POST        /books/
GET/PUT/DELETE  /books/{id}/
GET/POST        /categories/
GET/PUT/DELETE  /categories/{id}/
GET/POST        /messages/
GET/PUT/DELETE  /messages/{id}/
GET             /users/me/
```

`/users/me/` returns the currently authenticated user, which the frontend uses to decide what to show — whether the visitor owns a listing, whether the message box should be visible, and so on.

Authentication uses DRF's token and session backends. Filtering on the list endpoints goes through django-filter.

## Stack

- Django + Django REST Framework
- django-filter for query filtering
- django-cors-headers, since the frontend is served separately from the API
- SQLite
- HTML, CSS and vanilla JavaScript on the frontend

## Running it locally

You need Python 3 and Django.

```bash
git clone https://github.com/DogukanOrs/BookSwap.git
cd BookSwap/backend

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install django djangorestframework django-filter django-cors-headers pillow
```

Pillow is needed because `Book.cover_image` is an `ImageField`.

Set up the database and start the server:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The API is then at `http://127.0.0.1:8000/`, and the Django admin at `http://127.0.0.1:8000/admin/` — useful for adding a few categories and test books before opening the site.

For the frontend, open `index.html` from the repository root. Serving it through a local web server rather than opening the file directly is better, since browsers restrict what a `file://` page is allowed to request:

```bash
python -m http.server 5500
```

Then go to `http://127.0.0.1:5500`.

## Notes on configuration

The settings are development settings and should not be deployed as they are:

- `DEBUG = True`, which exposes stack traces and settings on any error page
- `CORS_ALLOW_ALL_ORIGINS = True`, which lets any site call the API
- SQLite, which is fine for one developer but not for concurrent writes
- `STATIC_ROOT` is commented out, so `collectstatic` has nowhere to write

A real deployment would need PostgreSQL, `DEBUG = False`, a real `ALLOWED_HOSTS` list, CORS restricted to the actual frontend domain, and the secret key moved out of the source file into an environment variable.

## Possible next steps

- Search and filtering on the books page — the API supports it, the frontend does not use it yet
- A swap proposal flow, so a trade is an actual record rather than something arranged over messages
- Seller ratings, which matter more in a peer-to-peer marketplace than in a shop
- Email verification on registration to keep listings tied to real university accounts

## License

MIT

---

Doğukan Bilal Örs — [github.com/DogukanOrs](https://github.com/DogukanOrs)
