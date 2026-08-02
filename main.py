import sys
from app.application import Application


def main():
    try:
        application = Application()
        sys.exit(application.run())
    except KeyboardInterrupt:
        print("\nApplication interrupted by user (Ctrl+C). Exiting cleanly.")
        sys.exit(0)
    except Exception as error:
        import traceback
        with open("error_log.txt", "w") as log_file:
            log_file.write(f"Error: {error}\n\n")
            log_file.write(traceback.format_exc())
        raise


if __name__ == "__main__":
    main()