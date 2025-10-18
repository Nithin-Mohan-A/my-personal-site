import asyncio
import time
import random
from typing import Dict, List, Optional, Tuple

from playwright.async_api import async_playwright, TimeoutError

# ----------------------------
# CONFIG
# ----------------------------
ACCOUNTS = [
    {"username": "Gopu", "password": "nm7725"},
    {"username": "Leaf", "password": "nm7725"},
    {"username": "Tiger", "password": "nm7725"},
]

HOME_URL = "https://monsterfight.mobi/home"
LOGIN_URL = "https://monsterfight.mobi/login"
QUEST_URL = "https://monsterfight.mobi/quest"
PARTY_URL = "https://monsterfight.mobi/party/quest"
LOGOUT_URL = "https://monsterfight.mobi/logout"
EVOLUTION_SELECT_URL = "https://monsterfight.mobi/portal/evolution/select"

BUTTON_XPATHS = [
    '//a[text()="CONTINUE"]',
    '//button[text()="CONTINUE"]',
    '//button[text()="GO"]',
    '//button[text()="BATTLE"]',
    '//button[text()="ATTACK"]',
    '//button[text()="TAKE"]',
    '//div[@class="box-quest" and text()="Ancient Stone"]',
    '//div[@class="box-quest" and text()="Mossy Ruins"]',
    '//div[@class="box-quest" and text()="Temple Gate"]',
    '//div[@class="box-quest" and contains(normalize-space(.),"Dun")]',
    '//button[@class="box-quest" and text()="Zone 5"]',
]

# ----------------------------
# HELPERS
# ----------------------------

def human_delay(min_sec: float = 0.8, max_sec: float = 2.0) -> None:
    time.sleep(random.uniform(min_sec, max_sec))


async def async_human_delay(min_sec: float = 0.8, max_sec: float = 2.0) -> None:
    await asyncio.sleep(random.uniform(min_sec, max_sec))


async def safe_click(locator, description: str = "", timeout: int = 2000) -> bool:
    try:
        if await locator.count() > 0:
            await locator.first.click(timeout=timeout)
            print(f"✅ Clicked {description or locator}")
            await async_human_delay(0.6, 1.2)
            return True
    except Exception as e:
        print(f"⚠️ Failed clicking {description or locator}: {e}")
    return False


# ----------------------------
# WAGON FLOW
# ----------------------------
async def handle_wagon_flow(page) -> None:
    await page.goto(HOME_URL)
    await async_human_delay(1.0, 2.0)

    content = await page.content()
    if "You have something on wagon!" in content:
        print("📦 Items in wagon → going to wagon")
        await page.goto("https://monsterfight.mobi/wagon")
        await async_human_delay(1.0, 2.0)

        # Loop until no CLAIM button remains
        while True:
            claim_buttons = page.locator('xpath=//a[contains(text(),"CLAIM")]')
            count = await claim_buttons.count()
            if count == 0:
                break
            print(f"✅ Found {count} CLAIM button(s) → clicking all")
            for i in range(count):
                try:
                    await claim_buttons.nth(i).click()
                    await async_human_delay(0.8, 1.5)
                except Exception as e:
                    print(f"⚠️ Failed clicking CLAIM button #{i+1}: {e}")
                    continue
            # Wait a moment for page to reload/update new CLAIM buttons
            await async_human_delay(1.0, 1.5)

        # After all CLAIM buttons handled, go to ally if no CLAIM left
        print("⚡ No more CLAIM buttons → going to ally")
        await page.goto("https://monsterfight.mobi/ally")
        await async_human_delay(1.0, 2.0)
        boost_all_btn = page.locator('#boost-all-btn')
        await safe_click(boost_all_btn, "BOOST ALL")

        # Then go to token → 1 FREE DAILY
        await page.goto("https://monsterfight.mobi/token")
        await async_human_delay(1.0, 2.0)
        free_daily_btn = page.locator('xpath=//a[contains(text(),"1 FREE DAILY")]')
        await safe_click(free_daily_btn, "1 FREE DAILY")

        # Finally go to Quest
        await page.goto(QUEST_URL)
        await async_human_delay(1.5, 2.5)

    else:
        print("🚫 No items in wagon → proceed to quest")
        await page.goto(QUEST_URL)
        await async_human_delay(1.0, 2.0)


