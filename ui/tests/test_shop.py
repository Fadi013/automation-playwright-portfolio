import pytest
from playwright.sync_api import Page, expect


pytestmark = pytest.mark.ui


def test_standard_user_can_sign_in(page: Page, base_url: str, ui_credentials):
    username, password = ui_credentials
    page.goto(base_url)
    page.get_by_placeholder("Username").fill(username)
    page.get_by_placeholder("Password").fill(password)
    page.get_by_role("button", name="Login").click()

    expect(page).to_have_url(f"{base_url}/inventory.html")
    expect(page.get_by_text("Products", exact=True)).to_be_visible()
    expect(page.locator(".inventory_item")).to_have_count(6)


def test_invalid_user_sees_login_error(page: Page, base_url: str):
    page.goto(base_url)
    page.get_by_placeholder("Username").fill("invalid-user")
    page.get_by_placeholder("Password").fill("invalid-password")
    page.get_by_role("button", name="Login").click()

    expect(page.locator('[data-test="error"]')).to_contain_text(
        "Username and password do not match"
    )


def test_user_can_add_product_to_cart(page: Page, base_url: str, ui_credentials):
    username, password = ui_credentials
    page.goto(base_url)
    page.get_by_placeholder("Username").fill(username)
    page.get_by_placeholder("Password").fill(password)
    page.get_by_role("button", name="Login").click()
    expect(page).to_have_url(f"{base_url}/inventory.html")

    product = page.locator(".inventory_item").filter(
        has=page.get_by_text("Sauce Labs Backpack", exact=True)
    )
    product.get_by_role("button", name="Add to cart").click()
    page.locator(".shopping_cart_link").click()

    expect(page).to_have_url(f"{base_url}/cart.html")
    expect(page.get_by_text("Sauce Labs Backpack", exact=True)).to_be_visible()
    expect(page.locator(".cart_quantity")).to_have_text("1")
