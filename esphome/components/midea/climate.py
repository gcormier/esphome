from esphome import automation
import esphome.codegen as cg
from esphome.components import (
    binary_sensor,
    climate,
    remote_base,
    remote_transmitter,
    sensor,
    switch,
    uart,
)
from esphome.components.climate import (
    CLIMATE_MODES,
    CLIMATE_PRESETS,
    CLIMATE_SWING_MODES,
)
from esphome.components.remote_base import CONF_TRANSMITTER_ID
import esphome.config_validation as cv
from esphome.const import (
    CONF_AUTOCONF,
    CONF_BEEPER,
    CONF_CUSTOM_FAN_MODES,
    CONF_CUSTOM_PRESETS,
    CONF_ID,
    CONF_NUM_ATTEMPTS,
    CONF_OUTDOOR_TEMPERATURE,
    CONF_PERIOD,
    CONF_POSITION,
    CONF_SUPPORTED_MODES,
    CONF_SUPPORTED_PRESETS,
    CONF_SUPPORTED_SWING_MODES,
    CONF_TEMPERATURE,
    CONF_TIMEOUT,
    CONF_USE_FAHRENHEIT,
    DEVICE_CLASS_CURRENT,
    DEVICE_CLASS_DURATION,
    DEVICE_CLASS_FREQUENCY,
    DEVICE_CLASS_PROBLEM,
    DEVICE_CLASS_RUNNING,
    DEVICE_CLASS_HUMIDITY,
    DEVICE_CLASS_POWER,
    DEVICE_CLASS_TEMPERATURE,
    DEVICE_CLASS_VOLTAGE,
    ENTITY_CATEGORY_DIAGNOSTIC,
    ICON_FAN,
    ICON_POWER,
    ICON_THERMOMETER,
    ICON_WATER_PERCENT,
    PLATFORM_ESP32,
    PLATFORM_ESP8266,
    STATE_CLASS_MEASUREMENT,
    STATE_CLASS_TOTAL_INCREASING,
    UNIT_AMPERE,
    UNIT_CELSIUS,
    UNIT_HERTZ,
    UNIT_HOUR,
    UNIT_PERCENT,
    UNIT_REVOLUTIONS_PER_MINUTE,
    UNIT_VOLT,
    UNIT_WATT,
)
from esphome.core import CORE
from esphome.types import ConfigType

try:
    from esphome.components.const import CONF_SUPPLY_VOLTAGE
except ImportError:  # loaded alone through external_components, on a stock ESPHome
    CONF_SUPPLY_VOLTAGE = "supply_voltage"

