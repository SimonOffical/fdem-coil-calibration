# FDEM 线圈相位和幅值校正实验

对发射/接收链路进行扫频扫幅校正，测量不同频率和幅值下的相位差与增益特性。

## 实验参数

| 参数 | 值 |
|------|------|
| 频率范围 | 1 kHz ~ 50 kHz，步进 500 Hz（99 个频点） |
| 幅值范围 | 0.1 V ~ 5.0 V，20 级 |
| 每级持续时间 | 10 ms |
| 采样率 | 250 kS/s |
| 发射通道 | PXI2Slot3/ao0 |
| 接收通道 | PXI2Slot2/ai31 |

## 脚本说明

### `run_calibration.sh`

一键执行脚本，完成从部署到可视化的完整流程：

1. 将 `calibration.py` 推送到 PXI 上位机
2. SSH 远程执行采集
3. 拉回 `tx_signal.npy` 和 `rx_signal.npy`
4. 本地运行 STFT 可视化
5. 自动打开生成的图片

### `calibration.py`

数据采集脚本，运行在 PXI 上位机（Windows）。使用 NI-DAQmx 驱动，对每个频率依次生成 20 级幅值的正弦信号并通过 ao0 发射，同时在 ai31 同步采集接收信号。采集结果保存为 `tx_signal.npy` 和 `rx_signal.npy`。

### `stft_plot.py`

STFT 可视化脚本。加载采集数据，使用多进程并行计算短时傅里叶变换，生成三子图：

- TX 时域波形
- RX 时域波形
- RX 信号的 STFT 频谱图（dB）

输出：`calibration_stft.png`

### `phase_plot.py`

频率-相位差曲线绘制脚本。对每个频率段做 FFT，提取发射与接收在目标频率上的相位，计算相位差并绘制为频率的函数。

输出：`phase_diff.png`

### `phase_vs_amp.py`

相位差与幅值关系分析脚本。对每个频率的 20 级幅值分别计算相位差，分析相位是否随幅值变化（理想情况下应保持恒定）。绘制：

- 选定频率下相位差随幅值的变化曲线
- 所有频率下相位差标准差

输出：`phase_vs_amp.png`

## 数据文件

| 文件 | 说明 |
|------|------|
| `tx_signal.npy` | 发射信号（所有频率拼接） |
| `rx_signal.npy` | 接收信号（所有频率拼接） |

## 使用方法

```bash
# 完整流程（需要 PXI 在线）
./run_calibration.sh

# 仅本地分析（已有数据）
python3 stft_plot.py
python3 phase_plot.py
python3 phase_vs_amp.py
```
