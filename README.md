# Website Fingerprinting Data Collection

Closed-world website fingerprinting data collection pipeline. Captures encrypted traffic traces for multiple websites, converts them into packet-sequence features, and prepares data for ML classification.

## Project Structure

```
wf-project/
├── collect.py           # Capture traffic traces (PCAPs)
├── convert_pcaps.py     # Convert PCAPs to CSV features
├── sites.txt            # Target websites (one URL per line)
├── traces/
│   ├── pcaps/           # Raw captures (per-site folders)
│   └── csv/             # Converted features (per-site folders)
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.10+
- Chrome browser
- ChromeDriver compatible with your Chrome version
- `tcpdump`
- `tshark` (Wireshark CLI)
- Python packages in `requirements.txt`

Install Python dependencies:

```bash
pip install -r requirements.txt
```

Example `requirements.txt`:

```
selenium
pandas
tqdm
```

## Setup

Install capture tools and grant `tcpdump` capabilities (avoid sudo during capture):

```bash
sudo apt install tcpdump tshark
sudo setcap cap_net_raw,cap_net_admin=eip $(which tcpdump)
```

Find your network interface:

```bash
ip a
```

Update `collect.py`:

```python
INTERFACE = "wlp3s0"  # your active Wi-Fi or Ethernet interface
```

Set your local IP in `convert_pcaps.py`:

```python
MY_IP = "192.168.0.xxx"
```

## Usage

1. Prepare site list

Edit `sites.txt` with 20–30 websites:

```
https://www.wikipedia.org
https://www.nytimes.com
...
```

2. Collect traffic traces (PCAP)

```bash
python collect.py
```

Behavior:
- Captures each site `RUNS_PER_SITE` times
- Each capture lasts `CAPTURE_TIME` seconds
- Saves PCAPs under `traces/pcaps/<site>/`

3. Convert PCAPs to CSV features

```bash
python convert_pcaps.py
```

Behavior:
- Recursively converts PCAPs from `traces/pcaps/**`
- Saves CSVs under `traces/csv/<site>/`

Features computed:
- Packet size (`tcp.len + udp.length`)
- Direction (`+1` outgoing, `-1` incoming)
- Inter-arrival time (`delta_t`)

## Features Extracted

Each CSV row contains:

| Column            | Description                                 |
|-------------------|---------------------------------------------|
| `frame.time_epoch`| Packet timestamp                             |
| `delta_t`         | Time since previous packet                   |
| `size`            | Packet size (bytes)                          |
| `direction`       | Packet direction (`+1` outgoing, `-1` incoming) |

These features are compatible with machine learning classifiers for website fingerprinting.

## Notes

- Use incognito mode and clear cache between runs for reproducibility.
- Start with 1–2 runs per site to validate the pipeline before full collection.
- PCAPs and CSVs are stored in per-site folders for clarity.
- `convert_pcaps.py` supports recursive folder structure.
- `setcap` avoids `sudo` during capture and prevents Chrome root issues.
- Enable headless Chrome by uncommenting `--headless=new` in `collect.py`.
