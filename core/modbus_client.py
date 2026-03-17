"""
core/modbus_client.py
Handles all Modbus TCP and RTU communication.
Uses pymodbus 3.x API.
"""

import time
import threading
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Callable

try:
    from pymodbus.client import ModbusTcpClient, ModbusSerialClient
    from pymodbus.exceptions import ModbusException, ConnectionException
    MODBUS_AVAILABLE = True
except ImportError:
    MODBUS_AVAILABLE = False


class ConnectionMode(Enum):
    TCP = "TCP"
    RTU = "RTU"


class RegisterType(Enum):
    COIL          = "Coil (0x)"           # Read/Write 1-bit
    DISCRETE      = "Discrete Input (1x)"  # Read-only 1-bit
    HOLDING       = "Holding Register (4x)"# Read/Write 16-bit
    INPUT         = "Input Register (3x)"  # Read-only 16-bit


@dataclass
class ModbusTag:
    """A single monitored PLC register/coil."""
    name: str
    register_type: RegisterType
    address: int
    unit_id: int = 1
    description: str = ""
    # Alarm config
    alarm_enabled: bool = False
    alarm_min: Optional[float] = None
    alarm_max: Optional[float] = None
    # Current state
    value: Optional[float] = None
    in_alarm: bool = False
    last_updated: float = 0.0
    scale_factor: float = 1.0
    offset: float = 0.0


@dataclass
class AlarmEvent:
    tag_name: str
    message: str
    value: float
    timestamp: float
    acknowledged: bool = False


