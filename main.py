"""Optional terminal entry point. The notebook uses the same workflow."""
from healthbot.workflow import run_healthbot


if __name__ == "__main__":
    try:
        run_healthbot()
    except (KeyboardInterrupt, EOFError):
        print("\nSession ended.")
    except RuntimeError as exc:
        # Configuration errors list missing variable names, not their values.
        print("HealthBot could not start:", type(exc).__name__)
        print("Check config.env and run test_api.py for connectivity.")
