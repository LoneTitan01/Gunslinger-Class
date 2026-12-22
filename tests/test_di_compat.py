from pathlib import Path
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET

from validate_stats import StatEntry, read_stats

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'GunslingerClass'
MODULE = 'GunslingerClass_DiscordantInstrumentsCompat'
PASSIVES = SOURCE / 'Public' / MODULE / 'Stats' / 'Generated' / 'Data' / 'Passive.txt'
HELPERS = SOURCE / 'Mods' / MODULE / 'Scripts' / 'thoth' / 'helpers' / 'GunslingerDICompatConditions.khn'
META = SOURCE / 'Mods' / MODULE / 'meta.lsx'
MAIN_PASSIVES = SOURCE / 'Public' / 'GunslingerClass' / 'Stats' / 'Generated' / 'Data' / 'GunslingerPassives.txt'
LOCALIZATION = SOURCE / 'Localization' / 'English' / 'GunslingerClass.xml'
DI = ROOT / 'examples' / 'JWL Discordant Instruments'
DI_PASSIVES = DI / 'Public' / 'JWL_DiscordantInstruments' / 'Stats' / 'Generated' / 'Data' / 'Passive.txt'
DI_LOCALIZATION = DI / 'Localization' / 'English' / 'JWL_DiscordantInstruments.xml'

RANGER_LEVEL = re.compile(r"ClassLevelHigherOrEqualThan\((\d+),\s*'Ranger'\)")
MAIN_HAND_ATTACK = "SpellId('Projectile_MainHandAttack')"
EXTRA_PROJECTILE = 'GunslingerExtraProjectileAttack()'


def read_source_stats(path: Path) -> dict[str, StatEntry]:
    """JWL Discordant Instruments repeats some entries; as in the game, the last declaration wins."""
    entries: dict[str, StatEntry] = {}
    blocks = re.split(r'(?m)^(?=new entry ")', path.read_text(encoding='utf-8-sig'))
    with tempfile.TemporaryDirectory() as directory:
        for block in blocks:
            if block.startswith('new entry'):
                single = Path(directory) / 'entry.txt'
                single.write_text(block, encoding='utf-8')
                entries.update(read_stats((single,)))
    return entries


def helper_spells() -> set[str]:
    body = HELPERS.read_text(encoding='utf-8').split('function GunslingerExtraProjectileAttack()', 1)[1]
    return set(re.findall(r"SpellId\('([^']+)'\)", body.split('end', 1)[0]))


class DiscordantInstrumentsCompatibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.overrides = read_stats((PASSIVES,))

    def test_no_ranger_only_level_checks_remain(self) -> None:
        for name, entry in self.overrides.items():
            with self.subTest(name=name):
                self.assertIsNone(RANGER_LEVEL.search(''.join(entry.fields.values())))

    def test_extra_projectile_covers_every_main_hand_firearm_attack(self) -> None:
        overrides = set(re.findall(
            r'AttackSpellOverride\(([^,]+),Projectile_MainHandAttack\)', MAIN_PASSIVES.read_text(encoding='utf-8')))
        self.assertEqual(len(overrides), 3)
        self.assertEqual(helper_spells(), overrides | {'Projectile_MainHandAttack'})

    def test_description_handles_are_localized(self) -> None:
        handles = {c.get('contentuid') for c in ET.parse(LOCALIZATION).getroot()}
        own = {e.fields['Description'].split(';')[0] for e in self.overrides.values()}
        self.assertEqual(own - handles, set())

    def test_module_requires_gunslinger_and_discordant_instruments(self) -> None:
        dependencies = {
            node.find('attribute[@id="UUID"]').get('value')
            for node in ET.parse(META).getroot().iterfind('.//node[@id="Dependencies"]/children/node')
        }
        self.assertEqual(dependencies, {
            '27bc37d3-66c2-436d-8d69-f7407a1e676e',  # GunslingerClass
            'a0fc73a0-26ae-4e73-962c-ab850cb9625e',  # JWL_DiscordantInstruments
        })


@unittest.skipUnless(DI_PASSIVES.is_file(), 'JWL Discordant Instruments source not extracted to examples/')
class DiscordantInstrumentsSourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.source = read_source_stats(DI_PASSIVES)
        cls.overrides = read_stats((PASSIVES,))

    def test_overrides_every_ranger_level_and_main_hand_variant_passive(self) -> None:
        # JWL_Passive_Quiver (range-only variant) is declared but granted by no item, so it is left alone.
        expected = {
            name for name, entry in self.source.items()
            if RANGER_LEVEL.search(''.join(entry.fields.values())) or (MAIN_HAND_ATTACK in entry.fields.get('Boosts', '') and 'ModifyNumberOfTargets' in entry.fields['Boosts'])
        }
        self.assertEqual(set(self.overrides), expected)

    def test_overrides_change_only_the_level_and_spell_checks(self) -> None:
        for name, override in self.overrides.items():
            with self.subTest(name=name):
                original = self.source[name]
                self.assertEqual((override.kind, override.parent), (original.kind, original.parent))
                self.assertEqual(set(override.fields), set(original.fields))
                for key, value in original.fields.items():
                    if key == 'Description':
                        continue
                    value = RANGER_LEVEL.sub(r'GunslingerRangerLevelAtLeast(\1)', value)
                    value = value.replace(MAIN_HAND_ATTACK, EXTRA_PROJECTILE)
                    self.assertEqual(override.fields[key], value, key)

    def test_rewritten_descriptions_keep_source_parameters(self) -> None:
        source_text = {c.get('contentuid'): c.text for c in ET.parse(DI_LOCALIZATION).getroot()}
        own_text = {c.get('contentuid'): c.text for c in ET.parse(LOCALIZATION).getroot()}
        for name, override in self.overrides.items():
            with self.subTest(name=name):
                text = own_text[override.fields['Description'].split(';')[0]]
                params = re.findall(r'\[\d\]', text)
                original = source_text[self.source[name].fields['Description'].split(';')[0]]
                self.assertEqual(params, re.findall(r'\[\d\]', original))
                if 'CharacterWeaponDamage' in override.fields['Boosts']:
                    self.assertIn('damage rolls', text)


if __name__ == '__main__':
    unittest.main()
