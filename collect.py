import os
import time
import subprocess
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from tqdm import tqdm

# CONFIG 
RUNS_PER_SITE = 20
CAPTURE_TIME = 25
INTERFACE = "wlp3s0"
PCAP_DIR = "traces/pcaps"
SITE_LIST = "sites.txt"
COOLDOWN_TIME = 5


os.makedirs(PCAP_DIR, exist_ok=True)


def create_driver():
    options = Options()
    options.add_argument("--incognito")
    options.add_argument("--disable-cache")
    options.add_argument("--disk-cache-size=0")
    options.add_argument("--disable-application-cache")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    # options.add_argument("--headless=new")

    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(60)
    return driver


def start_capture(output_file):
    cmd = [
        "tcpdump",
        "-i", INTERFACE,
        "-w", output_file,
        "-G", str(CAPTURE_TIME),
        "-W", "1"
    ]

    return subprocess.Popen(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )


def load_sites():
    with open(SITE_LIST, "r") as f:
        return [line.strip() for line in f if line.strip()]


def sanitize(url):
    return (
        url.replace("https://", "")
        .replace("http://", "")
        .replace("www.", "")
        .split("/")[0]
    )


def main():
    sites = load_sites()

    for site in sites:
        site_name = sanitize(site)

        # 🔥 Create per-site folder
        site_folder = os.path.join(PCAP_DIR, site_name)
        os.makedirs(site_folder, exist_ok=True)

        for run in tqdm(range(RUNS_PER_SITE), desc=site_name):
            driver = None
            try:
                pcap_path = os.path.join(
                    site_folder,
                    f"{site_name}_run{run}.pcap"
                )

                cap = start_capture(pcap_path)
                time.sleep(2)

                driver = create_driver()
                driver.get(site)

                cap.wait()

            except Exception as e:
                print(f"\nError on {site_name} run {run}: {e}")

            finally:
                if driver:
                    driver.quit()

                time.sleep(COOLDOWN_TIME)


if __name__ == "__main__":
    main()
