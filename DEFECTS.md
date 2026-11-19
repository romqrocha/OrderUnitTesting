# Fixed Codebase Errors
See the 12 unit tests in `tests/test_real.py`

## Git Workflow runs all of these tests on pushes and pull requests
![alt text](image.png)

## Fixes in cart.py
1. Users can add negative item quantities to their cart.
    - Fixed by returning `False` in case of `quantity <= 0`.
    - Tested with `test_add_negative_items()`.

2. Final discounted cost is not bounded after applying discount codes, so it could become negative.
    - Fixed by bounding `discounted_total` with `max(0, amount)`.
    - Tested with `test_discount_positive()`.

3. Calling the apply discount function takes into account the discounted cost, so the same discount code can be applied multiple times to keep decreasing the total price.
    - Fixed by calling `self.subtotal()` instead of `self.total()` in `apply_discount()` and always calling `apply_discount()` at the end of successful `add_item()` calls. 
    - Tested with `test_discount_subtraction()` and `test_discount_percent()`.

4. Removing an item doesn't update the reported total price if a discount was applied previously.
    - Fixed by calling `apply_discount()` at the end of `remove_item()`.
    - Tested with `test_discount_after_remove()`.

5. Calling `load()` repeatedly will keep adding more items to the cart, instead of doing nothing if the cart is already the same as the saved one.
    - Fixed by replacing the current cart lines with an empty list at the start of the `load()` function.
    - Tested with `test_load_repeatedly()` and `test_load()`.

6. Users can add more than the product stock to their cart by adding it in multiple steps.
    - Fixed by calculating the quantity of the product in the user's cart, and then making sure that quantity is never greater than the product stock.
    - Tested with `test_stock()`.

## Fixes in checkout.py
7. The stock of a product is still decreased when a user checks out unsuccessfully due to a payment failure.
    - Fixed by ensuring stock is only updated on successful checkout (`if status == 'paid'`).
    - Tested with `test_checkout_payment_failure()`.

8. A product's stock can go in the negatives if two users, in total, add more than the stock to their carts before checking out.
    - Fixed by checking the database again for any out of stock items at the start of the checkout process.
    - Tested with `test_checkout_product_in_two_carts()` and `test_checkout_stock()`.