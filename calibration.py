"""校正实验：ao0 发射扫频扫幅信号，ai31 接收，STFT 可视化"""

import os
import datetime
import numpy as np
import nidaqmx
import nidaqmx.system
from nidaqmx.constants import AcquisitionType


DEV_TX = "PXI2Slot3"
DEV_RX = "PXI2Slot2"
FS = 250_000

FREQ_START = 1000.0
FREQ_STOP = 50000.0
FREQ_STEP = 500.0
FREQS = np.arange(FREQ_START, FREQ_STOP + FREQ_STEP, FREQ_STEP)

N_AMP = 20
AMP_MIN = 0.1
AMP_MAX = 5.0
AMPS = np.linspace(AMP_MIN, AMP_MAX, N_AMP)

DURATION_PER_AMP = 0.010  # 10 ms
SAMPLES_PER_AMP = int(DURATION_PER_AMP * FS)

SAVE_DIR = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(SAVE_DIR, "data"), exist_ok=True)


def save_device_info():
    system = nidaqmx.system.System.local()
    lines = []
    lines.append(f"NI-DAQmx Driver Version: {system.driver_version.major_version}."
                 f"{system.driver_version.minor_version}.{system.driver_version.update_version}")
    lines.append(f"Timestamp: {datetime.datetime.now().isoformat()}")
    lines.append("")

    for dev in system.devices:
        lines.append(f"Device: {dev.name}")
        lines.append(f"  Product Type: {dev.product_type}")
        lines.append(f"  Serial Number: {dev.serial_num}")
        try:
            lines.append(f"  Product Category: {dev.product_category.name}")
        except Exception:
            pass
        if dev.ai_physical_chans:
            lines.append(f"  AI Channels: {len(dev.ai_physical_chans)}")
        if dev.ao_physical_chans:
            lines.append(f"  AO Channels: {len(dev.ao_physical_chans)}")
        if dev.di_lines:
            lines.append(f"  DI Lines: {len(dev.di_lines)}")
        if dev.do_lines:
            lines.append(f"  DO Lines: {len(dev.do_lines)}")
        lines.append("")

    txt_path = os.path.join(SAVE_DIR, "data", "device_info.txt")
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Device info saved: {txt_path}")


def generate_signal(freq):
    segments = []
    for amp in AMPS:
        t_seg = np.arange(SAMPLES_PER_AMP) / FS
        seg = amp * np.sin(2 * np.pi * freq * t_seg)
        segments.append(seg)
    return np.concatenate(segments)


def acquire_one_freq(freq):
    signal = generate_signal(freq)
    n_total = len(signal)

    ao_task = nidaqmx.Task(f"Tx_f{int(freq)}")
    ai_task = nidaqmx.Task(f"Rx_f{int(freq)}")

    try:
        ao_task.ao_channels.add_ao_voltage_chan(
            f"{DEV_TX}/ao0", min_val=-10.0, max_val=10.0
        )
        ao_task.timing.cfg_samp_clk_timing(
            rate=FS, sample_mode=AcquisitionType.FINITE, samps_per_chan=n_total
        )
        ao_task.write(signal, auto_start=False)

        ai_task.ai_channels.add_ai_voltage_chan(
            f"{DEV_RX}/ai31", min_val=-10.0, max_val=10.0
        )
        ai_task.timing.cfg_samp_clk_timing(
            rate=FS, sample_mode=AcquisitionType.FINITE, samps_per_chan=n_total
        )

        ai_task.start()
        ao_task.start()

        timeout = n_total / FS + 5
        ao_task.wait_until_done(timeout=timeout)
        ai_task.wait_until_done(timeout=timeout)

        data_rx = np.array(ai_task.read(
            number_of_samples_per_channel=n_total, timeout=5
        ), dtype=np.float64)

    finally:
        ao_task.close()
        ai_task.close()

    return signal, data_rx


save_device_info()

print(f"Frequencies: {FREQS[0]:.0f} ~ {FREQS[-1]:.0f} Hz, {len(FREQS)} steps")
print(f"Amplitudes: {AMP_MIN} ~ {AMP_MAX} V, {N_AMP} levels")
print(f"Duration per amp: {DURATION_PER_AMP*1000:.0f} ms")
print(f"Samples per freq: {SAMPLES_PER_AMP * N_AMP}")
print("=" * 50)

all_tx = []
all_rx = []

for i, freq in enumerate(FREQS):
    print(f"[{i+1}/{len(FREQS)}] freq={freq:.0f} Hz ...", end=" ", flush=True)
    tx, rx = acquire_one_freq(freq)
    all_tx.append(tx)
    all_rx.append(rx)
    print(f"RX max={rx.max():.4f} V")

all_tx = np.concatenate(all_tx)
all_rx = np.concatenate(all_rx)

np.save(os.path.join(SAVE_DIR, "data", "tx_signal.npy"), all_tx)
np.save(os.path.join(SAVE_DIR, "data", "rx_signal.npy"), all_rx)
print(f"\nData saved. Total samples: {len(all_rx)}")
print("Run stft_plot.py to visualize.")

 # todo：把文件发送到mac
