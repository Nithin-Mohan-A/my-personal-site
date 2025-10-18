import asyncio
import time
import random
from playwright.async_api import async_playwright, TimeoutError

# ----------------------------
# CONFIG
# ----------------------------
ACCOUNTS = [
    {"username": "nithin", "password": "fR8$9vQz!2Lm#x7T"},
    {"username": "piano", "password": "fR8$9vQz!2Lm#x7T"},
    {"username": "nthn", "password": "fR8$9vQz!2Lm#x7T"},
    {"username": "culprit", "password": "fR8$9vQz!2Lm#x7T"},
    {"username": "Demon", "password": "fR8$9vQz!2Lm#x7T"},
    {"username": "Gopu", "password": "nm7725"},
    {"username": "Leaf", "password": "nm7725"},
    {"username": "Tiger", "password": "nm7725"},
    {"username": "Prisoner", "password": "sep2025"},
    {"username": "mfr1", "password": "fR8$9vQz!2Lm#x7T"},
    {"username": "mfr2", "password": "fR8$9vQz!2Lm#x7T"},
    {"username": "mfr3", "password": "fR8$9vQz!2Lm#x7T"},
    {"username": "mfr4", "password": "fR8$9vQz!2Lm#x7T"},
    {"username": "mfr5", "password": "mfr7725"},
    {"username": "mfr6", "password": "MFR6MFR6"},
]

HOME_URL = "https://monsterfight.mobi/home"
LOGIN_URL = "https://monsterfight.mobi/login"
QUEST_URL = "https://monsterfight.mobi/quest"
PARTY_URL = "https://monsterfight.mobi/party/quest"
LOGOUT_URL = "https://monsterfight.mobi/logout"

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
def human_delay(min_sec=0.8, max_sec=2.0):
    time.sleep(random.uniform(min_sec, max_sec))

async def async_human_delay(min_sec=0.8, max_sec=2.0):
    await asyncio.sleep(random.uniform(min_sec, max_sec))

