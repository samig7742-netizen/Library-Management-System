import os
from app import create_app
from app.extensions import db

app = create_app(os.getenv('FLASK_CONFIG', 'default'))


@app.cli.command("seed")
def seed_command():
    """Seed the database with comprehensive 53-table sample data."""
    import seed
    seed.seed_all()
    print("Database seeding completed successfully.")


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True, use_reloader=False)

