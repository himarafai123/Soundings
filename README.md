# Soundings
[Live Interactive Demo](https://soundings-alpha.vercel.app} 

![Highland Mist landscape](static/art/ella.webp)

Soundings is a private ambient sound mixer inspired by Sri Lanka. A student might want a quiet rainy hillside for reading but find birdsong distracting. A fixed playlist gives them little control. Soundings lets them turn down individual sounds, set a sleep timer and return to the same mix tomorrow.

## Try it

Choose **Highland Mist** in Ella, **Amber Coast** in Mirissa or **After Dark** in the Knuckles Range. Press **Play mix** and drag the six sliders. Tap a sound icon to mute it and tap again to restore its previous volume. Reset restores the current scene's starting levels. Changing scenes replaces unsaved levels.

Choose **Save mix** to sign in or create a username and password. The browser carries a pending guest mix through sign-in in the same tab when session storage is available. Name the mix and save. Open **My mixes** to play, rename, update, duplicate or delete it. Saved mixes belong to one account. A timer belongs to the current page and stops when playback is paused. A suspended browser tab can delay the fade.

The illustrations are original. The six looping sounds are synthesized interpretations of rain, birds, wind, surf, fire and crickets. They are not field recordings. Start with your device volume low.

## Run locally

Use Python 3.12 with pip. No Node.js, API keys or external database are needed. Extract the ZIP and open the directory containing manage.py in Terminal.

### macOS or Linux

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

Visit [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in a modern browser with JavaScript enabled. Use **Sign up** to make the first account. There are no bundled credentials. Stop with Ctrl+C. For subsequent sessions, activate the environment and run the server again. Keep db.sqlite3 to retain local data.

## Engineering

| Component | Role |
| --- | --- |
| Python and Django 5.2 | Server-rendered pages, sessions, authentication, forms, permissions and ORM |
| SQLite and PostgreSQL | Local storage and production storage respectively |
| JavaScript and Web Audio | Decoded loops, per-track gain, a shared fade control and in-tab draft handoff |
| HTML and CSS | Responsive layout, local fonts, keyboard controls and reduced motion support |
| Argon2 and django-axes | Password hashing and failed sign-in throttling |
| Gunicorn and WhiteNoise | Production WSGI process and collected static files |

Playback stays in the browser. A save sends only a name, scene and six integer levels. Django validates the exact sound keys and the range from 0 to 100. At least one sound must be audible. The server assigns ownership from the session and filters detail, update and deletion queries by that owner. A composite index supports per-user lists ordered by update time.

| Location | Responsibility |
| --- | --- |
| config/settings.py | Shared configuration |
| config/local.py and config/production.py | Environment-specific settings |
| config/urls.py | Named routes |
| studio/catalog.py | Presets and channel ordering |
| studio/models.py and studio/forms.py | Database model and input constraints |
| studio/views.py | Accounts and private mix operations |
| studio/migrations/ | Versioned schema |
| studio/tests/ | Account, authorization and validation tests |
| templates/ | Reusable page shell, studio, dialogs and library |
| static/ | Audio engine, interface scripts, CSS and bundled media |

## Verification

```sh
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

GitHub Actions runs the checks on pushes and pull requests. For optional local linting, install Ruff and run `ruff check .` and `ruff format --check .`. For a browser smoke test, start as a guest, play a scene, set a timer, sign up through Save mix, save the result and reopen it. Change a level, save, refresh and verify the new value. Delete it and verify the empty library.

## Hosting

Use a Python web service with PostgreSQL and HTTPS. A static site upload cannot run Django sessions or persist private mixes. See [DEPLOYMENT.md](DEPLOYMENT.md) for environment variables, proxy precautions and release steps.

## Assets

The app serves its own fonts, icons, artwork and sounds. DM Sans and Fraunces include their open font licences in static/fonts. Lucide icon licence information is in static/lucide-LICENSE.txt.
