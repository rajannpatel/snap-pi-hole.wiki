Customize the gravity update schedule when the default weekly timer does not fit the deployment maintenance window.

Run commands in this guide from the Pi-hole host.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Create a timer override](#create-a-timer-override)**<br><sub>Replace the packaged snap timer schedule</sub><br>
- **[Reload the timer](#reload-the-timer)**<br><sub>Apply the systemd override</sub><br>
- **[Verify the schedule](#verify-the-schedule)**<br><sub>Check the active gravity timer</sub><br>

</details>

---

<a name="create-a-timer-override"></a>

## Create a timer override

Create a `systemd` drop-in for the generated snap timer unit:

```bash
sudo mkdir -p /etc/systemd/system/snap.pihole-by-rajannpatel.gravity-sync.timer.d
printf '[Timer]\nOnCalendar=\nOnCalendar=Mon *-*-* 02:00:00\nRandomizedDelaySec=0\n' | \
  sudo tee /etc/systemd/system/snap.pihole-by-rajannpatel.gravity-sync.timer.d/override.conf
```

The empty `OnCalendar=` entry clears the packaged timer before the replacement schedule is added.

---

<a name="reload-the-timer"></a>

## Reload the timer

Reload `systemd` and restart the timer:

```bash
sudo systemctl daemon-reload
sudo systemctl restart snap.pihole-by-rajannpatel.gravity-sync.timer
```

---

<a name="verify-the-schedule"></a>

## Verify the schedule

Check the active timer:

```bash
systemctl list-timers 'snap.pihole-by-rajannpatel.gravity-sync.timer'
```
