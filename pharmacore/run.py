"""Development runner for Pharmacore."""

from pharmacore.app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
