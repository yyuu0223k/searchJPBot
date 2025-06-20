from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import re
from selenium.webdriver.chrome.options import Options
import logging
from selenium.common.exceptions import TimeoutException
from translate import translate_to_english, is_japanese_text

def init_driver():
    options = Options()
    options.add_argument("--log-level=3")  # 3 = FATAL only, hides SSL warnings
    # Alternatively, disable logging switches:
    options.add_experimental_option("excludeSwitches", ["enable-logging"])
    options.page_load_strategy = "eager"
    # options.headless = True
    options.add_argument("--headless")
    # options.add_argument("--disable-gpu")
    # options.add_argument("--no-sandbox")
    # options.add_argument("--disable-dev-shm-usage")
    # options.add_argument("--disable-web-security")
    # options.add_argument("--disable-extensions")

    driver = webdriver.Chrome(service=Service(), options=options)

    # Set page load timeout (max seconds to wait for driver.get())
    driver.set_page_load_timeout(30000)  # e.g., 5 minutes :contentReference[oaicite:2]{index=2}

    # If you're using Selenium's internal HTTP calls:
    # try:
    #     driver.command_executor.set_timeout(30000)
    # except AttributeError:
    #     driver.command_executor._client_config._timeout = 30000  # fallback

    return driver

def login(driver, email, password):
    logging.info("Navigating to login page...")
    print("Navigating to login page...")
    driver.get("https://www.lancers.jp/user/login?ref=header_menu")

    # Fill in email and password
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, "UserEmail"))
    ).send_keys(email)

    driver.find_element(By.ID, "UserPassword").send_keys(password)
    driver.find_element(By.ID, "form_submit").click()

    # Wait for URL to change to mypage
    try:
        WebDriverWait(driver, 10).until(
            lambda d: d.current_url.startswith("https://www.lancers.jp/mypage")
        )
        logging.info("✅ Login successful.")
        print("✅ Login successful.")
    except:
        logging.error("❌ Login failed or took too long.")
        print("❌ Login failed or took too long.")
        raise


def get_lancers_jobs(driver, url, dtype):
    print(f"Getting {dtype} jobs from Lancers...")
    try:
        driver.get(url)
    except TimeoutException:
        print("⚠️ Job list page load exceeded timeout, proceeding by stopping load.")
        driver.execute_script("window.stop();")

    # Wait for either job listings or no results message
    try:
        WebDriverWait(driver, 60).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".p-search-job-medias--lancer, .p-search-job-media"))
        )
    except TimeoutException:
        print("No jobs found or page failed to load")
        return []

    jobs = []
    for card in driver.find_elements(By.CSS_SELECTOR, ".p-search-job-media.c-media.c-media--item "):
        onclick_str = card.get_attribute("onclick")
        if onclick_str:
            match = re.search(r"goToLjpWorkDetail\((\d+)\)", onclick_str)
            
        if not match:
            continue

        jid = match.group(1)

        title_element = card.find_element(By.CSS_SELECTOR, ".p-search-job-media__title.c-media__title")

        title_text = title_element.get_attribute("textContent").strip()
        # Remove known tag texts if necessary (optional cleanup)
        title_lines = [line.strip() for line in title_text.split('\n') if line.strip()]
        title = title_lines[-1]  # Usually the actual title is last

        job_type = card.find_element(By.CSS_SELECTOR, ".c-badge__text").text.strip()

        # Get price range
        price_element = card.find_element(By.CSS_SELECTOR, ".p-search-job-media__price")
        price_numbers = price_element.find_elements(By.CSS_SELECTOR, ".p-search-job-media__number")
        if len(price_numbers) == 2:
            price_min = price_numbers[0].text.strip()
            price_max = price_numbers[1].text.strip()
            price_range = f"{price_min} ~ {price_max}"
        else:
            price_range = price_numbers[0].text.strip() if price_numbers else "N/A"
        
        link = f"https://www.lancers.jp/work/detail/{jid}"
        # link = card.find_element(By.CSS_SELECTOR, "a").get_attribute("href")
        if(job_type != "求人" and job_type != "コンペ"):
            jobs.append({"dtype": dtype, "id": jid, "type": job_type, "title": title, "price": price_range, "url": link})
        else:
            continue
    print(f"Found {len(jobs)} {dtype} jobs from Lancers.")
    return jobs

def get_cw_jobs(driver, url, dtype):
    print(f"Getting {dtype} jobs from Crowdworks...")
    try:
        driver.get(url)
    except TimeoutException:
        print("⚠️ Job list page load exceeded timeout, proceeding by stopping load.")
        driver.execute_script("window.stop();")

    WebDriverWait(driver, 60).until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".gH9lt.OW4Y6.QH0Pz")))
    jobs = []
    cards = driver.find_elements(By.CSS_SELECTOR, "li div.UNzN7")  # adjust selector to match each job card
    for card in cards:
        title_el = card.find_element(By.CSS_SELECTOR, "h3.iCeus a.wB71r")
        title = title_el.text.strip()

        title_link = title_el.get_attribute("href")  # e.g. https://.../public/jobs/12201691
        # If it's relative, you can prepend base URL:
        # link = driver.current_url.split("//")[0] + "//" + driver.current_url.split("//")[1].split("/")[0] + link

        # Extract job ID using regex
        match = re.search(r"/(\d+)$", title_link)
        job_id = match.group(1) if match else None

        link = f"https://crowdworks.jp/public/jobs/{job_id}"

        try:
            # Locate <b> tag containing price(s)
            el = card.find_element(By.CSS_SELECTOR, "b.L25cC")
            texts = el.find_elements(By.CSS_SELECTOR, "span.Yh37y")
            prices = [t.text.strip().replace(",", "") for t in texts if t.text.strip()]

            if len(prices) == 2:
                price_min, price_max = prices[0], prices[1]
                price_range = f"{price_min} ~ {price_max}"
            elif len(prices) == 1:
                price_min = price_max = prices[0]
                price_range = prices[0]
            else:
                price_range = "discuss"
        except Exception:
            price_range = "discuss"

        jobs.append({"dtype": dtype, "id": job_id, "type": "not_specified", "title": title, "price": price_range, "url": link})
        
    print(f"Found {len(jobs)} {dtype} jobs from Crowdworks.")
    return jobs

def get_description(driver, url):
    try:
        driver.get(url)
    except TimeoutException:
        print("⚠️ Job description page load exceeded timeout, proceeding by stopping load.")
        driver.execute_script("window.stop();")

    # Get job description text
    description_element = WebDriverWait(driver, 60).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, ".p-work-detail-lancer__postscript-description"))
    )
    description_text = description_element.get_attribute("textContent").strip()

    # Get apply URL
    apply_element = WebDriverWait(driver, 60).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "a[href*='propose_start']"))
    )
    apply_url = apply_element.get_attribute("href")
    
    # Generate proposal using the job info and description
    job_info = { 
        "description": description_text,
        "apply_url": apply_url
    }

    return job_info
    # proposal_text = generate_proposal(job_info)
    # # Replace selectors as needed
    # driver.find_element(By.NAME, "proposal").send_keys(proposal_text)
    # driver.find_element(By.NAME, "price").send_keys(price)
    # driver.find_element(By.NAME, "deadline").send_keys(deadline)
    # driver.find_element(By.CSS_SELECTOR, "button.send-bid").click()

def submit_bid(driver, url, proposal):
    driver.get(url)
    WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, "textarea[name='proposal']")))
    driver.find_element(By.CSS_SELECTOR, "textarea[name='proposal']").send_keys(proposal)
    driver.find_element(By.CSS_SELECTOR, "button.send-bid").click()


