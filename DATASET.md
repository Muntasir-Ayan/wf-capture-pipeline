# Dataset Description

## Overview
This dataset contains packet-sequence features extracted from encrypted web traffic for a **closed-world website fingerprinting** setting. Each sample corresponds to a single page load of a target website captured via `tcpdump`, then converted to a sequence of packet-level features using `tshark` and `convert_pcaps.py`.

## Collection Pipeline

1. **Traffic capture** (`collect.py`)
- Visits each URL in `sites.txt` using Chrome (incognito, cache disabled).
- Captures traffic using `tcpdump` on the configured network interface.
- Produces one PCAP per site per run.

2. **Feature extraction** (`convert_pcaps.py`)
- Parses each PCAP with `tshark`.
- Computes per-packet features and outputs a CSV per capture.


## Directory Layout

```
traces/
├── pcaps/
│   ├── wikipedia.org/
│   │   ├── wikipedia.org_run0.pcap
│   │   └── ...
│   └── ...
└── csv/
    ├── wikipedia.org/
    │   ├── wikipedia.org_run0.csv
    │   └── ...
    └── ...
```

## Per-Capture CSV Schema

Each CSV represents one visit to one site and contains a sequence of packets with the following columns:

| Column | Type | Description |
|---|---|---|
| `frame.time_epoch` | float | Packet timestamp (Unix epoch, seconds). |
| `delta_t` | float | Time since previous packet in the capture. The first row is `0`. |
| `size` | float | Packet payload size (bytes). Computed as `tcp.len + udp.length`. |
| `direction` | int | Packet direction: `+1` outgoing (source IP = `MY_IP`), `-1` incoming. |

Only packets with `size > 0` are retained.

## Labels

- A **label** corresponds to the site domain (e.g., `wikipedia.org`).
- Labels are derived from filenames (e.g., `wikipedia.org_run3.csv`) or folder names in `traces/csv/<site>/`.
- If using `utils.py` to build `dataset.csv`, a `label` column is appended per row.

## Key Parameters (from `collect.py`)

- `RUNS_PER_SITE`: number of page-load captures per site (default: 20).
- `CAPTURE_TIME`: capture duration in seconds (default: 25).
- `COOLDOWN_TIME`: delay between runs (default: 5 seconds).
- `INTERFACE`: network interface used by `tcpdump`.

## Limitations

- This is **closed-world** data: only the sites listed in `sites.txt` are captured.
- Network conditions (bandwidth, latency, background traffic) will affect traces.
- DNS, CDN routing, and dynamic content can introduce variability across runs.
- Data is collected from a single machine and IP by default; multi-user generalization is not guaranteed.

## Intended Use

- Training and evaluating website fingerprinting models.
- Studying packet-sequence feature engineering and traffic analysis.

## Ethical and Legal Notes

- Only capture traffic you are authorized to collect.
- Respect website terms of service and local laws.
- Avoid capturing sensitive personal data or third-party traffic.
