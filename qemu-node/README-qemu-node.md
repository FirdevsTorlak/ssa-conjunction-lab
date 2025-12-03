# QEMU / Sensor Node Concept

This directory contains a small example of how a remote embedded sensor node
could interact with the SSA Conjunction Lab API.

The idea is that an ARM Linux system (e.g. emulated with QEMU) runs the
`sensor-agent.py` script as a systemd service. The agent periodically sends
synthetic measurements to the API endpoint `POST /measurements`.

## Files

- `sensor-agent.py`  
  Tiny Python script that sends JSON payloads with a `source_id`, timestamp
  and a simple measurement object (e.g. azimuth/elevation/SNR).

- `sensor-agent.service`  
  Example systemd unit file that runs the agent on boot and restarts it if
  it crashes. The `SSA_API_URL` environment variable points to the API.

## Example QEMU Command (Conceptual)

```bash
qemu-system-arm \
  -M virt \
  -cpu cortex-a15 \
  -m 512M \
  -kernel zImage \
  -append "console=ttyAMA0 root=/dev/vda rw" \
  -drive if=none,file=rootfs.img,format=raw,id=hd \
  -device virtio-blk-device,drive=hd \
  -netdev user,id=net0,hostfwd=tcp::2222-:22 \
  -device virtio-net-device,netdev=net0
```

Inside the guest you could place the sensor agent under `/opt/ssa-sensor/`
and enable the systemd unit:

```bash
sudo cp sensor-agent.py /opt/ssa-sensor/sensor-agent.py
sudo cp sensor-agent.service /etc/systemd/system/ssa-sensor.service
sudo systemctl daemon-reload
sudo systemctl enable --now ssa-sensor.service
```

The agent then periodically sends measurements to the host API, which can
be exposed on `10.0.2.2:8000` in a typical QEMU user-networking setup.

This is intentionally a conceptual example for a portfolio project, not a
complete QEMU image build recipe.
