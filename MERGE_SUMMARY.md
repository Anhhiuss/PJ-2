# Main.py Merge Summary

## Overview
Successfully merged all functionality from `run_weed_laser.py` into `main.py`. The main.py is now the primary file with all features from both implementations.

## Key Features Merged

### 1. **Safety & Signal Handling**
- `_safe_exit()` - Gracefully handles SIGTERM/SIGINT signals
- Ensures laser is OFF immediately upon shutdown
- Ensures motor is stopped on signal

### 2. **Laser Control**
- `_fire_laser()` - Hard-capped laser firing with safety
  - Maximum pulse: 1.0 seconds (LASER_MAX_PULSE_SEC)
  - Default pulse: 0.2 seconds (LASER_DEFAULT_PULSE)
  - 5 pulse pattern (50ms ON, 50ms OFF) for better firing
  - Guaranteed OFF in finally block

### 3. **Detection & Filtering**
- `_parse_detections()` - Advanced detection parsing with:
  - Area normalization filtering (min_area_norm, max_area_norm)
  - ROI constraints (roi_top, roi_bottom)
  - Confidence scoring
  - Normalized coordinates for robust tracking

- `_sort_targets()` - Multiple aim strategies:
  - "center" - Closest to image center first
  - "left" - Leftmost targets first
  - "right" - Rightmost targets first

### 4. **State Machine (SCAN → AIM → SETTLE → FIRE → COOLDOWN)**
Upgraded voting/verification system:
- Voting window for stable target detection
- Multi-target queue (deque-based)
- Target re-verification before firing
- Shot target tracking to avoid duplicate hits
- Automatic reset on batch completion

### 5. **Motor Control**
- Command deduplication to prevent GPIO spam
- Forward/Stop commands with nonlocal tracking

### 6. **Command-Line Arguments**

#### Model & Hardware
```
--model          Path to YOLO model (default: models/best.pt)
--camera         Camera index (default: 0)
--picam2         Use Raspberry Pi Camera v2
--pca9685        Use PCA9685 servo controller
--no-motor       Disable motor control
--width          Frame width (default: 640)
--height         Frame height (default: 480)
```

#### Detection
```
--imgsz          YOLO inference size (default: 320)
--conf           Confidence threshold (default: 0.4)
--class-id       Target class ID (default: 1 for weeds)
--min-area       Minimum detection area ratio (default: 0.0003)
--max-area       Maximum detection area ratio (default: 0.5)
--roi-top        ROI top boundary (0-1, default: 0.3)
--roi-bottom     ROI bottom boundary (0-1, default: 1.0)
```

#### Targeting
```
--aim            Strategy: center|left|right (default: center)
--pan-gain       Pan servo gain (default: 0.6)
--tilt-gain      Tilt servo gain (default: 0.6)
--offset-pan     Pan angle offset (default: 0.0)
--offset-tilt    Tilt angle offset (default: 0.0)
```

#### Stability
```
--vote-window    Voting window size (default: 5)
--min-hits       Minimum hits to confirm (default: 3)
--max-targets    Maximum targets to queue (default: 3)
--settle         Settle time before firing (default: 0.3s)
--cooldown       Cooldown between shots (default: 0.4s)
--pulse          Laser pulse duration (default: 0.2s, max: 1.0s)
--resume-delay   Resume scan delay (default: 1.5s)
```

#### System
```
--fps            Target FPS (default: 10.0)
--frame-skip     Skip N frames for inference (default: 1)
--show           Display live video
--state-debug-log Enable state machine debug logging
--verbose        Verbose logging
--log-file       Log file path (default: empty)
```

## Function Mapping

| Function | Purpose | Line |
|----------|---------|------|
| `_safe_exit()` | Signal handler | 49 |
| `_fire_laser()` | Laser pulse control | 65 |
| `_parse_detections()` | Detection filtering | 98 |
| `_sort_targets()` | Target prioritization | 135 |
| `setup_logging()` | Logger initialization | 146 |
| `run_system()` | Main state machine | 164 |
| `parse_args()` | CLI argument parser | 462 |
| `main()` | Entry point | 506 |

## Usage Examples

### Basic weed detection with servo control:
```bash
python3 main.py --model models/best.pt --pca9685 --show
```

### With Raspberry Pi Camera v2:
```bash
python3 main.py --picam2 --pca9685
```

### High-speed targeting (30 FPS):
```bash
python3 main.py --fps 30 --frame-skip 1 --settle 0.2
```

### Conservative (more stable):
```bash
python3 main.py --vote-window 10 --min-hits 7 --settle 0.5
```

### Aggressive laser settings:
```bash
python3 main.py --pulse 0.3 --cooldown 0.2 --settle 0.1
```

### Debug mode with state logging:
```bash
python3 main.py --state-debug-log --show --log-file logs/debug.log
```

## Backward Compatibility

- Old `main.py` backed up as `main_old_backup.py`
- All original functionality preserved
- New merged version is drop-in replacement
- Same WIRING configuration
- Same hardware module APIs

## Testing

Run syntax check:
```bash
python3 -m py_compile main.py
```

## Notes

- Laser safety: 1.0s hard cap prevents equipment damage
- GPU memory: Frame skip helps reduce memory pressure
- GPIO optimization: Motor commands deduplicated
- Target tracking: Shot targets stored (max 50) to prevent re-firing
- State timeouts: 30s watchdog prevents stuck states
