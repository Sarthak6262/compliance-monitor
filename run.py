import os
import sys
from app import create_app
from app.extensions import db
from app.utils.db_seeder import seed_database

app = create_app(os.getenv("FLASK_ENV", "development"))


@app.cli.command("init-db")
def init_db_command():
    """Create all database tables and seed required master data."""
    with app.app_context():
        db.create_all()
        seed_database()
        print("Database initialized and master data seeded successfully.")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "init-db":
        with app.app_context():
            db.create_all()
            seed_database()
            print("Database initialized and master data seeded successfully.")
            sys.exit(0)

    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "5000"))
    debug = os.getenv("DEBUG", "True").lower() in ("true", "1", "yes")

    print(f" * Starting Enterprise Compliance Automation System on http://{host}:{port}")
    app.run(host=host, port=port, debug=debug)
