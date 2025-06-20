import os, time, json, schedule, logging
from browser import init_driver, get_lancers_jobs, get_cw_jobs, get_description, submit_bid
from genBid import generate_proposal
from dotenv import load_dotenv
from browser import login
from notifyEmail import send_email
from notifySlack import notify_slack
from translate import translate_to_english, is_japanese_text

TARGET_URLS_Lancers = {
    "Lancers_system": "https://www.lancers.jp/work/search/system?open=1",
    "Lancers_web":    "https://www.lancers.jp/work/search/web?open=1",
}

TARGET_URLS_CW = {
    "CW_system": "https://crowdworks.jp/public/jobs/search?category_id=226&order=new",
    "CW_AI": "https://crowdworks.jp/public/jobs/search?category_id=311&order=new"
}

if not os.path.exists('seen.json'):
    with open('seen.json','w') as f: f.write('{}')

def load_seen():
    if not os.path.exists("seen.json"):
        return [] 

    with open("seen.json", "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
            return data  # adjust based on your structure
        except json.JSONDecodeError:
            return []  # fallback for empty or invalid JSON

def save_seen(data):
    with open("seen.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def job_check(driver, index):  
    print(f"{index} Checking for new jobs...")
    seen = load_seen()

    new = []
    for dtype, url in TARGET_URLS_Lancers.items():
        new.extend(get_lancers_jobs(driver, url, dtype))
    for dtype, url in TARGET_URLS_CW.items():
        new.extend(get_cw_jobs(driver, url, dtype))

    for job in new:
        dtype, jid, title, url, job_type, price = job["dtype"], job["id"], job["title"], job["url"], job["type"], job["price"]

        if not any(item["id"] == jid for item in seen):
            
            if is_japanese_text(title):
                title = translate_to_english(title)
            print("✨NEW JOB✨")
            print(f"Time: {time.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"Type: {dtype}")
            print(f"ID: {jid}")
            print(f"Price: {price}")
            print(f"Job Type: {job_type}")
            print(f"Title: {title}")
            print(f"URL: {url}")
            
            notify_slack(dtype, price, title, url)
            
            logging.info(f"time: {time.strftime('%Y-%m-%d %H:%M:%S')} type: {dtype} job: {jid} – {job_type} - {title} - {url} - {price}")

            # job_info = get_description(driver, job["url"])
            
            # proposal = generate_proposal(job_info["description"])

            # submit_bid(driver, job_info["url"], proposal)

            # if seen:  # If seen list is not empty
            #     seen.pop(0)  # Remove first item
            seen.append({
                "time": time.strftime("%Y-%m-%d %H:%M:%S"),
                "dtype": dtype, 
                "id": jid, 
                "type": job_type,
                "title": title, 
                "url": url,
                "price": price,
                # "description": job_info["description"],
                # "proposal": proposal
            })
            # send_email(f"New job: {title}", f"URL: {job['url']}")
        

    save_seen(seen)
    print(f"{index} checked")

def main():
    load_dotenv()
    # logging.basicConfig(filename='bidbot.log', level=logging.INFO, format='%(asctime)s %(message)s')

    driver = init_driver()
    login(driver, os.getenv("EMAIL_USER"), os.getenv("EMAIL_PASS"))

    index = [0]  # using a list to hold the mutable index

    def scheduled_job():
        job_check(driver, index)
        index[0] += 1  # increment after each run

    schedule.every(1).minutes.do(scheduled_job)

    while True:
        schedule.run_pending()
        time.sleep(1)
    
    # driver.quit()

if __name__ == "__main__":
    main()
    # send_email("test", "test", "ravine0226@gmail.com")
