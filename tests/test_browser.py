def test_main_page_welcome_title_is_visible(page, server):
    """Заголовок "Добро пожаловать в магазин!" отображается"""
    page.goto(server + "/")

    assert page.inner_text("#home-title") == "Добро пожаловать в магазин!"


def test_main_page_catalog_button_redirects_to_catalog(page, server):
    """Кнопка "Перейти в каталог" ведёт на /catalog"""
    page.goto(server + "/")
    page.click("#btn-go-catalog")

    assert page.url == server + "/catalog"
    

def test_nav_catalog_link_redirects_to_catalog(page, server):
    """Ссылка "Каталог" в навигации ведёт на /catalog"""
    page.goto(server + "/")
    page.click("#nav-catalog")
    
    assert page.url == server + "/catalog"


def test_nav_cart_link_redirects_to_cart(page, server):
    """Ссылка "Корзина" в навигации ведёт на /cart"""
    page.goto(server + "/")
    page.click("#nav-cart")
    
    assert page.url == server + "/cart"


def test_nav_login_link_redirects_to_login(page, server):
    """Ссылка "Войти" в навигации ведёт на /login"""
    page.goto(server + "/")
    page.click("#nav-login")
    
    assert page.url == server + "/login"


def test_catalog_page_loads_and_displays_products(page, server):
    """Страница каталога загружается, товары отображаются"""
    page.goto(server + "/catalog")

    assert page.is_visible(".product-name")


def test_catalog_search_by_valid_name_filters_products(page, server):
    """Поиск по названию фильтрует товары (ввести "Ноутбук")"""
    page.goto(server + "/catalog")
    page.fill("#search-input", "Ноутбук")

    assert page.is_visible(".product-name:has-text('Ноутбук')")
    assert not page.is_visible(".product-name:not(:has-text('Ноутбук'))")


def test_catalog_search_nonexistent_product_shows_no_results(page, server):
    """Поиск по несуществующему товару — ничего не показывает"""
    page.goto(server + "/catalog")
    page.fill("#search-input", "Двигатель")

    assert page.locator(".product:visible").count() == 0


def test_every_product_has_add_to_cart_button(page, server):
    """У каждого товара есть кнопка "В корзину" """
    page.goto(server + "/catalog")
    products = page.locator(".product").count()
    buttons = page.locator(".btn-add-to-cart").count()

    assert buttons == products


def test_auth_login_with_valid_credentials_redirects_to_main(page, server):
    """Вход с правильными данными — редирект на главную"""
    page.goto(server + "/login")
    page.fill("#input-email", "user@test.ru")
    page.fill("#input-password", "password123")
    page.click("#btn-login")

    assert page.url == server + "/"


def test_auth_user_email_appears_in_nav_after_login(page, server):
    """После входа в навигации появляется email пользователя"""
    page.goto(server + "/login")
    page.fill("#input-email", "user@test.ru")
    page.fill("#input-password", "password123")
    page.click("#btn-login")

    assert "user@test.ru" in page.inner_text("#nav-logout")


def test_auth_login_with_invalid_password_shows_error(page, server):
    """Вход с неверным паролем — отображается ошибка"""
    page.goto(server + "/login")
    page.fill("#input-email", "user@test.ru")
    page.fill("#input-password", "password321")
    page.click("#btn-login")

    assert page.is_visible("#login-error")


def test_auth_login_with_nonexistent_email_shows_error(page, server):
    """Вход с несуществующим email — отображается ошибка"""
    page.goto(server + "/login")
    page.fill("#input-email", "user123@test.ru")
    page.fill("#input-password", "password123")
    page.click("#btn-login")

    assert page.is_visible("#login-error")


def test_auth_logout_restores_login_link_in_nav(page, server):
    """Выход из аккаунта — в навигации снова появляется "Войти" """
    page.goto(server + "/login")
    page.fill("#input-email", "user@test.ru")
    page.fill("#input-password", "password123")
    page.click("#btn-login")
    page.click("#nav-logout")

    assert page.is_visible("#nav-login")


def test_cart_empty_cart_shows_empty_message(page, server):
    """Пустая корзина показывает текст "Корзина пуста" """
    page.goto(server + "/")
    page.click("#nav-cart")

    assert page.is_visible("#cart-empty")


def test_cart_added_product_appears_in_cart(page, server):
    """После добавления товара он появляется в корзине"""
    page.goto(server + "/catalog")
    page.click(".product .btn-add-to-cart")
    page.click("#nav-cart")

    assert page.is_visible("#cart-items")


def test_cart_displays_correct_total_price(page, server):
    """В корзине отображается итоговая сумма"""
    page.goto(server + "/catalog")
    page.click(".product .btn-add-to-cart")
    page.click("#nav-cart")

    assert page.inner_text("#cart-total") == "75000"


def test_nav_cart_badge_updates_after_adding_product(page, server):
    """Счётчик товаров в навигации обновляется после добавления"""
    page.goto(server + "/catalog")
    page.locator(".btn-add-to-cart").nth(0).click()

    assert "1" in page.inner_text("#nav-cart")

    page.goto(server + "/catalog")
    page.locator(".btn-add-to-cart").nth(1).click()

    assert "2" in page.inner_text("#nav-cart")


def test_cart_remove_product_deletes_it_from_list(page, server):
    """Удаление товара из корзины — товар исчезает"""
    page.goto(server + "/catalog")
    page.locator(".btn-add-to-cart").nth(0).click()
    page.goto(server + "/cart")
    page.click(".btn-remove")

    assert page.is_visible("#cart-empty")


def test_cart_clear_button_removes_all_products(page, server):
    """Кнопка "Очистить корзину" удаляет все товары"""
    page.goto(server + "/catalog")
    page.locator(".btn-add-to-cart").nth(0).click()
    page.goto(server + "/catalog")
    page.locator(".btn-add-to-cart").nth(1).click()
    page.goto(server + "/cart")

    assert "2" in page.inner_text("#nav-cart")

    page.click("#btn-clear-cart")

    assert page.inner_text("#cart-empty") == "Корзина пуста"
