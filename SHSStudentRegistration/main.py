# entry point
from controllers.app_controller import AppMain


def main():
    app = AppMain()
    app.run()


if __name__ == "__main__":
    main()
