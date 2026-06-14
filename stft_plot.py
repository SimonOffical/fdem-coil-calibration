"""加载采集数据，进行 STFT 可视化（支持并行加速）"""

import os
import time
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.signal import stft

FS = 250_000
NPERSEG = 2048
NOVERLAP = 1024
NFFT = 4096
STEP = NPERSEG - NOVERLAP


def stft_chunk(chunk):
    _, _, Zxx = stft(chunk, fs=FS, nperseg=NPERSEG, noverlap=NOVERLAP,
                     nfft=NFFT, window="blackmanharris")
    return Zxx


def parallel_stft(signal, n_workers):
    n = len(signal)
    chunk_size = (n // n_workers) + NPERSEG
    overlap_pad = NPERSEG

    chunks = []
    for i in range(n_workers):
        s = i * (n // n_workers)
        e = min(s + chunk_size, n)
        if i > 0:
            s = max(s - overlap_pad, 0)
        chunks.append(signal[s:e])

    with ProcessPoolExecutor(max_workers=n_workers) as executor:
        results = list(executor.map(stft_chunk, chunks))

    trim_frames = overlap_pad // STEP
    parts = []
    for i, Zxx in enumerate(results):
        if i == 0:
            parts.append(Zxx)
        else:
            parts.append(Zxx[:, trim_frames:])

    Zxx_full = np.concatenate(parts, axis=1)
    total_frames = (n - NPERSEG) // STEP + 1
    Zxx_full = Zxx_full[:, :total_frames]

    f_stft = np.fft.rfftfreq(NFFT, d=1.0 / FS)
    t_stft = np.arange(Zxx_full.shape[1]) * STEP / FS
    return f_stft, t_stft, Zxx_full


if __name__ == "__main__":
    save_dir = os.path.dirname(os.path.abspath(__file__))
    n_workers = os.cpu_count()

    all_tx = np.load(os.path.join(save_dir, "tx_signal.npy"))
    all_rx = np.load(os.path.join(save_dir, "rx_signal.npy"))
    print(f"Loaded TX: {all_tx.shape}, RX: {all_rx.shape}")

    print(f"Computing STFT (parallel, {n_workers} workers) ...")
    t0 = time.time()
    f_stft, t_stft, Zxx = parallel_stft(all_rx, n_workers)
    elapsed = time.time() - t0

    magnitude_db = 20 * np.log10(np.abs(Zxx) + 1e-10)
    print(f"STFT shape: {Zxx.shape} (freq_bins x time_frames), took {elapsed:.2f}s")

    fig, axes = plt.subplots(3, 1, figsize=(16, 12))

    t_total = np.arange(len(all_rx)) / FS * 1000
    axes[0].plot(t_total, all_tx, linewidth=0.3)
    axes[0].set_ylabel("Voltage (V)")
    axes[0].set_title("TX Signal (ao0)")
    axes[0].set_xlabel("Time (ms)")

    axes[1].plot(t_total, all_rx, linewidth=0.3)
    axes[1].set_ylabel("Voltage (V)")
    axes[1].set_title("RX Signal (ai31)")
    axes[1].set_xlabel("Time (ms)")

    vmax = magnitude_db.max()
    vmin = vmax - 80
    im = axes[2].pcolormesh(t_stft * 1000, f_stft / 1000, magnitude_db,
                            shading="gouraud", cmap="inferno", vmin=vmin, vmax=vmax,
                            rasterized=True)
    axes[2].set_ylabel("Frequency (kHz)")
    axes[2].set_xlabel("Time (ms)")
    axes[2].set_title("STFT of RX Signal (dB)")
    axes[2].set_ylim(0, 55)
    plt.colorbar(im, ax=axes[2], label="Magnitude (dB)")

    plt.tight_layout()
    out_path = os.path.join(save_dir, "calibration_stft.png")
    plt.savefig(out_path, dpi=100)
    print(f"Plot saved: {out_path}")