# ----------------------------
# TOKEN AND AUTO SELL FLOW
# ----------------------------
async def handle_token_and_auto_sell(page) -> None:
    # Go to token page
    await page.goto("https://monsterfight.mobi/token")
    await async_human_delay(1.0, 2.0)

    # --- UNSEAL COPPER TOKEN ---
    while True:
        copper_card = page.locator(
            'xpath=//div[contains(@class,"card-body")][.//img[contains(@src,"banner_copper_token")]]'
        )
        if await copper_card.count() == 0:
            print("⚠️ Copper Token section not found")
            break

        unseal_button = copper_card.locator('a.btn-success:has-text("UNSEAL")')
        if await unseal_button.count() == 0:
            print("⚠️ No UNSEAL button left in Copper Token section")
            break

        await unseal_button.first.click()
        print("✅ Clicked Copper Token UNSEAL")
        await async_human_delay(1.0, 2.0)

        # --- After clicking Copper Token UNSEAL, handle new page ---
        while True:
            content = await page.content()
            if (
                "You don't have Copper Token to unseal" in content
                or "Your petmon slot already full!" in content
            ):
                print("⚠️ Stop unsealing → reason detected on page")
                break

            unseal_next = page.locator('a.btn:has-text("UNSEAL")')
            if await unseal_next.count() == 0:
                print("⚠️ No further UNSEAL button on the page")
                break

            await unseal_next.first.click()
            print("✅ Clicked UNSEAL on next page")
            await async_human_delay(1.0, 2.0)

        # Exit outer loop if no more Copper UNSEAL
        break

    # --- AUTO SELL C ---
    await page.goto("https://monsterfight.mobi/portal/petmons/sell")
    await async_human_delay(1.0, 2.0)

    auto_sell_c = page.locator('a.btn-long:has-text("AUTO SELL C")')
    if await auto_sell_c.count() > 0:
        await auto_sell_c.first.click()
        print("✅ Clicked AUTO SELL C")
        await async_human_delay(1.0, 2.0)

        confirm_sell_c = page.locator('a.btn-long:has-text("CONFIRM SELL")')
        if await confirm_sell_c.count() > 0:
            await confirm_sell_c.first.click()
            print("✅ Clicked CONFIRM SELL C")
            await async_human_delay(1.0, 2.0)

    # --- AUTO SELL U ---
    await async_human_delay(0.5, 1.0)
    auto_sell_u = page.locator('a.btn-long:has-text("AUTO SELL U")')
    if await auto_sell_u.count() > 0:
        await auto_sell_u.first.click()
        print("✅ Clicked AUTO SELL U")
        await async_human_delay(1.0, 2.0)

        confirm_sell_u = page.locator('a.btn-long:has-text("CONFIRM SELL")')
        if await confirm_sell_u.count() > 0:
            await confirm_sell_u.first.click()
            print("✅ Clicked CONFIRM SELL U")
            await async_human_delay(1.0, 2.0)


# ----------------------------
# EVOLUTION HELPERS (parsing & navigation)
# ----------------------------
async def _extract_name_from_table(table_locator) -> str:
    header = table_locator.locator('xpath=.//tr[1]/td[1]')
    name_text = (await header.inner_text()).strip() if await header.count() else ""
    # Header usually like: "Terradon II   Lvl 10" -> split on 'Lvl'
    if "Lvl" in name_text:
        name_text = name_text.split("Lvl", 1)[0].strip()
    return " ".join(name_text.split())


async def _extract_level_ratio_from_table(table_locator) -> Optional[Tuple[int, int]]:
    # Find Level row, get the rightmost cell text like '10/10'
    level_cell = table_locator.locator(
        'xpath=.//tr[td[contains(normalize-space(.),"Level")]]/td[last()]'
    )
    if await level_cell.count() == 0:
        return None
    text = (await level_cell.first.inner_text()).strip()
    text = " ".join(text.split())
    if "/" not in text:
        return None
    try:
        cur_str, max_str = [s.strip() for s in text.split("/", 1)]
        cur = int("".join([c for c in cur_str if c.isdigit()]))
        max_ = int("".join([c for c in max_str if c.isdigit()]))
        return cur, max_
    except Exception:
        return None


