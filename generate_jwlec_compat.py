"""Generate firearm conversions for the weapon tiers added by JWL Encounters Compat.

Its upgrades only raise a weapon's enchantment and rarity, so each tier inherits the firearm
that the Act Two Expansion or Encounters Overhaul add-on already makes from the same weapon.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
from pathlib import Path
import re
from uuid import UUID, uuid5

from generate_jwl_compat import records
from generate_mod_weapon_compat import (
    ATE, EO, LOC_BEGIN as MOD_LOC_BEGIN, LOCALIZATION, MAIN, SOURCE, VANILLA_WEAPONS,
    parse_weapons, recipe_text, resolve,
)
from gun_values import apply_values

ROOT = Path(__file__).resolve().parent
MODULE = 'GunslingerClass_JWLEC_WeaponCopiesCompat'
PUBLIC = SOURCE / 'Public' / MODULE
JWLEC = ROOT / 'examples' / 'JWL Encounters Compat' / 'Public' / 'JWL_Encounters_Compat' / 'Stats' / 'Generated'
JWLEC_WEAPONS = JWLEC / 'Data' / 'Weapon.txt'
JWLEC_HASH = 'a1fc0158f03dae786c198d94ba694314f210e28dfe39ca56aaee940a3166fe12'
NAMESPACE = UUID('6b1f7a52-9d0e-4c83-8e47-2f5c90d3ab16')  # Never change: saves store the template ids.
FAMILY_COUNT, TIER_COUNT = 31, 36
TIER_FIELDS = {'RootTemplate', 'Rarity', 'DefaultBoosts'}
ENCHANTMENT = re.compile(r'WeaponEnchantment\((\d+)\);?')
LOC_BEGIN = '        <!-- BEGIN GENERATED JWL ENCOUNTERS DESCRIPTIONS -->'
LOC_END = '        <!-- END GENERATED JWL ENCOUNTERS DESCRIPTIONS -->'


@dataclass(frozen=True)
class Tier:
    source: str  # JWL Encounters Compat weapon
    base: str    # weapon it upgrades
    parent: str  # firearm made from that weapon
    name: str
    root: str
    parent_root: str
    rarity: str
    enchantment: str
    boosts: str
    parent_description: str

    @property
    def kind(self) -> str:
        return self.name.removeprefix('WPN_GSL_').split('_', 1)[0]

    @property
    def description_handle(self) -> str:
        return 'h' + str(uuid5(NAMESPACE, self.name + ':description')).replace('-', 'g')


def firearms() -> dict[str, str]:
    """Magical weapon -> firearm, from the Act Two Expansion and Encounters Overhaul add-ons."""
    result: dict[str, str] = {}
    for mod in (ATE, EO):
        combos = mod.public / 'Stats' / 'Generated' / 'ItemCombos.txt'
        results = records(combos, 'ItemCombinationResult')
        for name, recipe in records(combos, 'ItemCombination').items():
            if recipe.get('Object 1') != 'OBJ_GSL_AssemblyKit':
                continue
            if recipe['Object 2'] in result:
                raise ValueError(f'Duplicate conversion for {recipe["Object 2"]}')
            result[recipe['Object 2']] = results[name + '_1']['Result 1']
    return result


def without_enchantment(boosts: str) -> str:
    return ENCHANTMENT.sub('', boosts).strip(';')


def load_tiers(weapon_file: Path = JWLEC_WEAPONS) -> list[Tier]:
    text = weapon_file.read_text(encoding='utf-8-sig')
    canonical = '\n'.join(line.strip() for line in text.splitlines() if line.strip())
    if hashlib.sha256(canonical.encode()).hexdigest() != JWLEC_HASH:
        raise ValueError(f'{weapon_file}: source changed; re-audit the tiers before generation.')
    entries = parse_weapons((
        *VANILLA_WEAPONS, ATE.weapon_file, EO.weapon_file,
        *(public / 'Stats' / 'Generated' / 'Data' / 'Weapon.txt' for public in (MAIN, ATE.public, EO.public)),
    ))
    parents = firearms()
    tiers = []
    for source, (base, fields) in parse_weapons((weapon_file,)).items():
        match = re.fullmatch(rf'JWLEC_{re.escape(base)}_UP(\d+)', source)
        if match is None or base not in parents:
            raise ValueError(f'{source}: no firearm conversion for {base}')
        # The firearm only follows these fields, so any other change needs its own adaptation.
        if set(fields) != TIER_FIELDS:
            raise ValueError(f'{source}: unaudited fields {sorted(set(fields) ^ TIER_FIELDS)}')
        original = resolve(base, entries)
        if without_enchantment(fields['DefaultBoosts']) != without_enchantment(original['DefaultBoosts']):
            raise ValueError(f'{source}: changes more than its enchantment')
        enchantments = ENCHANTMENT.findall(fields['DefaultBoosts'])
        if len(enchantments) != 1:
            raise ValueError(f'{source}: expected one weapon enchantment')
        parent = parents[base]
        firearm = resolve(parent, entries)
        name = f'{parent}_JWL_UP{match[1]}'
        tiers.append(Tier(
            source, base, parent, name, str(uuid5(NAMESPACE, name)), firearm['RootTemplate'], fields['Rarity'],
            enchantments[0], f'WeaponEnchantment({enchantments[0]});{without_enchantment(firearm["DefaultBoosts"])}',
            firearm['Description'].split(';')[0],
        ))
    if len(tiers) != TIER_COUNT or len({tier.parent for tier in tiers}) != FAMILY_COUNT:
        raise ValueError(f'Audited coverage changed: expected {FAMILY_COUNT} families / {TIER_COUNT} tiers.')
    return tiers


def description(tier: Tier, localization: str) -> str | None:
    """New text when the inherited description names the old enchantment (already XML-escaped)."""
    match = re.search(rf'contentuid="{tier.parent_description}"[^>]*>([^<]*)<', localization)
    if match is None:
        raise ValueError(f'{tier.parent}: missing English description')
    text = re.sub(
        r'\+\d+(?= (?:magical )?(?:flintlock|musket|blunderbuss))', f'+{tier.enchantment}', match[1], flags=re.I,
    )
    return None if text == match[1] else text


def render() -> dict[Path, str]:
    localization = LOCALIZATION.read_text(encoding='utf-8')
    weapons, recipes, nodes, localized = [], [], [], []
    for tier in load_tiers():
        text = description(tier, localization)
        weapons.append(
            f'new entry "{tier.name}"\ntype "Weapon"\nusing "{tier.parent}"\n'
            f'data "RootTemplate" "{tier.root}"\n'
            f'data "Rarity" "{tier.rarity}"\n'
            f'data "DefaultBoosts" "{tier.boosts}"\n'
            + (f'data "Description" "{tier.description_handle};1"\n' if text else '')
        )
        if text:
            localized.append(f'        <content contentuid="{tier.description_handle}" version="1">{text}</content>')
        recipes.append(recipe_text(tier.name, tier.source, f'WPN_GSL_{tier.kind}'))
        attributes = (
            ('MapKey', tier.root, 'FixedString'), ('Name', tier.name, 'LSString'),
            ('ParentTemplateId', tier.parent_root, 'FixedString'),
            ('Stats', tier.name, 'FixedString'), ('Type', 'item', 'FixedString'),
        )
        nodes.append('                <node id="GameObjects">\n' + ''.join(
            f'                    <attribute id="{key}" type="{kind}" value="{value}"/>\n'
            for key, value, kind in attributes
        ) + '                </node>\n')

    # The other generators keep their blocks last, so stay just before them.
    localization = re.sub(re.escape(LOC_BEGIN) + r'.*?' + re.escape(LOC_END) + r'\n', '', localization, flags=re.S)
    if localization.count(MOD_LOC_BEGIN) != 1:
        raise ValueError('Cannot locate localization insertion point.')
    weapon_text, combo_text = '\n'.join(weapons), '\n'.join(recipes)
    stats = PUBLIC / 'Stats' / 'Generated'
    return {
        LOCALIZATION: localization.replace(
            MOD_LOC_BEGIN, '\n'.join((LOC_BEGIN, *localized, LOC_END, MOD_LOC_BEGIN)),
        ),
        stats / 'Data' / 'Weapon.txt': apply_values(weapon_text, combo_text),
        stats / 'ItemCombos.txt': combo_text,
        PUBLIC / 'RootTemplates' / '_merged.lsx': (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<!-- Generated by generate_jwlec_compat.py. -->\n'
            '<save>\n    <version major="4" minor="0" revision="9" build="331"/>\n'
            '    <region id="Templates">\n        <node id="Templates">\n            <children>\n'
            + ''.join(nodes)
            + '            </children>\n        </node>\n    </region>\n</save>\n'
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Fail if generated resources differ.')
    args = parser.parse_args()
    for path, content in render().items():
        if args.check:
            if not path.exists() or path.read_text(encoding='utf-8') != content:
                raise SystemExit(f'Stale JWL Encounters Compat resource: {path}')
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding='utf-8', newline='\n')
    print(f'JWL Encounters Compat: {FAMILY_COUNT} families, {TIER_COUNT} tiers; '
          + ('verified.' if args.check else 'generated.'))


if __name__ == '__main__':
    main()
