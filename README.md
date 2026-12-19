# Contact Chime

A Home Assistant automation blueprint that plays a built-in Alexa sound when
selected contact sensors open or close.

## Requirements

- Home Assistant `2025.6.0` or newer.
- The [Alexa Devices integration](https://www.home-assistant.io/integrations/alexa_devices/).
- An Echo device configured in Alexa Devices.

Sounds are played using `alexa_devices.send_sound`. Playback uses Amazon's
cloud service, so a short delay is expected. Only Alexa's sound library is
available; custom audio files are not supported.

## Installation

### Import into Home Assistant

Import the blueprint from this repository:

[![Import Blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fricfio%2Fha-blueprint-contact-chime%2Fmain%2Fblueprints%2Fautomation%2Fcontact-chime.yaml)

Alternatively:

1. Open **Settings → Automations & scenes → Blueprints**.
2. Select **Import Blueprint**.
3. Paste this URL:

   ```text
   https://raw.githubusercontent.com/ricfio/ha-blueprint-contact-chime/main/blueprints/automation/contact-chime.yaml
   ```

4. Confirm the import, then create an automation from **Contact Chime**.

### Install manually

Copy `contact-chime.yaml` to:

```text
config/blueprints/automation/<your_namespace>/contact-chime.yaml
```

Reload automations or restart Home Assistant if the blueprint does not appear.

## Configuration

Create one automation per Echo device and select the contact sensors for the
room or area served by that speaker.

| Input | Default | Description |
| --- | --- | --- |
| Contact sensors | None | One or more `binary_sensor` entities with the `door`, `window`, `garage_door`, or `opening` device class. |
| Echo device | Required | The Alexa Devices device that plays the sound. |
| Opening sound | No sound | Sound played when a sensor changes from closed (`off`) to open (`on`). |
| Closing sound | Doorbell chime 1 | Sound played when a sensor changes from open (`on`) to closed (`off`). |
| Playback conditions | None | Optional Home Assistant conditions; every condition must be true for a sound to play. |

Choose a sound from the list or enter another Alexa sound ID. The opening
sound is disabled by default; set it to **No sound** to suppress opening
sounds. Closing sounds are enabled by default.

## Runtime behavior

- A sensor changing from `off` to `on` selects the opening sound.
- A sensor changing from `on` to `off` selects the closing sound.
- Changes to `unknown` or `unavailable` do not match either trigger.
- Transitions that happen while Home Assistant is stopped are not replayed
  after startup. The blueprint reacts to state changes, not to sensors that
  are already open or closed when Home Assistant starts or the automation is
  reloaded.
- Playback conditions gate both opening and closing sounds. All configured
  conditions must be true; leave the list empty to always allow playback. Use
  an `or` condition when any one of several alternatives should allow playback.
- The automation uses queued mode with a maximum of 10 runs. Events are
  handled in order; excess events are silently discarded when the queue is
  full.

## Troubleshooting

- Confirm that the selected entities are binary sensors with a supported
  device class and that they report `off` when closed and `on` when open.
- Confirm that the Echo device is available in the Alexa Devices integration.
- Check that the selected sound ID is supported by Alexa.
- Check the automation trace and Home Assistant logs for action or integration
  errors.
- Remember that playback is cloud-based and may not start immediately after a
  contact changes state.

## Validation

Install the test dependency and run the static checks:

```bash
python3 -m pip install -r requirements-test.txt
python3 -m unittest discover -s tests -v
```

## Local deployment helper

The optional `scripts/deploy-ha.sh` helper copies this blueprint to a local
Home Assistant configuration directory. Copy
`scripts/deploy-ha.env.example` to `scripts/deploy-ha.env`, set the source and
target paths, then run `scripts/deploy-ha.sh` (add `--dry-run` to preview).
The helper uses `scripts/deploy-ha.env` by default; pass `--env FILE` to use a
different configuration. The local configuration file is ignored by Git.

## License

Released under the [MIT License](LICENSE).
