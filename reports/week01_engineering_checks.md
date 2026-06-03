# Week 1 Engineering Checks

- Rows: 10080
- Time range: 2026-06-01 00:00:00 to 2026-06-07 23:59:00
- Mode counts: {'discharge': 3360, 'storage': 3360, 'charge': 2520, 'standby': 840}
- Cavern pressure range: 7.2008 to 7.5875 MPa
- Average charge pressure change per charge window: 0.2888 MPa
- Average discharge pressure change per discharge-day group: -0.2725 MPa
- Average compressor power during charge: 279.39 MW
- Average generation power during discharge: 201.49 MW
- Average mass flow in standby/storage: 0.259 kg/s
- Round-trip efficiency range: 0.6583 to 0.6784

## Interpretation

- Charging windows increase cavern pressure and thermal storage temperature.
- Discharging windows decrease cavern pressure and consume stored thermal energy.
- Compressor power is only positive in charging mode.
- Generation power is only positive in discharging mode.
- Standby/storage mass flow stays near zero, matching the no-throughput assumption.