async def _extract_hidden_id_from_table(table_locator) -> Optional[str]:
    hidden_id = table_locator.locator('xpath=.//form//input[@name="id"]')
    if await hidden_id.count() == 0:
        return None
    try:
        return await hidden_id.first.get_attribute("value")
    except Exception:
        return None


async def _click_select_as_base_by_id_on_current_page(page, id_value: str) -> bool:
    form = page.locator(
        f'xpath=//form[.//input[@name="id" and @value="{id_value}"]]'
    )
    if await form.count() == 0:
        return False
    button = form.locator('xpath=.//button[contains(normalize-space(.),"SELECT AS BASE")]')
    return await safe_click(button, f"SELECT AS BASE (id={id_value})")


async def _click_select_for_evolution_by_id_on_current_page(page, id_value: str) -> bool:
    form = page.locator(
        f'xpath=//form[.//input[@name="id" and @value="{id_value}"]]'
    )
    if await form.count() == 0:
        return False
    button = form.locator('xpath=.//button[contains(normalize-space(.),"SELECT FOR EVOLUTION")]')
    return await safe_click(button, f"SELECT FOR EVOLUTION (id={id_value})")


async def _has_next_button(page) -> bool:
    next_btn = page.locator(
        'xpath=//a[contains(normalize-space(.),"Next") and contains(@class, "btn") and not(contains(@class, "disable"))]'
    )
    return (await next_btn.count()) > 0


async def _click_next(page) -> bool:
    next_btn = page.locator(
        'xpath=//a[contains(normalize-space(.),"Next") and contains(@class, "btn") and not(contains(@class, "disable"))]'
    )
    return await safe_click(next_btn.first, "Next")


# ----------------------------
# EVOLUTION PAIR FLOW (NEW)
# ----------------------------
async def handle_evolution_pair_flow(page) -> bool:
    """
    1) Go to evolution select page
    2) Scan pages to find two Petmons with the exact same name and both max level (x/x)
    3) Click SELECT AS BASE on one of them
    4) On the next page, find a max-level Petmon (prefer same name) and click SELECT FOR EVOLUTION
    5) Always return True if we completed selections, else False
    """
    print("🔎 Starting Evolution Pair scan...")
    await page.goto(EVOLUTION_SELECT_URL)
    await async_human_delay(1.5, 2.5)

    # name -> list of entries found across pages
    # entry: {"name", "id", "page_url"}
    entries_by_name: Dict[str, List[Dict[str, str]]] = {}
    visited_page_urls: List[str] = []

    async def scan_current_page() -> None:
        current_url = page.url
        visited_page_urls.append(current_url)
        tables = page.locator('xpath=//table[contains(@class, "table-petmon-box")]')
        count = await tables.count()
        for i in range(count):
            tbl = tables.nth(i)
            # Ensure this table is a BASE selection table (has SELECT AS BASE)
            base_btn = tbl.locator('xpath=.//button[contains(normalize-space(.),"SELECT AS BASE")]')
            if await base_btn.count() == 0:
                continue

            name = await _extract_name_from_table(tbl)
            level_ratio = await _extract_level_ratio_from_table(tbl)
            if not level_ratio:
                continue
            cur, max_ = level_ratio
            if cur != max_ or max_ == 0:
                continue

            id_value = await _extract_hidden_id_from_table(tbl)
            if not id_value:
                continue

            entries_by_name.setdefault(name, []).append(
                {"name": name, "id": id_value, "page_url": current_url}
            )

    # Scan first page and subsequent pages until no Next
    await scan_current_page()

    while True:
        # Check if any name has at least two max-level entries
        candidate_name = None
        for name, items in entries_by_name.items():
            if len(items) >= 2:
                candidate_name = name
                break

        if candidate_name:
            print(f"✅ Found pair for evolution: {candidate_name}")
            break

        if not await _has_next_button(page):
            print("⚠️ No pair found across pages.")
            return False

        # Click Next and scan
        if not await _click_next(page):
            print("⚠️ Failed to click Next.")
            return False
        await async_human_delay(1.2, 2.0)
        await scan_current_page()

    # We have a candidate pair
    pair_list = entries_by_name[candidate_name]
    base_entry = pair_list[0]

    # Go to the page where base_entry is and click SELECT AS BASE
    if page.url != base_entry["page_url"]:
        await page.goto(base_entry["page_url"])
        await async_human_delay(1.0, 1.8)

    if not await _click_select_as_base_by_id_on_current_page(page, base_entry["id"]):
        print("💥 Failed to click SELECT AS BASE for chosen entry.")
        return False

    # We should now be on the material selection page
    await async_human_delay(1.5, 2.5)

    # Scan material pages for matching name and max-level; fallback to any max-level
    async def find_material_id(preferred_name: str) -> Optional[str]:
        checked_urls: List[str] = []
        while True:
            if page.url in checked_urls:
                # Avoid loops
                break
            checked_urls.append(page.url)

            tables = page.locator('xpath=//table[contains(@class, "table-petmon-box")]')
            count = await tables.count()

            preferred_candidates: List[Tuple[str, str]] = []  # (id, name)
            any_candidates: List[Tuple[str, str]] = []

            for i in range(count):
                tbl = tables.nth(i)
                mat_btn = tbl.locator('xpath=.//button[contains(normalize-space(.),"SELECT FOR EVOLUTION")]')
                if await mat_btn.count() == 0:
                    continue
                name = await _extract_name_from_table(tbl)
                level_ratio = await _extract_level_ratio_from_table(tbl)
                if not level_ratio:
                    continue
                cur, max_ = level_ratio
                if cur != max_ or max_ == 0:
                    continue
                id_value = await _extract_hidden_id_from_table(tbl)
                if not id_value:
                    continue
                if name == preferred_name:
                    preferred_candidates.append((id_value, name))
                else:
                    any_candidates.append((id_value, name))

            if preferred_candidates:
                return preferred_candidates[0][0]
            if any_candidates:
                return any_candidates[0][0]

            if not await _has_next_button(page):
                break
            if not await _click_next(page):
                break
            await async_human_delay(1.0, 1.8)
        return None

    material_id = await find_material_id(candidate_name)
    if not material_id:
        print("⚠️ No suitable material (max-level) found.")
        return False

    if not await _click_select_for_evolution_by_id_on_current_page(page, material_id):
        print("💥 Failed to click SELECT FOR EVOLUTION for material.")
        return False

    print("🎯 Evolution selections done (base + material).")
    return True


