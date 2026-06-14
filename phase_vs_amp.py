"""检查同一频率下，相位差与幅值的关系"""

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
AMP_MIN = 0.1
AMP_MAX = 5.0
AMPS = np.linspace(AMP_MIN, AMP_MAX, N_AMP)
DURATION_PER_AMP = 0.010
SAMPLES_PER_AMP = int(DURATION_PER_AMP * FS)
SAMPLES_PER_FREQ = SAMPLES_PER_AMP * N_AMP

if __name__ == "__main__":
    save_dir = os.path.dirname(os.path.abspath(__file__))
    all_tx = np.load(os.path.join(save_dir, "tx_signal.npy"))
    all_rx = np.load(os.path.join(save_dir, "rx_signal.npy"))

    phase_matrix = np.zeros((len(FREQS), N_AMP))

    for i, freq in enumerate(FREQS):
        freq_start = i * SAMPLES_PER_FREQ
        for j in range(N_AMP):
            s = freq_start + j * SAMPLES_PER_AMP
            e = s + SAMPLES_PER_AMP
            tx_seg = all_tx[s:e]
            rx_seg = all_rx[s:e]

            tx_fft = np.fft.rfft(tx_seg)
            rx_fft = np.fft.rfft(rx_seg)
            freqs_fft = np.fft.rfftfreq(SAMPLES_PER_AMP, d=1.0 / FS)
            idx = np.argmin(np.abs(freqs_fft - freq))

            phase_tx = np.angle(tx_fft[idx])
            phase_rx = np.angle(rx_fft[idx])
            diff = np.degrees(phase_rx - phase_tx)
            diff = (diff + 180) % 360 - 180
            phase_matrix[i, j] = diff

    std_per_freq = np.std(phase_matrix, axis=1)
    range_per_freq = np.ptp(phase_matrix, axis=1)

    print(f"Phase std  across amplitudes: mean={std_per_freq.mean():.2f} deg, max={std_per_freq.max():.2f} deg")
    print(f"Phase range across amplitudes: mean={range_per_freq.mean():.2f} deg, max={range_per_freq.max():.2f} deg")

    fig, axes = plt.subplots(2, 1, figsize=(12, 8))

    select_freqs = [1000, 5000, 10000, 20000, 30000, 50000]
    for freq in select_freqs:
        idx = np.argmin(np.abs(FREQS - freq))
        axes[0].plot(AMPS, phase_matrix[idx, :], ".-", label=f"{freq/1000:.0f} kHz")
    axes[0].set_xlabel("Amplitude (V)")
    axes[0].set_ylabel("Phase Difference (deg)")
    axes[0].set_title("Phase Difference vs Amplitude (selected frequencies)")
    axes[0].legend()
    axes[0].grid(True)

    axes[1].plot(FREQS / 1000, std_per_freq, ".-", markersize=3)
    axes[1].set_xlabel("Frequency (kHz)")
    axes[1].set_ylabel("Std of Phase Diff (deg)")
    axes[1].set_title("Phase Variation (std) across 20 amplitudes per frequency")
    axes[1].grid(True)

    plt.tight_layout()
    out_path = os.path.join(save_dir, "phase_vs_amp.png")
    plt.savefig(out_path, dpi=150)
    print(f"Plot saved: {out_path}")
