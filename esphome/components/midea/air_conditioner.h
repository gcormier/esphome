#pragma once

#if (defined(USE_ARDUINO) && !defined(USE_RP2) && !defined(USE_LIBRETINY)) || defined(USE_ESP_IDF)

// MideaUART
#include <Appliance/AirConditioner/AirConditioner.h>

#include "appliance_base.h"
#include "esphome/components/sensor/sensor.h"
#include "esphome/components/binary_sensor/binary_sensor.h"
#include "esphome/components/switch/switch.h"

namespace esphome::midea::ac {

using sensor::Sensor;
using climate::ClimateCall;
using climate::ClimatePreset;
using climate::ClimateTraits;
using climate::ClimateMode;
using climate::ClimateSwingMode;
using climate::ClimateFanMode;
using climate::ClimateModeMask;
using climate::ClimateSwingModeMask;
using climate::ClimatePresetMask;

// How the display toggle reaches the appliance; the AUTO rules are in do_display_toggle()
enum class DisplayControl : uint8_t {
  DISPLAY_CONTROL_UART,  // always the UART request
  DISPLAY_CONTROL_AUTO,  // UART when the appliance reports it or no transmitter is built in, else IR
  DISPLAY_CONTROL_IR,    // always the IR remote, needs a transmitter
};

// How midea_ac.follow_me reaches the appliance
enum class FollowMeControl : uint8_t {
  FOLLOW_ME_CONTROL_UART,  // always the UART report
  FOLLOW_ME_CONTROL_AUTO,  // IR when a transmitter is built in, else UART
  FOLLOW_ME_CONTROL_IR,    // always the IR remote, needs a transmitter
};

class AirConditioner final : public ApplianceBase<dudanov::midea::ac::AirConditioner>, public climate::Climate {
  SUB_SENSOR(outdoor_temperature)
  SUB_SENSOR(humidity_setpoint)
  SUB_SENSOR(power)
  SUB_SENSOR(compressor_frequency)
  SUB_SENSOR(compressor_target_frequency)
  SUB_SENSOR(supply_voltage)
  SUB_SENSOR(indoor_coil_temperature)
  SUB_SENSOR(outdoor_coil_temperature)
  SUB_SENSOR(discharge_temperature)
  SUB_SENSOR(indoor_fan_speed)
  SUB_SENSOR(outdoor_fan_speed)
  SUB_SENSOR(defrost_phase)
  SUB_SENSOR(powered_hours)
  SUB_SENSOR(compressor_total_hours)
  SUB_SENSOR(compressor_run_hours)
  SUB_SENSOR(compressor_current)
  SUB_SENSOR(indoor_air_temperature)
  SUB_SENSOR(outdoor_air_temperature)
  SUB_SENSOR(indoor_fan_target_speed)
  SUB_SENSOR(outdoor_fan_target_speed)
  SUB_SENSOR(outdoor_unit_power)
  SUB_SENSOR(horizontal_vane_angle)
  SUB_SENSOR(vertical_vane_angle)
  SUB_SENSOR(error_code)
  SUB_BINARY_SENSOR(water_pump)
  SUB_BINARY_SENSOR(filter_full)
  SUB_BINARY_SENSOR(follow_me_active)
  SUB_BINARY_SENSOR(display_state)
  SUB_SWITCH(purifier)

 public:
  void dump_config() override;
  void set_display_control(DisplayControl control) { this->display_control_ = control; }
  // How the unit encodes the power usage value: BCD (default) or plain binary
  void set_power_format(dudanov::midea::ac::PowerFormat format) { this->base_.setPowerFormat(format); }
  // Query run data (0xC1 groups) every 30 s; set by codegen when a run data sensor is configured
  void set_telemetry_enabled(bool enabled) { this->base_.setTelemetryEnabled(enabled); }
  void on_status_change() override;
  void setup() override;
  void set_follow_me_control(FollowMeControl control) { this->follow_me_control_ = control; }
  // Reports this sensor's value (°C) to the appliance over UART on change and every interval
  void set_follow_me_sensor(Sensor *sensor) { this->follow_me_sensor_ = sensor; }
  void set_follow_me_interval(uint32_t ms) { this->follow_me_interval_ = ms; }

  /* ############### */
  /* ### ACTIONS ### */
  /* ############### */

  void do_follow_me(float temperature, bool use_fahrenheit, bool beeper = false);
  void do_display_toggle();
  void do_swing_step();
  // Fixed vane position 1..5 on the vertical or horizontal axis (0xB0 request)
  void do_vane_position(bool horizontal, uint8_t position);
  void do_purifier(bool state) { this->base_.setPurifier(state); }
  void do_beeper_on() { this->set_beeper_feedback(true); }
  void do_beeper_off() { this->set_beeper_feedback(false); }
  void do_power_on() { this->base_.setPowerState(true); }
  void do_power_off() { this->base_.setPowerState(false); }
  void do_power_toggle() { this->base_.setPowerState(this->mode == ClimateMode::CLIMATE_MODE_OFF); }
  void set_supported_modes(ClimateModeMask modes) { this->supported_modes_ = modes; }
  void set_supported_swing_modes(ClimateSwingModeMask modes) { this->supported_swing_modes_ = modes; }
  void set_supported_presets(ClimatePresetMask presets) { this->supported_presets_ = presets; }

 protected:
  void control(const ClimateCall &call) override;
  ClimateTraits traits() override;
  ClimateModeMask supported_modes_{};
  ClimateSwingModeMask supported_swing_modes_{};
  ClimatePresetMask supported_presets_{};
  bool frost_protection_set_{false};
  // Fallback state of the last status update, so the fallback is logged once per transition
  bool preset_fallback_logged_{false};
  const char *fan_fallback_logged_{nullptr};
  DisplayControl display_control_{DisplayControl::DISPLAY_CONTROL_AUTO};
  FollowMeControl follow_me_control_{FollowMeControl::FOLLOW_ME_CONTROL_AUTO};
  Sensor *follow_me_sensor_{nullptr};
  uint32_t follow_me_interval_{60000};
  // Last value sent from follow_me_sensor_, as the 0.5 °C step the appliance receives
  float follow_me_last_{NAN};
  void report_follow_me_sensor_(bool force);
  bool use_follow_me_ir_() const;
};

// Air purifier (ionizer) switch. State follows the unit's status reply.
class PurifierSwitch : public switch_::Switch, public Parented<AirConditioner> {
 protected:
  void write_state(bool state) override { this->parent_->do_purifier(state); }
};

}  // namespace esphome::midea::ac

#endif  // USE_ARDUINO || USE_ESP_IDF