# ----------------------------
# LEGACY EVOLUTION FLOW (kept for reference, unused)
# ----------------------------
async def handle_evolution_flow(page) -> bool:
    print("🔄 Starting Evolution Flow...")
    await page.goto("https://monsterfight.mobi/portal/evolution/select")
    await async_human_delay(2.0, 3.0)

    # Step 1: Find all "SELECT AS BASE" buttons
    base_buttons = page.locator('xpath=//button[contains(text(),"SELECT AS BASE")]')
    base_count = await base_buttons.count()
    if base_count == 0:
        print("⚠️ No base Petmons found for evolution.")
        return False

    print(f"✅ Found {base_count} Petmons with 'SELECT AS BASE' button.")

    # Step 2: Loop through them to find the first one that’s max level
    for i in range(base_count):
        try:
            table = base_buttons.nth(i).locator("xpath=ancestor::table[1]")
            level_cell = table.locator('xpath=.//tr[td[contains(text(),"Level")]]/td[2]')
            level_text = (await level_cell.first.inner_text()).strip() if await level_cell.count() else ""
            print(f"  • Petmon #{i+1} level: {level_text}")

            # Only evolve if level is maxed (x/x)
            if "/" in level_text:
                cur, max_ = [x.strip() for x in level_text.split("/")]
                if cur == max_:
                    print(f"✅ Found max-level Petmon → evolving it (Level {level_text})")
                    await base_buttons.nth(i).click()
                    await async_human_delay(1.5, 2.5)
                    break
        except Exception as e:
            print(f"⚠️ Error checking Petmon #{i+1}: {e}")
            continue
    else:
        print("⚠️ No max-level Petmon found for evolution.")
        return False

    # Step 3: On next page, select material Petmon
    await async_human_delay(1.5, 2.5)
    material_buttons = page.locator('xpath=//button[contains(text(),"SELECT FOR EVOLUTION")]')
    if await material_buttons.count() == 0:
        print("⚠️ No material Petmons found.")
        return False

    await material_buttons.first.click()
    print("✅ Selected material Petmon.")
    await async_human_delay(2.0, 3.0)

    # Step 4: Confirm evolution
    confirm_button = page.locator('xpath=//a[contains(text(),"EVOLVE") or contains(text(),"CONFIRM")]')
    if await confirm_button.count() > 0:
        await confirm_button.first.click()
        print("✅ Clicked EVOLVE / CONFIRM.")
        await async_human_delay(3.0, 4.0)

    # Step 5: Detect success message or return to evolution page
    content = await page.content()
    if "Evolution Success" in content or "successfully evolved" in content:
        print("🎉 Evolution successful!")
    else:
        print("⚠️ Could not confirm success, but flow completed.")

    # Always return to evolution select page at end
    await page.goto("https://monsterfight.mobi/portal/evolution/select")
    await async_human_delay(1.5, 2.5)
    return True


