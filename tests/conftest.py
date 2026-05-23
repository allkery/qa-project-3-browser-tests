import pytest
import threading
from src.app import app


@pytest.fixture(scope="session")
def server():
    """
    Запускает Flask-сервер в отдельном потоке один раз для всей сессии тестов.
    Playwright — настоящий браузер, ему нужен реальный HTTP-сервер.
    """
    app.config["TESTING"] = True
    app.config["SECRET_KEY"] = "test-secret-key"

    thread = threading.Thread(
        target=lambda: app.run(port=5001, use_reloader=False, debug=False)
    )
    thread.daemon = True
    thread.start()

    import time
    time.sleep(1)  # ждём пока сервер поднимется

    yield "http://localhost:5001"


@pytest.fixture
def page(server, playwright):
    """
    Создаёт новую страницу браузера для каждого теста.
    Chromium запускается в headless режиме (без окна).
    """
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context()
    page = context.new_page()
    yield page
    context.close()
    browser.close()