CODEOWNERS = ["@dudanov"]
DEPENDENCIES = ["climate", "uart"]
AUTO_LOAD = ["sensor", "binary_sensor", "switch"]
CONF_POWER_USAGE = "power_usage"
CONF_HUMIDITY_SETPOINT = "humidity_setpoint"
CONF_COMPRESSOR_FREQUENCY = "compressor_frequency"
CONF_COMPRESSOR_TARGET_FREQUENCY = "compressor_target_frequency"
CONF_INDOOR_COIL_TEMPERATURE = "indoor_coil_temperature"
CONF_OUTDOOR_COIL_TEMPERATURE = "outdoor_coil_temperature"
CONF_DISCHARGE_TEMPERATURE = "discharge_temperature"
CONF_INDOOR_FAN_SPEED = "indoor_fan_speed"
CONF_OUTDOOR_FAN_SPEED = "outdoor_fan_speed"
CONF_DEFROST_PHASE = "defrost_phase"
CONF_POWERED_HOURS = "powered_hours"
CONF_COMPRESSOR_TOTAL_HOURS = "compressor_total_hours"
CONF_COMPRESSOR_RUN_HOURS = "compressor_run_hours"
CONF_COMPRESSOR_CURRENT = "compressor_current"
CONF_INDOOR_AIR_TEMPERATURE = "indoor_air_temperature"
CONF_OUTDOOR_AIR_TEMPERATURE = "outdoor_air_temperature"
CONF_INDOOR_FAN_TARGET_SPEED = "indoor_fan_target_speed"
CONF_OUTDOOR_FAN_TARGET_SPEED = "outdoor_fan_target_speed"
CONF_OUTDOOR_UNIT_POWER = "outdoor_unit_power"
CONF_HORIZONTAL_VANE_ANGLE = "horizontal_vane_angle"
CONF_VERTICAL_VANE_ANGLE = "vertical_vane_angle"
CONF_WATER_PUMP = "water_pump"
CONF_ERROR_CODE = "error_code"
CONF_FILTER_FULL = "filter_full"
# Run data sensors: any of them turns on the 0xC1 group queries (every 30 s)
TELEMETRY_SENSORS = {
    CONF_COMPRESSOR_FREQUENCY: "set_compressor_frequency_sensor",
    CONF_COMPRESSOR_TARGET_FREQUENCY: "set_compressor_target_frequency_sensor",
    CONF_SUPPLY_VOLTAGE: "set_supply_voltage_sensor",
    CONF_INDOOR_COIL_TEMPERATURE: "set_indoor_coil_temperature_sensor",
    CONF_OUTDOOR_COIL_TEMPERATURE: "set_outdoor_coil_temperature_sensor",
    CONF_DISCHARGE_TEMPERATURE: "set_discharge_temperature_sensor",
    CONF_INDOOR_FAN_SPEED: "set_indoor_fan_speed_sensor",
    CONF_OUTDOOR_FAN_SPEED: "set_outdoor_fan_speed_sensor",
    CONF_DEFROST_PHASE: "set_defrost_phase_sensor",
    CONF_POWERED_HOURS: "set_powered_hours_sensor",
    CONF_COMPRESSOR_TOTAL_HOURS: "set_compressor_total_hours_sensor",
    CONF_COMPRESSOR_RUN_HOURS: "set_compressor_run_hours_sensor",
    CONF_COMPRESSOR_CURRENT: "set_compressor_current_sensor",
    CONF_INDOOR_AIR_TEMPERATURE: "set_indoor_air_temperature_sensor",
    CONF_OUTDOOR_AIR_TEMPERATURE: "set_outdoor_air_temperature_sensor",
    CONF_INDOOR_FAN_TARGET_SPEED: "set_indoor_fan_target_speed_sensor",
    CONF_OUTDOOR_FAN_TARGET_SPEED: "set_outdoor_fan_target_speed_sensor",
    CONF_OUTDOOR_UNIT_POWER: "set_outdoor_unit_power_sensor",
    CONF_HORIZONTAL_VANE_ANGLE: "set_horizontal_vane_angle_sensor",
    CONF_VERTICAL_VANE_ANGLE: "set_vertical_vane_angle_sensor",
}
CONF_DISPLAY_CONTROL = "display_control"
CONF_POWER_FORMAT = "power_format"
CONF_FOLLOW_ME_CONTROL = "follow_me_control"
CONF_FOLLOW_ME_SENSOR = "follow_me_sensor"
CONF_FOLLOW_ME_INTERVAL = "follow_me_interval"
CONF_FOLLOW_ME_ACTIVE = "follow_me_active"
CONF_DISPLAY_STATE = "display_state"
CONF_PURIFIER = "purifier"
midea_ac_ns = cg.esphome_ns.namespace("midea").namespace("ac")
AirConditioner = midea_ac_ns.class_("AirConditioner", climate.Climate, cg.Component)
PurifierSwitch = midea_ac_ns.class_(
    "PurifierSwitch", switch.Switch, cg.Parented.template(AirConditioner)
)
Capabilities = midea_ac_ns.namespace("Constants")
DisplayControl = midea_ac_ns.enum("DisplayControl", is_class=True)
FollowMeControl = midea_ac_ns.enum("FollowMeControl", is_class=True)
PowerFormat = (
    cg.global_ns.namespace("dudanov")
    .namespace("midea")
    .namespace("ac")
    .enum("PowerFormat")
)
POWER_FORMATS = {
    "BCD": PowerFormat.POWER_FORMAT_BCD,
    "BINARY": PowerFormat.POWER_FORMAT_BINARY,
}