async def safe_click(locator, description="", timeout=2000):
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
async def handle_wagon_flow(page):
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
async def handle_token_and_auto_sell(page):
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
            if "You don't have Copper Token to unseal" in content or \
               "Your petmon slot already full!" in content:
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
# EVOLUTION FLOW
# ----------------------------
async def handle_evolution_flow(page, max_pages: int = 10) -> bool:
    """Search the Evolution select pages for two max-level petmons with the same name.
    If found, select one as base, then select a max-level partner and confirm Evolution.

    Returns True if an evolution was executed; False otherwise.
    """
    try:
        # 1) Go to Portal and click Evolution
        await page.goto("https://monsterfight.mobi/portal")
        await async_human_delay(0.8, 1.4)

        evo_link = page.locator('a:has-text("Evolution")')
        if not await safe_click(evo_link, "Evolution link on Portal"):
            # Fallback: direct navigation
            await page.goto("https://monsterfight.mobi/portal/evolution")
            await async_human_delay(0.6, 1.2)

        # 2) Go to selection page explicitly to simplify navigation
        await page.goto("https://monsterfight.mobi/portal/evolution/select")
        await async_human_delay(1.0, 1.8)

        page_num = 1
        while page_num <= max_pages:
            tables = page.locator('xpath=//table[contains(@class, "table-petmon-box")]')
            tbl_count = await tables.count()
            print(f"🔎 Evolution page {page_num}: found {tbl_count} petmon entries")

            # Map: name -> [indices of MAX-LEVEL tables on this page]
            name_to_indices = {}

            for i in range(tbl_count):
                tbl = tables.nth(i)
                try:
                    # Extract header text; name is before 'Lvl'
                    header_td = tbl.locator('xpath=.//tr[1]/td').first
                    header_text = (await header_td.inner_text()).strip()
                    name_part = header_text.split('Lvl')[0].strip()
                    petmon_name = " ".join(name_part.split())  # normalize spaces

                    # Extract Level row value like '10/10'
                    lvl_cell = tbl.locator('xpath=.//tr[td[contains(normalize-space(.),"Level")]]/td[contains(text(),"/")]').first
                    level_text = (await lvl_cell.inner_text() if await lvl_cell.count() > 0 else "").strip()

                    # Determine if maxed
                    is_max = await is_level_max(level_text)
                    print(f"  • {petmon_name} level='{level_text}' max={is_max}")

                    if is_max and petmon_name:
                        name_to_indices.setdefault(petmon_name, []).append(i)
                except Exception as e:
                    print(f"    ⚠️ Could not parse petmon entry #{i+1}: {e}")
                    continue

            # Check if any name has at least 2 max-level entries on this page
            target_name = None
            for nm, idxs in name_to_indices.items():
                if len(idxs) >= 2:
                    target_name = nm
                    break

            if target_name is not None:
                base_idx = name_to_indices[target_name][0]
                base_tbl = tables.nth(base_idx)
                print(f"✅ Found duplicate maxed pair: '{target_name}' → selecting base")
                base_btn = base_tbl.locator('xpath=.//button[contains(normalize-space(.), "SELECT AS BASE")]')
                if not await safe_click(base_btn, f"SELECT AS BASE ({target_name})"):
                    print("❌ Could not click 'SELECT AS BASE' button; aborting evolution flow")
                    return False

                await async_human_delay(1.0, 2.0)

                # 3) Partner selection page: choose a max-level partner
                await page.goto("https://monsterfight.mobi/portal/evolution/select")
                await async_human_delay(1.0, 1.8)

                partner_tables = page.locator('xpath=//table[contains(@class, "table-petmon-box")]')
                partner_count = await partner_tables.count()
                print(f"🔎 Partner selection: {partner_count} candidate entries")

                selected_partner = False
                for j in range(partner_count):
                    pt = partner_tables.nth(j)
                    try:
                        lvl_cell2 = pt.locator('xpath=.//tr[td[contains(normalize-space(.),"Level")]]/td[contains(text(),"/")]').first
                        lvl_text2 = (await lvl_cell2.inner_text() if await lvl_cell2.count() > 0 else "").strip()
                        if await is_level_max(lvl_text2):
                            sel_btn = pt.locator('xpath=.//button[contains(normalize-space(.), "SELECT FOR EVOLUTION")]')
                            if await safe_click(sel_btn, "SELECT FOR EVOLUTION"):
                                selected_partner = True
                                break
                    except Exception as e:
                        print(f"    ⚠️ Could not evaluate partner #{j+1}: {e}")
                        continue

                if not selected_partner:
                    print("⚠️ No max-level partner available; aborting evolution")
                    return False

                await async_human_delay(1.0, 1.8)

                # 4) Confirm EVOLUTION
                confirm_btn = page.locator('a.btn.btn-sm.btn-success:has-text("EVOLUTION")')
                if not await safe_click(confirm_btn, "EVOLUTION confirm"):
                    # Fallback: any link with text EVOLUTION
                    confirm_btn2 = page.locator('a:has-text("EVOLUTION")')
                    if not await safe_click(confirm_btn2, "EVOLUTION confirm (fallback)"):
                        print("❌ Could not click EVOLUTION confirm; aborting evolution flow")
                        return False

                print("🎉 Evolution triggered successfully")
                await async_human_delay(1.2, 2.0)
                return True

            # Not found on this page → try Next
            next_locator = page.locator('xpath=//a[contains(@href, "page=") and (contains(normalize-space(.), "Next") or contains(normalize-space(.), "NEXT") or contains(normalize-space(.), "next")) and not(contains(@class, "btn-disable"))]')
            if await next_locator.count() > 0:
                print("➡️ No qualifying duplicates here → clicking Next")
                await next_locator.first.click()
                await async_human_delay(1.2, 2.0)
                page_num += 1
                continue

            print("⚠️ Reached end of Evolution pages without finding duplicates")
            return False

    except Exception as e:
        print(f"💥 Evolution flow error: {e}")
        return False


# ----------------------------
# PARTY MANAGEMENT
# ----------------------------
async def is_level_max(level_text: str) -> bool:
    try:
        parts = level_text.strip().split("/")
        if len(parts) == 2:
            left = int(parts[0].strip())
            right = int(parts[1].strip())
            return left >= right
    except Exception:
        pass
    return False