# ----------------------------
# PARTY MANAGEMENT (placeholder)
# ----------------------------
async def manage_party_flow(page) -> None:
    print("🧭 Proceeding to Party Management...")
    try:
        await page.goto(PARTY_URL)
    except Exception:
        pass
    await async_human_delay(1.0, 2.0)


# ----------------------------
# MAIN (async)
# ----------------------------
async def run_bot():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            args=["--start-maximized"],
            slow_mo=100,
        )
        context = await browser.new_context(viewport=None)
        page = await context.new_page()

        try:
            await page.evaluate(
                "window.moveTo(0,0); window.resizeTo(screen.width, screen.height);"
            )
            await async_human_delay(0.5, 1.0)
        except Exception:
            pass

        while True:
            for account in ACCOUNTS:
                try:
                    await page.goto(LOGIN_URL)
                    await async_human_delay(0.6, 1.2)

                    await page.fill('input#username', account["username"])
                    await async_human_delay(0.3, 0.8)
                    await page.fill('input#password', account["password"])
                    await async_human_delay(0.4, 1.0)
                    await page.press('input#password', 'Enter')
                    print(f"✅ Logged in as {account['username']}")

                    await async_human_delay(2.5, 4.0)

                    # --- WAGON FLOW ---
                    await handle_wagon_flow(page)
                    print(f"➡️ {account['username']} ready for quests")

                    last_action_time = time.time()
                    while True:
                        action_done = False

                        for xpath in BUTTON_XPATHS:
                            # Prevent GO on party quest listing page
                            if "/party/quest" in page.url and "GO" in xpath:
                                continue
                            locator = page.locator(f'xpath={xpath}')
                            if await locator.count() > 0:
                                await locator.first.click()
                                print(f"✅ [{account['username']}] Clicked {xpath}")
                                await async_human_delay(0.6, 1.2)
                                last_action_time = time.time()
                                action_done = True
                                break

                        area_clear = await page.locator('xpath=//img[@alt="Area Clear"]').count()
                        if area_clear:
                            await handle_token_and_auto_sell(page)

                            # New evolution pair flow: try to select base + material according to rules
                            pair_done = await handle_evolution_pair_flow(page)
                            if not pair_done:
                                print("ℹ️ No valid evolution pair found.")

                            # Always proceed to party management after evolution handling
                            await manage_party_flow(page)
                            last_action_time = time.time()
                            action_done = True

                        no_energy = await page.locator('xpath=//img[@alt="No Energy"]').count()
                        if no_energy:
                            await page.goto(LOGOUT_URL)
                            print(f"⚠️ [{account['username']}] No energy → Logged out")
                            await async_human_delay(1.0, 2.0)
                            break

                        if time.time() - last_action_time > 120:
                            await page.goto(LOGOUT_URL)
                            print(f"⏰ [{account['username']}] No activity 2 mins → Logged out")
                            await async_human_delay(1.0, 2.0)
                            break

                        if not action_done:
                            await async_human_delay(1.0, 2.0)

                except Exception as e:
                    print(f"💥 Error for account {account['username']}: {e}")
                    try:
                        await page.goto(LOGOUT_URL)
                    except Exception:
                        pass
                    await async_human_delay(2.0, 3.5)
                    continue


# Run bot
if __name__ == "__main__":
    asyncio.run(run_bot())
