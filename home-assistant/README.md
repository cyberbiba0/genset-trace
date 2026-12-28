# Estimated generator power in Home Assistant

This optional, read-only template blueprint creates a power sensor in watts. It runs entirely in Home Assistant and uses no extra Python package, account or inverter connection. It does not store energy totals or control equipment.

1. Check that you have **four distinct power sensors** measuring load, solar, battery and grid at the same boundary. Use W or kW for each. A channel combining generator output with solar production makes this approach unsuitable.
2. Copy `generator_power.yaml` into `config/blueprints/template/genset_trace/`. Copy the list item from [example.yaml](example.yaml) into the `template` section of your configuration, or use the full example if you have no template section yet.
3. Substitute your four entity IDs. Enable `charging_positive` if charging produces a positive battery reading. Enable `export_positive` if grid export produces a positive grid reading. Set `cutoff_w` high enough to exclude normal measurement noise. Keep `correction` at 1 until you have independent measurements.
4. Check your configuration, reload Template entities and compare the new sensor to a period when you know the generator was running and one when it was off.

**Example.** A load of 4 kW, solar power of 1 kW, battery charging at 3 kW and zero grid power imply 6 kW from an unmetered source. With default signs the battery sensor should read −3 kW.

The template marks the sensor unavailable for nonnumeric values, invalid units and duplicate source IDs. An old numeric value can still appear valid. Staggered updates can produce brief spikes. Review sustained readings and check sensor timestamps before drawing conclusions. Use the Python tool for historical analysis with gap handling.

The blueprint was checked with simulated Home Assistant functions. Testing in a live installation is still needed. See [Home Assistant’s template blueprint instructions](https://www.home-assistant.io/integrations/template/#using-blueprints).