def templatize(value):
    if isinstance(value, cv.Schema):
        value = value.schema
    ret = {}
    for key, val in value.items():
        ret[key] = cv.templatable(val)
    return cv.Schema(ret)


ALLOWED_CLIMATE_MODES = {
    k: CLIMATE_MODES[k] for k in ("HEAT_COOL", "COOL", "HEAT", "DRY", "FAN_ONLY")
}

ALLOWED_CLIMATE_PRESETS = {k: CLIMATE_PRESETS[k] for k in ("ECO", "BOOST", "SLEEP")}

ALLOWED_CLIMATE_SWING_MODES = {
    k: CLIMATE_SWING_MODES[k] for k in ("BOTH", "VERTICAL", "HORIZONTAL")
}

CUSTOM_FAN_MODES = {
    "SILENT": Capabilities.SILENT,
    "TURBO": Capabilities.TURBO,
}

CUSTOM_PRESETS = {
    "FREEZE_PROTECTION": Capabilities.FREEZE_PROTECTION,
}

# How midea_ac.display_toggle reaches the appliance; see do_display_toggle() for the AUTO rules
DISPLAY_CONTROLS = DisplayControl.options(
    "UART", "AUTO", "IR", prefix="DISPLAY_CONTROL_"
)

# How midea_ac.follow_me reaches the appliance. AUTO: IR when a transmitter is configured, else UART
FOLLOW_ME_CONTROLS = FollowMeControl.options(
    "UART", "AUTO", "IR", prefix="FOLLOW_ME_CONTROL_"
)

validate_modes = cv.enum(ALLOWED_CLIMATE_MODES, upper=True)
validate_presets = cv.enum(ALLOWED_CLIMATE_PRESETS, upper=True)
validate_swing_modes = cv.enum(ALLOWED_CLIMATE_SWING_MODES, upper=True)
validate_custom_fan_modes = cv.enum(CUSTOM_FAN_MODES, upper=True)
validate_custom_presets = cv.enum(CUSTOM_PRESETS, upper=True)
validate_display_control = cv.enum(DISPLAY_CONTROLS, upper=True)
validate_follow_me_control = cv.enum(FOLLOW_ME_CONTROLS, upper=True)


def validate_display_control_with_transmitter(config: ConfigType) -> ConfigType:
    """`display_control: IR` needs a `remote_transmitter` to send through; UART and AUTO do not."""
    if config.get(CONF_DISPLAY_CONTROL) == "IR" and CONF_TRANSMITTER_ID not in config:
        raise cv.Invalid(
            f"'{CONF_DISPLAY_CONTROL}: IR' requires '{CONF_TRANSMITTER_ID}' to be set"
        )
    return config


def validate_follow_me_control_with_transmitter(config: ConfigType) -> ConfigType:
    """`follow_me_control: IR` needs a `remote_transmitter` to send through; UART and AUTO do not."""
    if config.get(CONF_FOLLOW_ME_CONTROL) == "IR" and CONF_TRANSMITTER_ID not in config:
        raise cv.Invalid(
            f"'{CONF_FOLLOW_ME_CONTROL}: IR' requires '{CONF_TRANSMITTER_ID}' to be set"
        )
    return config


