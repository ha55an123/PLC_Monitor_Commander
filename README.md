# PLC COMMANDER — Modbus TCP/RTU Control Application

A professional industrial SCADA-style desktop application for monitoring and controlling
PLCs over Modbus TCP (Ethernet) or Modbus RTU (RS-485 Serial).

---

## FEATURES

- ⚡ **Real-time monitoring** — polls all configured tags at adjustable intervals
- 🔌 **Modbus TCP** — connects over Ethernet to any Modbus TCP device
- 📡 **Modbus RTU** — connects over RS-485/RS-232 serial to any Modbus RTU device
- 📊 **Live dashboard** — colour-coded value cards that flash red on alarm
- 🔆 **Power ON / OFF** — per-coil power buttons with confirmation for safety
- ⛔ **Emergency Stop** — single button to turn off ALL configured coil outputs
- 🔔 **Alarm system** — configurable min/max thresholds per tag, with event log
- ✎ **Manual write** — write any coil or holding register directly by address
- 🏷️ **Tag manager** — add/edit/remove monitored registers with scale and offset

---

## REQUIREMENTS

- Python 3.9 or higher
- Windows 10/11 or Linux (Ubuntu, Fedora, Debian, etc.)

---

## INSTALLATION

### Step 1 — Install Python
**Windows:** https://www.python.org/downloads/ → check ✅ "Add Python to PATH"
**Linux:**
```bash
sudo apt install python3 python3-pip        # Ubuntu/Debian
sudo dnf install python3 python3-pip        # Fedora
```

### Step 2 — Install dependencies
```bash
pip install PyQt6 pymodbus pyserial
```

### Step 3 — Run the application
**Windows:** Double-click `run.bat`  or  `python main.py`
**Linux:**   `./run.sh`              or  `python3 main.py`

---

## USAGE GUIDE

### 1. Configure Tags (Tags Tab)
Default tags are pre-loaded for common electrical systems.
Click **+ ADD TAG** to add your own registers:

| Field | Description |
|-------|-------------|
| Tag Name | Unique identifier (e.g. PUMP_1, VOLTAGE_L1) |
| Register Type | Coil (0x), Discrete (1x), Holding (4x), Input (3x) |
| Address | Modbus register address (0-based) |
| Unit ID | Slave device ID (1-247) |
| Scale Factor | Raw value × scale (e.g. 0.1 for a 16-bit int representing 24.5) |
| Offset | Added after scale (e.g. -40 for temperature offset) |
| Alarm Min/Max | Alert threshold values |

### 2. Connect to PLC
In the left sidebar:

**TCP (Ethernet):**
- Enter PLC IP address (e.g. 192.168.1.100)
- Port is 502 by default for Modbus TCP
- Set Unit ID to match your PLC slave address

**RTU (Serial RS-485):**
- Windows: COM1, COM2, etc.
- Linux: /dev/ttyUSB0, /dev/ttyS0, etc.
- Match baud rate, parity, stop bits to your PLC settings

Click **CONNECT**.

### 3. Monitor Dashboard
- Green values = normal
- Red flashing values = in alarm
- Use **ON / OFF** buttons to control individual coil outputs
- Use **EMERGENCY STOP** to turn off all coils instantly

### 4. Manual Write
Without a tag configured, you can still write any address:
- **Write Coil** — enter address + unit ID, select ON or OFF
- **Write Holding Register** — enter address, unit ID, and 16-bit integer value

### 5. Alarm Management
- The Alarms tab shows all triggered alarms in reverse time order
- Red = active, unacknowledged
- Click **ACK SELECTED** or **ACK ALL** to acknowledge
- Click **CLEAR LOG** to remove all alarm history

---

## MODBUS ADDRESS REFERENCE

| Modbus Type | Address Range | Access | Usage |
|-------------|--------------|--------|-------|
| Coil (0x) | 0 – 65535 | Read/Write | Digital outputs, relays, contactors |
| Discrete Input (1x) | 0 – 65535 | Read only | Digital inputs, sensors, switches |
| Holding Register (4x) | 0 – 65535 | Read/Write | Setpoints, speed references, config |
| Input Register (3x) | 0 – 65535 | Read only | Measured values: voltage, current, temp |

> **Note:** Address numbering is 0-based in this application.
> Some PLC documentation uses 1-based addressing — subtract 1 from their address.

---

## COMMON PLC CONNECTION SETTINGS

| PLC Brand | Protocol | Default Port/Port | Default Unit ID |
|-----------|----------|-------------------|-----------------|
| Siemens S7-1200/1500 | Modbus TCP | 502 | 1 |
| Schneider Modicon | Modbus TCP | 502 | 255 |
| ABB AC500 | Modbus TCP | 502 | 1 |
| Delta DVP | Modbus RTU | COM / 9600,N,8,1 | 1 |
| Mitsubishi FX | Modbus RTU | COM / 9600,E,7,1 | 1 |
| Omron CP1L | Modbus RTU | COM / 9600,N,8,2 | 1 |
| Allen Bradley Micro850 | Modbus TCP | 502 | 1 |

---

## SERIAL PORT NAMES

| OS | USB-to-RS485 adapter | Built-in serial |
|----|---------------------|-----------------|
| Windows | COM3, COM4, COM5... | COM1, COM2 |
| Linux | /dev/ttyUSB0, /dev/ttyUSB1... | /dev/ttyS0 |

**Linux tip:** If you get permission denied on serial port:
```bash
sudo usermod -a -G dialout $USER
# Then log out and back in
```

---

## PROJECT STRUCTURE

```
plc_controller/
├── main.py                  ← Entry point
├── requirements.txt
├── run.bat                  ← Windows launcher
├── run.sh                   ← Linux launcher
├── core/
│   └── modbus_client.py     ← Modbus engine (TCP + RTU, polling, alarms)
└── ui/
    ├── main_window.py        ← Main window + tab assembly
    ├── connection_panel.py   ← Connection settings sidebar
    ├── dashboard.py          ← Live values + power control
    ├── tag_manager.py        ← Tag configuration table
    ├── alarms_tab.py         ← Alarm viewer
    └── styles.py             ← Industrial dark theme stylesheet
```

---

## TROUBLESHOOTING

| Problem | Solution |
|---------|----------|
| "No module named pymodbus" | `pip install pymodbus` |
| "No module named PyQt6" | `pip install PyQt6` |
| TCP connection timeout | Check PLC IP, firewall, and Modbus TCP enabled on PLC |
| RTU no response | Check COM port name, baud rate, parity matches PLC |
| Values show "—" | Tag address may be wrong, or PLC not polled yet |
| Permission denied (Linux serial) | `sudo usermod -a -G dialout $USER` then re-login |
| E-Stop not working | Ensure coil tags are configured with correct addresses |