async def manage_party_flow(page, max_pages=10):
    print("⚡ Navigating to Party page...")
    await page.goto(PARTY_URL)
    await async_human_delay(1.5, 2.5)

    detail_btn = page.locator('#detail-btn')
    await safe_click(detail_btn, "DETAIL PARTY")

    try:
        await page.wait_for_selector('#detail-party', timeout=3000)
    except TimeoutError:
        print("⚠️ detail-party didn't appear; continuing back to quest.")
        await page.goto(QUEST_URL)
        await async_human_delay(1,2)
        return

    third_level_xpath = '(//div[@id="detail-party"]//table[contains(@class,"table-petmon-box")])[3]//tr[td[contains(normalize-space(.),"Level")]]/td[2]'
    try:
        third_level_locator = page.locator(f'xpath={third_level_xpath}')
        if await third_level_locator.count() == 0:
            third_level_locator = page.locator('xpath=(//div[@id="detail-party"]//table[contains(@class,"table-petmon-box")])[3]//tr').filter(has_text="Level").locator('td').nth(1)
        third_level_text = (await third_level_locator.first.inner_text()).strip()
        print(f"🔎 Third party petmon level text: {third_level_text}")
    except Exception as e:
        print(f"❌ Could not read 3rd petmon level: {e}")
        await page.goto(QUEST_URL)
        await async_human_delay(1,2)
        return

    if not await is_level_max(third_level_text):
        print("➡️ 3rd petmon is NOT maxed → returning to Quest")
        await page.goto(QUEST_URL)
        await async_human_delay(1.5, 2.5)
        return

    kick_xpath = '(//div[@id="detail-party"]//a[contains(@href,"/remove")])[3]'
    kicked = await safe_click(page.locator(f'xpath={kick_xpath}'), "3rd KICK OUT")
    if not kicked:
        print("⚠️ Couldn't click 3rd KICK OUT; continuing to SELECT PARTY flow anyway.")

    await async_human_delay(1.0, 1.8)

    page_num = 1
    while page_num <= max_pages:
        member_links = page.locator('xpath=//a[contains(@href,"/party/quest/member") and contains(@href,"/add")]')
        count = await member_links.count()
        print(f"🔎 Searching page {page_num} for non-maxed petmons (found {count} member links)...")
        found = False

        for i in range(count):
            member = member_links.nth(i)
            try:
                ancestor_table = member.locator('xpath=ancestor::table[1]')
                level_cell = ancestor_table.locator('xpath=.//tr[td[contains(normalize-space(.),"Level")]]/td[2]')
                if await level_cell.count() == 0:
                    maybe = await ancestor_table.locator('xpath=.//td[contains(text(),"/")]').first.text_content()
                    level_text = (maybe or "").strip()
                else:
                    level_text = (await level_cell.first.inner_text() or "").strip()

                print(f"  • candidate #{i+1} level: '{level_text}'")
                if level_text and not await is_level_max(level_text):
                    print("  ✅ Found non-maxed petmon → clicking MEMBER")
                    await member.click()
                    await async_human_delay(0.8, 1.6)

                    confirm_locator = page.locator('xpath=//a[contains(@href,"/party/quest/confirm") or contains(@href,"/confirm")]')
                    await safe_click(confirm_locator, "CONFIRM")
                    await async_human_delay(1.0, 1.8)

                    await page.goto(QUEST_URL)
                    await async_human_delay(1.5, 2.5)
                    found = True
                    break
            except Exception as e:
                print(f"    ⚠️ error inspecting member candidate #{i+1}: {e}")
                continue

        if found:
            break

        next_locator = page.locator('xpath=//a[contains(@href,"page=") and (contains(normalize-space(.),"Next") or contains(normalize-space(.),"NEXT") or contains(normalize-space(.),"next"))]')
        if await next_locator.count() > 0:
            print("➡️ No non-maxed petmons on this page → clicking Next")
            await next_locator.first.click()
            await async_human_delay(1.5, 2.5)
            page_num += 1
            continue
        else:
            print("⚠️ Reached end of pages; no non-maxed petmons available.")
            await page.goto(QUEST_URL)
            await async_human_delay(1.0, 2.0)
            break

# ----------------------------
# MAIN (async)
# ----------------------------
async def run_bot():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            args=["--start-maximized"],
            slow_mo=100
        )
        context = await browser.new_context(viewport=None)
        page = await context.new_page()

        try:
            await page.evaluate("window.moveTo(0,0); window.resizeTo(screen.width, screen.height);")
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
                            # Token + Auto-sell
                            await handle_token_and_auto_sell(page)
                            # Evolution flow
                            evolved = await handle_evolution_flow(page)
                            if evolved:
                                print("✅ Evolution flow completed")
                            # Party management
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