class ModbusClientEngine:
    """
    Thread-safe Modbus client engine.
    Supports TCP and RTU modes.
    Polls registered tags at a configurable interval.
    """

    def __init__(self):
        self._client = None
        self._mode: ConnectionMode = ConnectionMode.TCP
        self._connected: bool = False
        self._lock = threading.Lock()

        # Tags registry
        self._tags: Dict[str, ModbusTag] = {}

        # Polling
        self._poll_interval: float = 1.0  # seconds
        self._poll_thread: Optional[threading.Thread] = None
        self._polling: bool = False

        # Callbacks
        self.on_tag_update: Optional[Callable] = None     # (tag_name, value)
        self.on_alarm:      Optional[Callable] = None     # (AlarmEvent)
        self.on_connect:    Optional[Callable] = None
        self.on_disconnect: Optional[Callable] = None
        self.on_error:      Optional[Callable] = None     # (str)

        # Alarm log
        self.alarm_log: List[AlarmEvent] = []

        # Connection params
        self._host = "127.0.0.1"
        self._port = 502
        self._serial_port = "COM1"
        self._baudrate = 9600
        self._unit_id = 1

    # ─────────────────────────────────────────
    #  CONNECTION
    # ─────────────────────────────────────────
    def connect_tcp(self, host: str, port: int = 502, unit_id: int = 1) -> bool:
        self._host = host
        self._port = port
        self._unit_id = unit_id
        self._mode = ConnectionMode.TCP

        if not MODBUS_AVAILABLE:
            if self.on_error:
                self.on_error("pymodbus not installed. Run: pip install pymodbus")
            return False

        try:
            self._client = ModbusTcpClient(host=host, port=port, timeout=3)
            result = self._client.connect()
            if result:
                self._connected = True
                if self.on_connect:
                    self.on_connect()
                self._start_polling()
                return True
            else:
                if self.on_error:
                    self.on_error(f"Could not connect to {host}:{port}")
                return False
        except Exception as e:
            if self.on_error:
                self.on_error(str(e))
            return False

    def connect_rtu(self, port: str, baudrate: int = 9600,
                    parity: str = "N", stopbits: int = 1,
                    bytesize: int = 8, unit_id: int = 1) -> bool:
        self._serial_port = port
        self._baudrate = baudrate
        self._unit_id = unit_id
        self._mode = ConnectionMode.RTU

        if not MODBUS_AVAILABLE:
            if self.on_error:
                self.on_error("pymodbus not installed. Run: pip install pymodbus pyserial")
            return False

        try:
            self._client = ModbusSerialClient(
                port=port, baudrate=baudrate,
                parity=parity, stopbits=stopbits,
                bytesize=bytesize, timeout=1
            )
            result = self._client.connect()
            if result:
                self._connected = True
                if self.on_connect:
                    self.on_connect()
                self._start_polling()
                return True
            else:
                if self.on_error:
                    self.on_error(f"Could not open serial port {port}")
                return False
        except Exception as e:
            if self.on_error:
                self.on_error(str(e))
            return False

    def disconnect(self):
        self._stop_polling()
        if self._client:
            try:
                self._client.close()
            except Exception:
                pass
        self._connected = False
        if self.on_disconnect:
            self.on_disconnect()

    @property
    def is_connected(self) -> bool:
        return self._connected

    @property
    def mode(self) -> ConnectionMode:
        return self._mode

    # ─────────────────────────────────────────
    #  TAG MANAGEMENT
    # ─────────────────────────────────────────
    def add_tag(self, tag: ModbusTag):
        self._tags[tag.name] = tag

    def remove_tag(self, name: str):
        self._tags.pop(name, None)

    def get_tag(self, name: str) -> Optional[ModbusTag]:
        return self._tags.get(name)

    def get_all_tags(self) -> List[ModbusTag]:
        return list(self._tags.values())

    def clear_tags(self):
        self._tags.clear()

    # ─────────────────────────────────────────
    #  READ / WRITE  (single operations)
    # ─────────────────────────────────────────
    def read_coil(self, address: int, unit: int = 1) -> Optional[bool]:
        if not self._connected or not self._client:
            return None
        with self._lock:
            try:
                rr = self._client.read_coils(address, count=1, slave=unit)
                if not rr.isError():
                    return bool(rr.bits[0])
            except Exception as e:
                if self.on_error:
                    self.on_error(f"Read coil {address} failed: {e}")
        return None

    def read_holding_register(self, address: int, unit: int = 1) -> Optional[int]:
        if not self._connected or not self._client:
            return None
        with self._lock:
            try:
                rr = self._client.read_holding_registers(address, count=1, slave=unit)
                if not rr.isError():
                    return rr.registers[0]
            except Exception as e:
                if self.on_error:
                    self.on_error(f"Read HR {address} failed: {e}")
        return None

    def read_input_register(self, address: int, unit: int = 1) -> Optional[int]:
        if not self._connected or not self._client:
            return None
        with self._lock:
            try:
                rr = self._client.read_input_registers(address, count=1, slave=unit)
                if not rr.isError():
                    return rr.registers[0]
            except Exception as e:
                if self.on_error:
                    self.on_error(f"Read IR {address} failed: {e}")
        return None

    def write_coil(self, address: int, value: bool, unit: int = 1) -> bool:
        """Write a single coil (digital output ON/OFF)."""
        if not self._connected or not self._client:
            if self.on_error:
                self.on_error("Not connected to PLC.")
            return False
        with self._lock:
            try:
                rr = self._client.write_coil(address, value, slave=unit)
                return not rr.isError()
            except Exception as e:
                if self.on_error:
                    self.on_error(f"Write coil {address} failed: {e}")
        return False

    def write_register(self, address: int, value: int, unit: int = 1) -> bool:
        """Write a single holding register."""
        if not self._connected or not self._client:
            if self.on_error:
                self.on_error("Not connected to PLC.")
            return False
        with self._lock:
            try:
                rr = self._client.write_register(address, value, slave=unit)
                return not rr.isError()
            except Exception as e:
                if self.on_error:
                    self.on_error(f"Write register {address} failed: {e}")
        return False

    def write_multiple_coils(self, address: int, values: list, unit: int = 1) -> bool:
        if not self._connected or not self._client:
            return False
        with self._lock:
            try:
                rr = self._client.write_coils(address, values, slave=unit)
                return not rr.isError()
            except Exception as e:
                if self.on_error:
                    self.on_error(f"Write coils failed: {e}")
        return False

    # ─────────────────────────────────────────
    #  POWER CONTROL HELPERS
    # ─────────────────────────────────────────
    def power_on(self, coil_address: int, unit: int = 1) -> bool:
        """Set coil HIGH → power ON."""
        return self.write_coil(coil_address, True, unit)

    def power_off(self, coil_address: int, unit: int = 1) -> bool:
        """Set coil LOW → power OFF."""
        return self.write_coil(coil_address, False, unit)

    def emergency_stop_all(self, coil_addresses: list, unit: int = 1) -> bool:
        """Write FALSE to all listed coil addresses — emergency stop."""
        success = True
        for addr in coil_addresses:
            if not self.write_coil(addr, False, unit):
                success = False
        return success

    # ─────────────────────────────────────────
    #  POLLING ENGINE
    # ─────────────────────────────────────────
    def _start_polling(self):
        self._polling = True
        self._poll_thread = threading.Thread(
            target=self._poll_loop, daemon=True, name="ModbusPollThread"
        )
        self._poll_thread.start()

    def _stop_polling(self):
        self._polling = False
        if self._poll_thread:
            self._poll_thread.join(timeout=3)

    def _poll_loop(self):
        while self._polling and self._connected:
            start = time.time()
            for tag in list(self._tags.values()):
                if not self._polling:
                    break
                self._poll_tag(tag)
            elapsed = time.time() - start
            sleep_time = max(0, self._poll_interval - elapsed)
            time.sleep(sleep_time)

    def _poll_tag(self, tag: ModbusTag):
        value = None
        try:
            if tag.register_type == RegisterType.COIL:
                raw = self.read_coil(tag.address, tag.unit_id)
                value = float(raw) if raw is not None else None
            elif tag.register_type == RegisterType.HOLDING:
                raw = self.read_holding_register(tag.address, tag.unit_id)
                value = float(raw) * tag.scale_factor + tag.offset if raw is not None else None
            elif tag.register_type == RegisterType.INPUT:
                raw = self.read_input_register(tag.address, tag.unit_id)
                value = float(raw) * tag.scale_factor + tag.offset if raw is not None else None
            elif tag.register_type == RegisterType.DISCRETE:
                raw = self.read_coil(tag.address, tag.unit_id)
                value = float(raw) if raw is not None else None
        except Exception:
            pass

        if value is not None:
            tag.value = value
            tag.last_updated = time.time()
            if self.on_tag_update:
                self.on_tag_update(tag.name, value)
            self._check_alarm(tag, value)

    def _check_alarm(self, tag: ModbusTag, value: float):
        if not tag.alarm_enabled:
            return
        triggered = False
        msg = ""
        if tag.alarm_max is not None and value > tag.alarm_max:
            triggered = True
            msg = f"{tag.name} HIGH: {value:.2f} > {tag.alarm_max}"
        elif tag.alarm_min is not None and value < tag.alarm_min:
            triggered = True
            msg = f"{tag.name} LOW: {value:.2f} < {tag.alarm_min}"

        if triggered and not tag.in_alarm:
            tag.in_alarm = True
            event = AlarmEvent(
                tag_name=tag.name,
                message=msg,
                value=value,
                timestamp=time.time()
            )
            self.alarm_log.append(event)
            if self.on_alarm:
                self.on_alarm(event)
        elif not triggered:
            tag.in_alarm = False

    def set_poll_interval(self, seconds: float):
        self._poll_interval = max(0.1, seconds)

    def acknowledge_alarm(self, index: int):
        if 0 <= index < len(self.alarm_log):
            self.alarm_log[index].acknowledged = True

    def clear_alarms(self):
        self.alarm_log.clear()
