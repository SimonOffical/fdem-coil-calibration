"""计算每个频率下发射与接收的相位差，绘制频率-相位差曲线"""

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FS = 250_000
FREQ_START = 1000.0
FREQ_STOP = 50000.0
FREQ_STEP = 500.0
FREQS = np.arange(FREQ_START, FREQ_STOP + FREQ_STEP, FREQ_STEP)

N_AMP = 20
DURATION_PER_AMP = 0.010
SAMPLES_PER_AMP = int(DURATION_PER_AMP * FS)
SAMPLES_PER_FREQ = SAMPLES_PER_AMP * N_AMP

if __name__ == "__main__":
    save_dir = os.path.dirname(os.path.abspath(__file__))
    all_tx = np.load(os.path.join(save_dir, "tx_signal.npy"))
    all_rx = np.load(os.path.join(save_dir, "rx_signal.npy"))

    phase_diffs = []

    for i, freq in enumerate(FREQS):
        start = i * SAMPLES_PER_FREQ
        end = start + SAMPLES_PER_FREQ
        tx_seg = all_tx[start:end]
        rx_seg = all_rx[start:end]

        tx_fft = np.fft.rfft(tx_seg)
        rx_fft = np.fft.rfft(rx_seg)
        freqs_fft = np.fft.rfftfreq(len(tx_seg), d=1.0 / FS)

        idx = np.argmin(np.abs(freqs_fft - freq))

        phase_tx = np.angle(tx_fft[idx])
        phase_rx = np.angle(rx_fft[idx])
        diff = np.degrees(phase_rx - phase_tx)
        diff = (diff + 180) % 360 - 180

        phase_diffs.append(diff)

    phase_diffs = np.array(phase_diffs)

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(FREQS / 1000, phase_diffs, ".-", markersize=4)
    ax.set_xlabel("Frequency (kHz)")
    ax.set_ylabel("Phase Difference (deg)")
    ax.set_title("TX-RX Phase Difference vs Frequency")
    ax.grid(True)
    ax.set_xlim(FREQS[0] / 1000, FREQS[-1] / 1000)

    plt.tight_layout()
    out_path = os.path.join(save_dir, "phase_diff.png")
    plt.savefig(out_path, dpi=150)
    print(f"Phase plot saved: {out_path}")
