import os
import subprocess
import pandas as pd
from glob import glob

PCAP_DIR = "traces/pcaps"
CSV_DIR = "traces/csv"
MY_IP = "192.168.0.174"

os.makedirs(CSV_DIR, exist_ok=True)


def convert_pcap(pcap_file):
    csv_temp = pcap_file.replace(".pcap", "_temp.csv")

    cmd = [
        "tshark",
        "-r", pcap_file,
        "-T", "fields",
        "-E", "header=y",
        "-E", "separator=,",
        "-e", "frame.time_epoch",
        "-e", "ip.src",
        "-e", "tcp.len",
        "-e", "udp.length"
    ]

    with open(csv_temp, "w") as f:
        subprocess.run(cmd, stdout=f)

    df = pd.read_csv(csv_temp)

    df["size"] = df["tcp.len"].fillna(0) + df["udp.length"].fillna(0)

    df["direction"] = df["ip.src"].apply(
        lambda x: 1 if x == MY_IP else -1
    )

    df = df[df["size"] > 0]

    df["delta_t"] = df["frame.time_epoch"].diff().fillna(0)

    df_final = df[["frame.time_epoch", "delta_t", "size", "direction"]]

    # Preserve site folder structure
    site_name = os.path.basename(os.path.dirname(pcap_file))
    site_csv_dir = os.path.join(CSV_DIR, site_name)
    os.makedirs(site_csv_dir, exist_ok=True)

    out_name = os.path.basename(pcap_file).replace(".pcap", ".csv")
    df_final.to_csv(os.path.join(site_csv_dir, out_name), index=False)

    os.remove(csv_temp)


def main():
    pcaps = glob(f"{PCAP_DIR}/**/*.pcap", recursive=True)

    for p in pcaps:
        print("<<<<<running for",p)
        convert_pcap(p)


if __name__ == "__main__":
    main()
