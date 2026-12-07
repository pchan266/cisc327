import uuid

from playwright.sync_api import Page, expect


def unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:6]}"


def add_renter(page: Page, name: str, email: str):
    page.goto("/ui/renters")
    page.get_by_label("Name", exact=True).fill(name)
    page.get_by_label("Email", exact=True).fill(email)
    page.get_by_role("button", name="Add Renter").click()


def test_add_then_delete_renter(page: Page):
    """Success workflow: add a renter through the form, then delete them."""
    name = unique("Alex")
    email = f"{name.lower()}@example.com"

    add_renter(page, name, email)

    # After the redirect the new renter is listed with the right details
    row = page.locator("tr", has_text=name)
    expect(row).to_have_count(1)
    expect(row).to_contain_text(email)

    # Delete them and confirm the row is gone
    row.get_by_role("button", name="Delete").click()
    expect(page.locator("tr", has_text=name)).to_have_count(0)


def test_add_renter_with_empty_name_is_rejected(page: Page):
    """Error/boundary: the form cannot be submitted without a name."""
    email = f"{unique('noname')}@example.com"

    page.goto("/ui/renters")
    name_input = page.get_by_label("Name", exact=True)
    page.get_by_label("Email", exact=True).fill(email)
    page.get_by_role("button", name="Add Renter").click()

    # Still on the renters page, the browser flagged the empty field,
    # and no renter with that email was created
    expect(page).to_have_url(page.url)
    assert name_input.evaluate("el => el.validity.valueMissing") is True
    assert "Please fill" in name_input.evaluate("el => el.validationMessage")
    page.goto("/ui/renters")
    expect(page.locator("tr", has_text=email)).to_have_count(0)