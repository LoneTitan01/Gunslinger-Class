from pathlib import Path
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET

from generate_jwl_compat import load_tiers as load_jwl_tiers, records
from generate_jwlec_compat import JWLEC, JWLEC_WEAPONS, LOCALIZATION, MODULE, PUBLIC, load_tiers, render
from generate_mod_weapon_compat import ATE, EO, MAIN, VANILLA_WEAPONS, parse_weapons, resolve

ROOT = Path(__file__).resolve().parents[1]


class JwlEncountersCompatibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tiers = load_tiers()
        cls.weapons = parse_weapons((PUBLIC / 'Stats' / 'Generated' / 'Data' / 'Weapon.txt',))
        cls.entries = parse_weapons((
            *VANILLA_WEAPONS, ATE.weapon_file, EO.weapon_file, JWLEC_WEAPONS,
            *(public / 'Stats' / 'Generated' / 'Data' / 'Weapon.txt'
              for public in (MAIN, ATE.public, EO.public, PUBLIC)),
        ))

    def test_generated_resources_are_current_and_deterministic(self) -> None:
        first = render()
        self.assertEqual(first, render())
        for path, content in first.items():
            with self.subTest(path=path):
                self.assertEqual(path.read_text(encoding='utf-8'), content)

    def test_every_upgrade_result_can_become_a_firearm(self) -> None:
        self.assertEqual({tier.source for tier in self.tiers}, set(parse_weapons((JWLEC_WEAPONS,))))
        self.assertEqual({tier.name for tier in self.tiers}, set(self.weapons))
        # Upgrades of exact vanilla copies produce JWL's own tiers, which the JWL add-on converts.
        supported = {tier.source for tier in self.tiers} | {tier.source for tier in load_jwl_tiers()}
        results = {r['Result 1'] for r in records(JWLEC / 'ItemCombos.txt', 'ItemCombinationResult').values()}
        self.assertEqual(results - supported, set())
        self.assertEqual(len(results), 46)

    def test_tiers_follow_source_rarity_and_enchantment_on_the_existing_firearm(self) -> None:
        for tier in self.tiers:
            with self.subTest(source=tier.source):
                source = resolve(tier.source, self.entries)
                weapon = resolve(tier.name, self.entries)
                parent = resolve(tier.parent, self.entries)
                self.assertEqual(weapon['Rarity'], source['Rarity'])
                enchantment = lambda fields: re.findall(r'WeaponEnchantment\((\d+)\)', fields['DefaultBoosts'])
                self.assertEqual(enchantment(weapon), enchantment(source))
                changed = {key for key in weapon if weapon[key] != parent.get(key)}
                self.assertLessEqual(
                    changed, {'RootTemplate', 'Rarity', 'DefaultBoosts', 'Description', 'ValueOverride'},
                )
                strip = lambda fields: re.sub(r'WeaponEnchantment\(\d+\);?', '', fields['DefaultBoosts'])
                self.assertEqual(strip(weapon), strip(parent))
                self.assertTrue(tier.name.startswith(f'WPN_GSL_{tier.kind}_'))

    def test_round_trip_returns_the_exact_tier(self) -> None:
        combos = PUBLIC / 'Stats' / 'Generated' / 'ItemCombos.txt'
        recipes, results = records(combos, 'ItemCombination'), records(combos, 'ItemCombinationResult')
        self.assertEqual((len(recipes), len(results)), (72, 72))
        for tier in self.tiers:
            suffix = tier.name.removeprefix('WPN_GSL_')
            assembly = recipes['GSL_Assembly_' + suffix]
            self.assertEqual(assembly['Object 2'], tier.source)
            self.assertEqual(assembly['Object 3'], f'WPN_GSL_{tier.kind}')
            self.assertEqual(results[f'GSL_Assembly_{suffix}_1']['Result 1'], tier.name)
            returned = results[f'GSL_Disassembly_{suffix}_1']
            self.assertEqual((returned['Result 1'], returned['Result 2']), (assembly['Object 3'], tier.source))

    def test_descriptions_do_not_name_a_stale_enchantment(self) -> None:
        texts = {
            node.get('contentuid'): node.text for node in ET.parse(LOCALIZATION).findall('.//content')
        }
        for tier in self.tiers:
            with self.subTest(firearm=tier.name):
                text = texts[resolve(tier.name, self.entries)['Description'].split(';')[0]]
                for number in re.findall(r'\+(\d+) (?:magical )?(?:flintlock|musket|blunderbuss)', text, re.I):
                    self.assertEqual(number, tier.enchantment)

    def test_module_loads_after_every_module_it_builds_on(self) -> None:
        meta = ET.parse(ROOT / 'GunslingerClass' / 'Mods' / MODULE / 'meta.lsx')
        self.assertEqual(
            [node.get('value') for node in meta.findall(
                ".//node[@id='Dependencies']/children/node/attribute[@id='Folder']")],
            ['GunslingerClass', ATE.folder, EO.folder, 'JWL_Encounters_Compat'],
        )

    def test_changed_source_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            changed = Path(directory) / 'Weapon.txt'
            changed.write_text(JWLEC_WEAPONS.read_text(encoding='utf-8-sig').replace('Legendary', 'Rare', 1))
            with self.assertRaisesRegex(ValueError, 'source changed'):
                load_tiers(changed)


if __name__ == '__main__':
    unittest.main()
