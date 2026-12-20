import os
import sys
from app import create_app
from app.extensions import db
from app.utils.db_seeder import seed_database, seed_demo_workforce

app = create_app(os.getenv("FLASK_ENV", "development"))


@app.cli.command("init-db")
def init_db_command():
    """Create all database tables and seed required master data."""
    with app.app_context():
        db.create_all()
        seed_database()
        print("Database initialized and master data seeded successfully.")


@app.cli.command("seed-demo")
def seed_demo_command():
    """Seed comprehensive realistic enterprise workforce demo data."""
    with app.app_context():
        db.create_all()
        seed_demo_workforce()
        print("Enterprise demo workforce seeded successfully.")


@app.cli.command("run-scheduler")
def run_scheduler_command():
    """Run a single execution cycle of all automated compliance background jobs."""
    from automation.scheduler import execute_daily_compliance_cycle
    execute_daily_compliance_cycle()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "init-db":
        with app.app_context():
            db.create_all()
            seed_database()
            print("Database initialized and master data seeded successfully.")
            sys.exit(0)

    if len(sys.argv) > 1 and sys.argv[1] == "seed-demo":
        with app.app_context():
            db.create_all()
            seed_demo_workforce()
            print("Enterprise demo workforce seeded successfully.")
            sys.exit(0)

    if len(sys.argv) > 1 and sys.argv[1] == "run-scheduler":
        from automation.scheduler import execute_daily_compliance_cycle
        execute_daily_compliance_cycle()
        sys.exit(0)

    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "9031"))
    debug = os.getenv("DEBUG", "True").lower() in ("true", "1", "yes")

    print(f" * Starting Enterprise Compliance Automation System on http://{host}:{port}")
    app.run(host=host, port=port, debug=debug)
