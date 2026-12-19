import re
import unittest
from pathlib import Path

import yaml


BLUEPRINT = (
    Path(__file__).parents[1]
    / "blueprints/automation/contact-chime.yaml"
)


class BlueprintTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        class Loader(yaml.SafeLoader):
            pass

        Loader.add_constructor(
            "!input",
            lambda loader, node: loader.construct_scalar(node),
        )
        cls.source = BLUEPRINT.read_text(encoding="utf-8")
        cls.document = yaml.load(cls.source, Loader=Loader)

    def test_blueprint_structure_and_input_references(self):
        blueprint = self.document["blueprint"]

        self.assertEqual(blueprint["domain"], "automation")
        self.assertEqual(blueprint["homeassistant"]["min_version"], "2025.6.0")
        self.assertIn("triggers", self.document)
        self.assertIn("actions", self.document)

        declared_inputs = {
            input_name
            for section in blueprint["input"].values()
            for input_name in section.get("input", {})
        }
        referenced_inputs = set(
            re.findall(r"!input\s+([A-Za-z0-9_]+)", self.source)
        )
        self.assertEqual(
            referenced_inputs,
            declared_inputs,
        )
        self.assertEqual(
            declared_inputs,
            {
                "contact_sensors",
                "alexa_device",
                "playback_conditions",
                "open_sound",
                "close_sound",
            },
        )
        self.assertEqual(
            list(blueprint["input"]["playback"]["input"])[0],
            "playback_conditions",
        )

    def test_triggers_match_open_and_close_transitions(self):
        transitions = {
            trigger["id"]: (trigger["from"], trigger["to"])
            for trigger in self.document["triggers"]
        }

        self.assertEqual(
            transitions,
            {"opened": ("off", "on"), "closed": ("on", "off")},
        )
        self.assertTrue(
            all(
                trigger["entity_id"] == "contact_sensors"
                for trigger in self.document["triggers"]
            )
        )

    def test_sound_action_targets_selected_echo_and_skips_disabled_sound(self):
        sound_selection = self.document["actions"][0]["variables"]["sound"]
        play_sound = self.document["actions"][1]

        self.assertIn("trigger.id == 'opened'", sound_selection)
        self.assertIn(
            "sound not in ['', 'none']",
            play_sound["if"][0]["value_template"],
        )
        self.assertEqual(
            play_sound["then"][0]["action"],
            "alexa_devices.send_sound",
        )
        self.assertEqual(
            play_sound["then"][0]["data"],
            {"device_id": "alexa_device", "sound": "{{ sound }}"},
        )

    def test_default_sound_choices_are_consistent(self):
        inputs = self.document["blueprint"]["input"]
        sounds = inputs["playback"]["input"]

        self.assertEqual(sounds["open_sound"]["default"], "none")
        self.assertEqual(
            sounds["close_sound"]["default"],
            "amzn_sfx_doorbell_chime_01",
        )
        self.assertEqual(
            sounds["open_sound"]["selector"]["select"]["options"],
            sounds["close_sound"]["selector"]["select"]["options"],
        )

    def test_scifi_shields_sound_uses_alexa_devices_sound_id(self):
        sound_options = self.document["blueprint"]["input"]["playback"]["input"][
            "open_sound"
        ]["selector"]["select"]["options"]

        self.assertIn(
            {
                "label": "Sci-fi: Shields up",
                "value": "amzn_sfx_scifi_sheilds_up_01",
            },
            sound_options,
        )

    def test_concurrency_and_playback_conditions_are_explicit(self):
        self.assertEqual(self.document["mode"], "queued")
        self.assertEqual(self.document["max"], 10)
        self.assertEqual(self.document["max_exceeded"], "silent")
        self.assertEqual(
            self.document["conditions"],
            "playback_conditions",
        )


if __name__ == "__main__":
    unittest.main()
