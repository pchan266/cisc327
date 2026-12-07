import re
import uuid

from playwright.sync_api import Page, expect

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

def _uid() -> str:
    return uuid.uuid4().hex[:8]


def add_equipment(page: Page, name: str, category: str = "E2E", units: int = 1) -> str:
    page.goto(f"/ui/equipment")
    page.fill("input[name=name]", name)
    page.fill("input[name=category]", category)
    page.fill("input[name=total_units]", str(units))
    page.click("button:has-text('Add Equipment')")
    row = page.locator("tr", has_text=name)
    expect(row).to_have_count(1)
    return row.locator("td").first.inner_text().strip()


def add_renter(page: Page, name: str, email: str) -> str:
    page.goto(f"/ui/renters")
    page.fill("input[name=name]", name)
    page.fill("input[name=email]", email)
    page.click("button:has-text('Add Renter')")
    row = page.locator("tr", has_text=name)
    expect(row).to_have_count(1)
    return row.locator("td").first.inner_text().strip()


def check_out(page: Page, equipment_id: str, renter_id: str) -> None:
    page.goto(f"/ui/rentals")
    page.fill("input[name=equipment_id]", equipment_id)
    page.fill("input[name=renter_id]", renter_id)
    page.click("button:has-text('Check Out')")


def rental_rows(page: Page, equipment_id: str, renter_id: str):
    """Rental rows for this equipment/renter pair (cols: id, equip, renter, ...)."""
    return page.locator(
        f"xpath=//tr[td[2][normalize-space()='{equipment_id}'] "
        f"and td[3][normalize-space()='{renter_id}']]"
    )


def available_units_cell(page: Page, equipment_name: str):
    page.goto(f"/ui/equipment")
    return page.locator("tr", has_text=equipment_name).locator("td").nth(4)


# Test 1 - successful path
def test_checkout_and_return_equipment_workflow(page: Page):
    uid = _uid()
    item_name = f"Drill-{uid}"
    equipment_id = add_equipment(page, item_name, "Power Tools", units=1)
    renter_id = add_renter(page, f"Renter-{uid}", f"renter-{uid}@example.com")

    expect(available_units_cell(page, item_name)).to_have_text("1")

    check_out(page, equipment_id, renter_id)
    expect(page).to_have_url(re.compile(r"/ui/rentals$"))
    row = rental_rows(page, equipment_id, renter_id)
    expect(row).to_have_count(1)
    expect(row.locator("td").nth(5)).to_have_text("-")  # Return Date

    expect(available_units_cell(page, item_name)).to_have_text("0")

    page.goto(f"/ui/rentals")
    row = rental_rows(page, equipment_id, renter_id)
    row.get_by_role("button", name="Return").click()
    row = rental_rows(page, equipment_id, renter_id)
    expect(row.locator("td").nth(5)).to_have_text(DATE_RE)
    expect(row.get_by_role("button", name="Return")).to_have_count(0)
    expect(available_units_cell(page, item_name)).to_have_text("1")

# Test 2 - attempt checkout when no units available
def test_checkout_rejected_when_no_units_available(page: Page):
    uid = _uid()
    item_name = f"Ladder-{uid}"
    equipment_id = add_equipment(page, item_name, "Ladders", units=1)
    renter_id = add_renter(page, f"Renter-{uid}", f"renter-{uid}@example.com")

    check_out(page, equipment_id, renter_id)
    expect(rental_rows(page, equipment_id, renter_id)).to_have_count(1)

    page.fill("input[name=equipment_id]", equipment_id)
    page.fill("input[name=renter_id]", renter_id)
    with page.expect_response(
        lambda r: r.request.method == "POST" and r.url.endswith("/ui/rentals")
    ) as resp_info:
        page.click("button:has-text('Check Out')")
    assert resp_info.value.status == 400

    expect(rental_rows(page, equipment_id, renter_id)).to_have_count(1)
    expect(available_units_cell(page, item_name)).to_have_text("0")