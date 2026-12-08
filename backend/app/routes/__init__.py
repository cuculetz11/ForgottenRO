"""Lista tuturor blueprint-urilor, înregistrate în create_app()."""
from .admin import bp as admin_bp
from .auth import bp as auth_bp
from .outings import bp as outings_bp
from .places import bp as places_bp
from .proposals import bp as proposals_bp
from .trips import bp as trips_bp
from .users import bp as users_bp
from .visits import bp as visits_bp

BLUEPRINTS = [
    auth_bp,
    users_bp,
    proposals_bp,
    places_bp,
    trips_bp,
    outings_bp,
    visits_bp,
    admin_bp,
]
