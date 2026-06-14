#!/bin/bash
PXI="sjtu@169.254.60.103"
PXI_DIR="C:/Users/sjtu/fdem_acquisition"
LOCAL_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "=== 1. 推送采集程序到 PXI ==="
scp "$LOCAL_DIR/calibration.py" "$PXI:$PXI_DIR/calibration.py"

echo "=== 2. 在 PXI 上运行采集 ==="
ssh "$PXI" "cd /d $PXI_DIR && python calibration.py"

echo "=== 3. 拉回数据 ==="
mkdir -p "$LOCAL_DIR/data"
scp "$PXI:$PXI_DIR/data/tx_signal.npy" "$LOCAL_DIR/tx_signal.npy"
scp "$PXI:$PXI_DIR/data/rx_signal.npy" "$LOCAL_DIR/rx_signal.npy"
scp "$PXI:$PXI_DIR/data/device_info.txt" "$LOCAL_DIR/data/device_info.txt"

echo "=== 4. 本地生成 STFT 图 ==="
python3 "$LOCAL_DIR/stft_plot.py"

echo "=== 5. 打开图片 ==="
open "$LOCAL_DIR/calibration_stft.png"

echo "=== 完成 ==="
