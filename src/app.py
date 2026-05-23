"""
Веб-приложение интернет-магазина.
Модуль разработан командой backend. Передан в QA для тестирования.
"""

from flask import Flask, render_template_string, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "test-secret-key"

PRODUCTS = [
    {"id": 1, "name": "Ноутбук", "price": 75000, "category": "Электроника"},
    {"id": 2, "name": "Смартфон", "price": 45000, "category": "Электроника"},
    {"id": 3, "name": "Наушники", "price": 8000, "category": "Электроника"},
    {"id": 4, "name": "Книга Python", "price": 1500, "category": "Книги"},
    {"id": 5, "name": "Книга Clean Code", "price": 2000, "category": "Книги"},
]

USERS = {
    "user@test.ru": "password123"
}

HTML_BASE = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>{{ title }}</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        nav { margin-bottom: 20px; }
        nav a { margin-right: 15px; }
        .product { border: 1px solid #ccc; padding: 10px; margin: 10px 0; }
        .error { color: red; }
        .success { color: green; }
        input { margin: 5px 0; display: block; padding: 5px; }
        button { padding: 8px 16px; cursor: pointer; }
        .cart-item { border-bottom: 1px solid #eee; padding: 5px 0; }
    </style>
</head>
<body>
    <nav>
        <a href="/" id="nav-home">Главная</a>
        <a href="/catalog" id="nav-catalog">Каталог</a>
        <a href="/cart" id="nav-cart">Корзина
            {% if session.get('cart') %}
                ({{ session['cart']|length }})
            {% endif %}
        </a>
        {% if session.get('user') %}
            <a href="/logout" id="nav-logout">Выйти ({{ session['user'] }})</a>
        {% else %}
            <a href="/login" id="nav-login">Войти</a>
        {% endif %}
    </nav>
    {% block content %}{% endblock %}
</body>
</html>
"""

HOME_HTML = HTML_BASE.replace("{% block content %}{% endblock %}", """
    <h1 id="home-title">Добро пожаловать в магазин!</h1>
    <p id="home-subtitle">Лучшие товары по лучшим ценам.</p>
    <a href="/catalog"><button id="btn-go-catalog">Перейти в каталог</button></a>
""")

CATALOG_HTML = HTML_BASE.replace("{% block content %}{% endblock %}", """
    <h1>Каталог товаров</h1>
    <input type="text" id="search-input" placeholder="Поиск товара..." oninput="filterProducts()">
    <div id="products-list">
        {% for product in products %}
        <div class="product" data-name="{{ product.name }}" data-id="{{ product.id }}">
            <h3 class="product-name">{{ product.name }}</h3>
            <p class="product-price">Цена: {{ product.price }} ₽</p>
            <p class="product-category">Категория: {{ product.category }}</p>
            <form method="POST" action="/cart/add">
                <input type="hidden" name="product_id" value="{{ product.id }}">
                <button type="submit" class="btn-add-to-cart">В корзину</button>
            </form>
        </div>
        {% endfor %}
    </div>
    <script>
        function filterProducts() {
            const query = document.getElementById('search-input').value.toLowerCase();
            document.querySelectorAll('.product').forEach(p => {
                const name = p.dataset.name.toLowerCase();
                p.style.display = name.includes(query) ? 'block' : 'none';
            });
        }
    </script>
""")

LOGIN_HTML = HTML_BASE.replace("{% block content %}{% endblock %}", """
    <h1>Вход в аккаунт</h1>
    {% if error %}
        <p class="error" id="login-error">{{ error }}</p>
    {% endif %}
    <form method="POST" action="/login" id="login-form">
        <label>Email:</label>
        <input type="email" name="email" id="input-email" placeholder="user@test.ru">
        <label>Пароль:</label>
        <input type="password" name="password" id="input-password" placeholder="пароль">
        <button type="submit" id="btn-login">Войти</button>
    </form>
""")

CART_HTML = HTML_BASE.replace("{% block content %}{% endblock %}", """
    <h1>Корзина</h1>
    {% if items %}
        <div id="cart-items">
        {% for item in items %}
            <div class="cart-item">
                <span class="cart-item-name">{{ item.name }}</span> —
                <span class="cart-item-price">{{ item.price }} ₽</span>
                <form method="POST" action="/cart/remove" style="display:inline">
                    <input type="hidden" name="product_id" value="{{ item.id }}">
                    <button type="submit" class="btn-remove">Удалить</button>
                </form>
            </div>
        {% endfor %}
        </div>
        <h3>Итого: <span id="cart-total">{{ total }}</span> ₽</h3>
        <form method="POST" action="/cart/clear">
            <button type="submit" id="btn-clear-cart">Очистить корзину</button>
        </form>
    {% else %}
        <p id="cart-empty">Корзина пуста</p>
    {% endif %}
""")


@app.route("/")
def home():
    return render_template_string(HOME_HTML, title="Главная")


@app.route("/catalog")
def catalog():
    return render_template_string(CATALOG_HTML, title="Каталог", products=PRODUCTS)


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        if email in USERS and USERS[email] == password:
            session["user"] = email
            return redirect(url_for("home"))
        else:
            error = "Неверный email или пароль"
    return render_template_string(LOGIN_HTML, title="Вход", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/cart")
def cart():
    cart_ids = session.get("cart", [])
    items = [p for p in PRODUCTS if p["id"] in cart_ids]
    total = sum(p["price"] for p in items)
    return render_template_string(CART_HTML, title="Корзина", items=items, total=total)


@app.route("/cart/add", methods=["POST"])
def cart_add():
    product_id = int(request.form.get("product_id", 0))
    cart = session.get("cart", [])
    if product_id not in cart:
        cart.append(product_id)
    session["cart"] = cart
    return redirect(url_for("catalog"))


@app.route("/cart/remove", methods=["POST"])
def cart_remove():
    product_id = int(request.form.get("product_id", 0))
    cart = session.get("cart", [])
    if product_id in cart:
        cart.remove(product_id)
    session["cart"] = cart
    return redirect(url_for("cart"))


@app.route("/cart/clear", methods=["POST"])
def cart_clear():
    session["cart"] = []
    return redirect(url_for("cart"))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