CONFIG_SCHEMA = cv.All(
    climate.climate_schema(AirConditioner)
    .extend(
        {
            cv.Optional(CONF_PERIOD, default="1s"): cv.time_period,
            cv.Optional(CONF_TIMEOUT, default="2s"): cv.time_period,
            cv.Optional(CONF_NUM_ATTEMPTS, default=3): cv.int_range(min=1, max=5),
            cv.OnlyWith(CONF_TRANSMITTER_ID, "remote_transmitter"): cv.use_id(
                remote_transmitter.RemoteTransmitterComponent
            ),
            cv.Optional(CONF_BEEPER, default=False): cv.boolean,
            cv.Optional(CONF_AUTOCONF, default=True): cv.boolean,
            cv.Optional(CONF_DISPLAY_CONTROL, default="AUTO"): validate_display_control,
            cv.Optional(
                CONF_FOLLOW_ME_CONTROL, default="AUTO"
            ): validate_follow_me_control,
            # Room temperature source reported to the appliance over UART (Follow Me)
            cv.Optional(CONF_FOLLOW_ME_SENSOR): cv.use_id(sensor.Sensor),
            # The appliance drops Follow Me about 7 minutes after the last report
            cv.Optional(CONF_FOLLOW_ME_INTERVAL, default="60s"): cv.All(
                cv.positive_time_period_milliseconds,
                cv.Range(max=cv.TimePeriod(minutes=5)),
            ),
            cv.Optional(CONF_DISPLAY_STATE): binary_sensor.binary_sensor_schema(
                icon="mdi:television",
            ),
            cv.Optional(CONF_PURIFIER): switch.switch_schema(
                PurifierSwitch,
                icon="mdi:air-purifier",
            ),
            cv.Optional(CONF_FOLLOW_ME_ACTIVE): binary_sensor.binary_sensor_schema(
                icon="mdi:home-thermometer-outline"
            ),
            cv.Optional(CONF_POWER_FORMAT, default="BCD"): cv.enum(
                POWER_FORMATS, upper=True
            ),
            cv.Optional(CONF_SUPPORTED_MODES): cv.ensure_list(validate_modes),
            cv.Optional(CONF_SUPPORTED_SWING_MODES): cv.ensure_list(
                validate_swing_modes
            ),
            cv.Optional(CONF_SUPPORTED_PRESETS): cv.ensure_list(validate_presets),
            cv.Optional(CONF_CUSTOM_PRESETS): cv.ensure_list(validate_custom_presets),
            cv.Optional(CONF_CUSTOM_FAN_MODES): cv.ensure_list(
                validate_custom_fan_modes
            ),
            cv.Optional(CONF_OUTDOOR_TEMPERATURE): sensor.sensor_schema(
                unit_of_measurement=UNIT_CELSIUS,
                icon=ICON_THERMOMETER,
                accuracy_decimals=0,
                device_class=DEVICE_CLASS_TEMPERATURE,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_POWER_USAGE): sensor.sensor_schema(
                unit_of_measurement=UNIT_WATT,
                icon=ICON_POWER,
                accuracy_decimals=0,
                device_class=DEVICE_CLASS_POWER,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_HUMIDITY_SETPOINT): sensor.sensor_schema(
                unit_of_measurement=UNIT_PERCENT,
                icon=ICON_WATER_PERCENT,
                accuracy_decimals=0,
                device_class=DEVICE_CLASS_HUMIDITY,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_COMPRESSOR_FREQUENCY): sensor.sensor_schema(
                unit_of_measurement=UNIT_HERTZ,
                accuracy_decimals=0,
                device_class=DEVICE_CLASS_FREQUENCY,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_COMPRESSOR_TARGET_FREQUENCY): sensor.sensor_schema(
                unit_of_measurement=UNIT_HERTZ,
                accuracy_decimals=0,
                device_class=DEVICE_CLASS_FREQUENCY,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_SUPPLY_VOLTAGE): sensor.sensor_schema(
                unit_of_measurement=UNIT_VOLT,
                accuracy_decimals=0,
                device_class=DEVICE_CLASS_VOLTAGE,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_INDOOR_COIL_TEMPERATURE): sensor.sensor_schema(
                unit_of_measurement=UNIT_CELSIUS,
                icon=ICON_THERMOMETER,
                accuracy_decimals=1,
                device_class=DEVICE_CLASS_TEMPERATURE,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_OUTDOOR_COIL_TEMPERATURE): sensor.sensor_schema(
                unit_of_measurement=UNIT_CELSIUS,
                icon=ICON_THERMOMETER,
                accuracy_decimals=1,
                device_class=DEVICE_CLASS_TEMPERATURE,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_DISCHARGE_TEMPERATURE): sensor.sensor_schema(
                unit_of_measurement=UNIT_CELSIUS,
                icon=ICON_THERMOMETER,
                accuracy_decimals=0,
                device_class=DEVICE_CLASS_TEMPERATURE,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_INDOOR_FAN_SPEED): sensor.sensor_schema(
                unit_of_measurement=UNIT_REVOLUTIONS_PER_MINUTE,
                icon=ICON_FAN,
                accuracy_decimals=0,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_OUTDOOR_FAN_SPEED): sensor.sensor_schema(
                unit_of_measurement=UNIT_REVOLUTIONS_PER_MINUTE,
                icon=ICON_FAN,
                accuracy_decimals=0,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            # 0xC1 group 0x45 byte 10: 0 when not defrosting, nonzero (phase 1..3 on some units) when defrosting
            cv.Optional(CONF_DEFROST_PHASE): sensor.sensor_schema(
                icon="mdi:snowflake-melt",
                accuracy_decimals=0,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            # Run hours, 0xC1 group 0x40 (not answered by every unit)
            **{
                cv.Optional(key): sensor.sensor_schema(
                    unit_of_measurement=UNIT_HOUR,
                    accuracy_decimals=1,
                    device_class=DEVICE_CLASS_DURATION,
                    state_class=state_class,
                    entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
                )
                for key, state_class in (
                    (CONF_POWERED_HOURS, STATE_CLASS_TOTAL_INCREASING),
                    (CONF_COMPRESSOR_TOTAL_HOURS, STATE_CLASS_TOTAL_INCREASING),
                    (CONF_COMPRESSOR_RUN_HOURS, STATE_CLASS_MEASUREMENT),
                )
            },
            cv.Optional(CONF_COMPRESSOR_CURRENT): sensor.sensor_schema(
                unit_of_measurement=UNIT_AMPERE,
                accuracy_decimals=0,
                device_class=DEVICE_CLASS_CURRENT,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            **{
                cv.Optional(key): sensor.sensor_schema(
                    unit_of_measurement=UNIT_CELSIUS,
                    icon=ICON_THERMOMETER,
                    accuracy_decimals=1,
                    device_class=DEVICE_CLASS_TEMPERATURE,
                    state_class=STATE_CLASS_MEASUREMENT,
                )
                for key in (CONF_INDOOR_AIR_TEMPERATURE, CONF_OUTDOOR_AIR_TEMPERATURE)
            },
            **{
                cv.Optional(key): sensor.sensor_schema(
                    unit_of_measurement=UNIT_REVOLUTIONS_PER_MINUTE,
                    icon=ICON_FAN,
                    accuracy_decimals=0,
                    state_class=STATE_CLASS_MEASUREMENT,
                )
                for key in (CONF_INDOOR_FAN_TARGET_SPEED, CONF_OUTDOOR_FAN_TARGET_SPEED)
            },
            # 0xC1 group 0x47 (not answered by every unit)
            cv.Optional(CONF_OUTDOOR_UNIT_POWER): sensor.sensor_schema(
                unit_of_measurement=UNIT_WATT,
                icon=ICON_POWER,
                accuracy_decimals=0,
                device_class=DEVICE_CLASS_POWER,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            # Raw vane angles, 0xC1 group 0x4B (not answered by every unit)
            **{
                cv.Optional(key): sensor.sensor_schema(
                    icon="mdi:angle-acute",
                    accuracy_decimals=0,
                    state_class=STATE_CLASS_MEASUREMENT,
                )
                for key in (CONF_HORIZONTAL_VANE_ANGLE, CONF_VERTICAL_VANE_ANGLE)
            },
            cv.Optional(CONF_WATER_PUMP): binary_sensor.binary_sensor_schema(
                icon="mdi:pump",
                device_class=DEVICE_CLASS_RUNNING,
            ),
            # Status reply: 0 when no fault is reported
            cv.Optional(CONF_ERROR_CODE): sensor.sensor_schema(
                icon="mdi:alert-circle-outline",
                accuracy_decimals=0,
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
            ),
            cv.Optional(CONF_FILTER_FULL): binary_sensor.binary_sensor_schema(
                icon="mdi:air-filter",
                device_class=DEVICE_CLASS_PROBLEM,
            ),
        }
    )
    .extend(uart.UART_DEVICE_SCHEMA)
    .extend(cv.COMPONENT_SCHEMA),
    validate_display_control_with_transmitter,
    validate_follow_me_control_with_transmitter,
    cv.only_on(
        [
            PLATFORM_ESP32,
            PLATFORM_ESP8266,
        ]
    ),
)

MIDEA_ACTION_BASE_SCHEMA = cv.Schema(
    {
        cv.GenerateID(CONF_ID): cv.use_id(AirConditioner),
    }
)

# FollowMe action
MIDEA_FOLLOW_ME_SCHEMA = cv.Schema(
    {
        cv.Required(CONF_TEMPERATURE): cv.templatable(cv.temperature),
        cv.Optional(CONF_USE_FAHRENHEIT, default=False): cv.templatable(cv.boolean),
        cv.Optional(CONF_BEEPER, default=False): cv.templatable(cv.boolean),
    }
)


automation.register_apply_action(
    "midea_ac.follow_me",
    templatize(MIDEA_FOLLOW_ME_SCHEMA).extend(MIDEA_ACTION_BASE_SCHEMA),
    automation.ApplyCall(
        "do_follow_me({}, {}, {})",
        (
            (CONF_TEMPERATURE, cg.float_),
            (CONF_USE_FAHRENHEIT, cg.bool_),
            (CONF_BEEPER, cg.bool_),
        ),
    ),
)

# Fixed vane positions 1..5 (0xB0 property request; units with step-positioned vanes only)
MIDEA_VANE_SCHEMA = cv.Schema(
    {
        cv.Required(CONF_POSITION): cv.templatable(cv.int_range(min=1, max=5)),
    }
)

for _name, _horizontal in (
    ("midea_ac.vertical_vane_position", "false"),
    ("midea_ac.horizontal_vane_position", "true"),
):
    automation.register_apply_action(
        _name,
        templatize(MIDEA_VANE_SCHEMA).extend(MIDEA_ACTION_BASE_SCHEMA),
        automation.ApplyCall(
            f"do_vane_position({_horizontal}, {{}})", ((CONF_POSITION, cg.uint8),)
        ),
    )

for _name, _call in (
    ("midea_ac.display_toggle", "do_display_toggle()"),
    ("midea_ac.swing_step", "do_swing_step()"),
    ("midea_ac.beeper_on", "do_beeper_on()"),
    ("midea_ac.beeper_off", "do_beeper_off()"),
    ("midea_ac.power_on", "do_power_on()"),
    ("midea_ac.power_off", "do_power_off()"),
    ("midea_ac.power_toggle", "do_power_toggle()"),
):
    automation.register_apply_action(
        _name, MIDEA_ACTION_BASE_SCHEMA, automation.ApplyCall(_call)
    )


FINAL_VALIDATE_SCHEMA = uart.final_validate_device_schema(
    "midea", baud_rate=9600, require_rx=True, require_tx=True
)


async def to_code(config):
    var = await climate.new_climate(config)
    await cg.register_component(var, config)
    await uart.register_uart_device(var, config)
    cg.add(var.set_period(config[CONF_PERIOD].total_milliseconds))
    cg.add(var.set_response_timeout(config[CONF_TIMEOUT].total_milliseconds))
    cg.add(var.set_request_attempts(config[CONF_NUM_ATTEMPTS]))
    if CONF_TRANSMITTER_ID in config:
        remote_base.request_protocol("midea")  # ir_transmitter.h uses it from C++
        cg.add_define("USE_REMOTE_TRANSMITTER")
        await cg.add_variable(var.set_transmitter, config[CONF_TRANSMITTER_ID])
    cg.add(var.set_beeper_feedback(config[CONF_BEEPER]))
    cg.add(var.set_autoconf(config[CONF_AUTOCONF]))
    cg.add(var.set_display_control(config[CONF_DISPLAY_CONTROL]))
    cg.add(var.set_follow_me_control(config[CONF_FOLLOW_ME_CONTROL]))
    if CONF_FOLLOW_ME_SENSOR in config:
        follow_me_sensor = await cg.get_variable(config[CONF_FOLLOW_ME_SENSOR])
        cg.add(var.set_follow_me_sensor(follow_me_sensor))
        cg.add(var.set_follow_me_interval(config[CONF_FOLLOW_ME_INTERVAL]))
    if CONF_DISPLAY_STATE in config:
        display_state = await binary_sensor.new_binary_sensor(
            config[CONF_DISPLAY_STATE]
        )
        cg.add(var.set_display_state_binary_sensor(display_state))
    if CONF_PURIFIER in config:
        purifier = await switch.new_switch(config[CONF_PURIFIER])
        await cg.register_parented(purifier, var)
        cg.add(var.set_purifier_switch(purifier))
    if CONF_FOLLOW_ME_ACTIVE in config:
        follow_me_active = await binary_sensor.new_binary_sensor(
            config[CONF_FOLLOW_ME_ACTIVE]
        )
        cg.add(var.set_follow_me_active_binary_sensor(follow_me_active))
    cg.add(var.set_power_format(config[CONF_POWER_FORMAT]))
    cg.add_optional(var.set_supported_modes, config.get(CONF_SUPPORTED_MODES))
    if CONF_SUPPORTED_SWING_MODES in config:
        cg.add(var.set_supported_swing_modes(config[CONF_SUPPORTED_SWING_MODES]))
    cg.add_optional(var.set_supported_presets, config.get(CONF_SUPPORTED_PRESETS))
    climate.set_custom_presets(var, config.get(CONF_CUSTOM_PRESETS, []))
    climate.set_custom_fan_modes(var, config.get(CONF_CUSTOM_FAN_MODES, []))
    sensors = sensor.sub_sensors(config)
    await sensors(CONF_OUTDOOR_TEMPERATURE, var.set_outdoor_temperature_sensor)
    await sensors(CONF_POWER_USAGE, var.set_power_sensor)
    await sensors(CONF_HUMIDITY_SETPOINT, var.set_humidity_setpoint_sensor)
    await sensors(CONF_ERROR_CODE, var.set_error_code_sensor)
    for key, setter in TELEMETRY_SENSORS.items():
        await sensors(key, getattr(var, setter))
    if (water_pump := config.get(CONF_WATER_PUMP)) is not None:
        cg.add(
            var.set_water_pump_binary_sensor(
                await binary_sensor.new_binary_sensor(water_pump)
            )
        )
    if (filter_full := config.get(CONF_FILTER_FULL)) is not None:
        cg.add(
            var.set_filter_full_binary_sensor(
                await binary_sensor.new_binary_sensor(filter_full)
            )
        )
    if CONF_WATER_PUMP in config or any(key in config for key in TELEMETRY_SENSORS):
        cg.add(var.set_telemetry_enabled(True))
    # MideaUART uses the Arduino WiFi API for the network-notify frame
    # (WiFi auto-enables Network via dependency mapping). On ESP-IDF the
    # library talks to esp_wifi directly, so no library entry is needed.
    if CORE.is_esp32 and CORE.using_arduino:
        cg.add_library("WiFi", None)
    # Using the repository until a release containing ESP-IDF support is published
    cg.add_library(
        name="MideaUART",
        version=None,
        repository="https://github.com/gcormier/MideaUART.git#26ee325fc144a3bf70adbb17f0e63975ae956abd",
    )
