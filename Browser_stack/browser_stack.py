import concurrent.futures
from selenium import webdriver
from elpais import scrape_elpais

USERNAME = '' 
ACCESS_KEY = ''
URL = f"https://{USERNAME}:{ACCESS_KEY}@hub-cloud.browserstack.com/wd/hub"

caps_list = [
    {"os": "Windows", "os_version": "10", "browser": "Chrome", "browser_version": "latest", "name": "Thread 1: Win10 Chrome"},
    {"os": "OS X", "os_version": "Big Sur", "browser": "Firefox", "browser_version": "latest", "name": "Thread 2: Mac Firefox"},
    {"os": "Windows", "os_version": "11", "browser": "Edge", "browser_version": "latest", "name": "Thread 3: Win11 Edge"},
    {"device": "Samsung Galaxy S22 Ultra", "os_version": "12.0", "browserName": "android", "real_mobile": "true", "name": "Thread 4: Galaxy S22"},
    {"device": "iPhone 13 Pro", "os_version": "15", "browserName": "ios", "real_mobile": "true", "name": "Thread 5: iPhone 13"}
]

def run_session(cap):
    print(f"Starting thread: {cap['name']}")
    bstack_options = {
        "os": cap.get("os"),
        "osVersion": cap.get("os_version"),
        "deviceName": cap.get("device"),
        "realMobile": cap.get("real_mobile"),
        "sessionName": cap["name"],
        "userName": USERNAME,
        "accessKey": ACCESS_KEY
    }
    bstack_options = {k: v for k, v in bstack_options.items() if v is not None}
    
    options = webdriver.ChromeOptions()
    options.set_capability('bstack:options', bstack_options)
    
    if "browser" in cap: options.set_capability("browserName", cap["browser"])
    elif "browserName" in cap: options.set_capability("browserName", cap["browserName"])
    if "browser_version" in cap: options.set_capability("browserVersion", cap["browser_version"])

    driver = None
    try:
        driver = webdriver.Remote(command_executor=URL, options=options)
        scrape_elpais(driver)
        driver.execute_script('browserstack_executor: {"action": "setSessionStatus", "arguments": {"status":"passed", "reason": "Scraping completed"}}')
    except Exception as e:
        print(f"Error in {cap['name']}: {e}")
        try:
            if driver:
                driver.execute_script('browserstack_executor: {"action": "setSessionStatus", "arguments": {"status":"failed", "reason": "Error occurred"}}')
        except:
            pass 

    finally:
        try:
            if driver:
                driver.quit()
        except:
            pass

if __name__ == "__main__":
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        executor.map(run_session, caps_list)