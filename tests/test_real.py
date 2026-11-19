import cart
from setup_db import initialize
from repository import StoreRepository
from cart import ShoppingCart
from models import Product, CartLine, OrderResult
from payments import FakePaymentGateway
from checkout import CheckoutService

# Test 1
def test_stock(tmp_path):
    db = tmp_path / 'test.db'
    initialize(str(db))
    repo = StoreRepository(str(db))
    cart = ShoppingCart('test_user', repo)
    product = repo.get_product('USB-01')
    assert product is not None

    result = cart.add_item(product.sku, product.stock)
    assert result is True
    result = cart.add_item(product.sku, 1)
    assert result is False

# Test 2
def test_add_negative_items(tmp_path):
    db = tmp_path / 'test.db'
    initialize(str(db))
    repo = StoreRepository(str(db))
    cart = ShoppingCart('test_user', repo)
    product = repo.get_product('USB-01')
    assert product is not None

    result = cart.add_item(product.sku, -1)
    assert result is False

# Test 3
def test_discount_not_negative(tmp_path):
    db = tmp_path / 'test.db'
    initialize(str(db))
    repo = StoreRepository(str(db))
    cart = ShoppingCart('test_user', repo)
    product = repo.get_product('USB-01')
    assert product is not None

    cart.add_item(product.sku, 1)
    cart.apply_discount('SAVE15')

    assert cart.total() >= 0

# Test 4
def test_discount_subtraction(tmp_path):
    db = tmp_path / 'test.db'
    initialize(str(db))
    repo = StoreRepository(str(db))
    cart = ShoppingCart('test_user', repo)
    product = repo.get_product('USB-01')
    assert product is not None

    cart.add_item(product.sku, 1)
    cart.apply_discount('SAVE15')
    cart.add_item(product.sku, 1)

    assert cart.total() == 2 * product.price - 15

# Test 5
def test_discount_percent(tmp_path):
    db = tmp_path / 'test.db'
    initialize(str(db))
    repo = StoreRepository(str(db))
    cart = ShoppingCart('test_user', repo)
    product = repo.get_product('USB-01')
    assert product is not None

    cart.add_item(product.sku, 1)
    cart.apply_discount('STUDENT20')
    cart.add_item(product.sku, 1)

    assert cart.total() == 2 * product.price * 0.8

# Test 6
def test_discount_multiple(tmp_path):
    db = tmp_path / 'test.db'
    initialize(str(db))
    repo = StoreRepository(str(db))
    cart = ShoppingCart('test_user', repo)
    product = repo.get_product('USB-01')
    assert product is not None

    cart.add_item(product.sku, 1)
    cart.apply_discount('STUDENT20')
    cart.apply_discount('STUDENT20')
    cart.apply_discount('STUDENT20')
    cart.apply_discount('STUDENT20')

    assert cart.total() == product.price * 0.8

# Test 7
def test_discount_after_remove(tmp_path):
    db = tmp_path / 'test.db'
    initialize(str(db))
    repo = StoreRepository(str(db))
    cart = ShoppingCart('test_user', repo)
    product = repo.get_product('USB-01')
    assert product is not None

    cart.add_item(product.sku, 1)
    cart.apply_discount('STUDENT20')
    cart.remove_item(product.sku)

    assert(cart.total() == 0)

# Test 8
def test_load(tmp_path):
    db = tmp_path / 'test.db'
    initialize(str(db))
    repo = StoreRepository(str(db))
    cart = ShoppingCart('test_user', repo)
    product = repo.get_product('USB-01')
    assert product is not None

    cart.save()
    cart.add_item(product.sku, 1)
    cart.load()

    assert(cart.total() == 0)

# Test 9
def test_load_repeatedly(tmp_path):
    db = tmp_path / 'test.db'
    initialize(str(db))
    repo = StoreRepository(str(db))
    cart = ShoppingCart('test_user', repo)
    product = repo.get_product('USB-01')
    assert product is not None

    cart.add_item(product.sku, 1)
    cart.save()
    cart.load()
    cart.load()

    assert(cart.total() == product.price)

# Test 10
def test_checkout_payment_failure(tmp_path):
    db = tmp_path / 'test.db'
    initialize(str(db))
    repo = StoreRepository(str(db))
    cart = ShoppingCart('test_user', repo)
    product = repo.get_product('USB-01')
    assert product is not None
    gateway = FakePaymentGateway(False)
    stock_before = product.stock

    cart.add_item(product.sku, 1)
    result = CheckoutService(repo, gateway).checkout(cart, 'BAD_TOKEN', 'test-request-1')
    assert result.status == 'declined'

    product_after = repo.get_product('USB-01')
    assert product_after is not None

    assert product_after.stock == stock_before

# Test 11
def test_checkout_product_in_two_carts(tmp_path):
    db = tmp_path / 'test.db'
    initialize(str(db))
    repo = StoreRepository(str(db))
    cart1 = ShoppingCart('test_user1', repo)
    cart2 = ShoppingCart('test_user2', repo)
    product = repo.get_product('USB-01')
    assert product is not None
    gateway = FakePaymentGateway(True)

    cart1.add_item(product.sku, product.stock)
    cart2.add_item(product.sku, 1)

    result1 = CheckoutService(repo, gateway).checkout(cart1, 'TEST_TOKEN', 'test-request-1')
    result2 = CheckoutService(repo, gateway).checkout(cart2, 'TEST_TOKEN', 'test-request-2')

    assert result1.status == 'paid'
    assert result2.status == 'out_of_stock'

# Test 12
def test_checkout_stock(tmp_path):
    db = tmp_path / 'test.db'
    initialize(str(db))
    repo = StoreRepository(str(db))
    cart = ShoppingCart('test_user', repo)
    product = repo.get_product('USB-01')
    assert product is not None
    gateway = FakePaymentGateway(True)
    stock_before = product.stock

    cart.add_item(product.sku, 1)
    result = CheckoutService(repo, gateway).checkout(cart, 'TEST_TOKEN', 'test-request-1')
    assert result.status == 'paid'

    product_after = repo.get_product('USB-01')
    assert product_after is not None

    assert product_after.stock == stock_before - 1