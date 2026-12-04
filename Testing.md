# In-Game Testing Checklist

Features that pass the local data tests (`python -B -m unittest discover -s tests`, the Lua tests and `validate_xml.py`) but still need to be checked in Baldur's Gate 3. Rebuild with `python build.py --divine` before testing.

Mark each item `[x]` when it works, or add a note under it describing what went wrong.

## Crafting

- [x] Firearms and ammunition can be crafted from level 2, and the crafted items have the correct stats and icons.
- [x] Using an Assembly Kit opens a combine window with exactly two slots (firearm + magic weapon) and makes the combined firearm. Using a Disassembly Kit opens one slot, and disassembling a combined firearm returns the firearm and the magic weapon.
- [x] With each optional weapon-copy compatibility add-on enabled after its dependencies, assemble every listed copied weapon with its base firearm; verify inherited abilities, ammunition, reload, and repair. Disassemble and check that the original modded weapon returns, not its vanilla equivalent. Retest vanilla assembly/disassembly and confirm unrelated modded weapons remain unsupported.
- [x] Craft and disassemble each tier of the Duelist (Pearl, Onyx, Diamond, Black Diamond), Bulwark (Gold Bar, Bloodstone, Soul Coin, Infernal Plate) and Sniper (Silver Bar, Arrow of Beast Slaying, Karabasan's Gift, Mithral Bar) paths. Check that each tier keeps the previous tier's abilities and that the item tooltips list them.
- [x] Duelist: Quick Reload spends 1 Grit and no bonus action. Paired Shots: after a main-hand Flintlock hit, an off-hand shot at the same target shows +1 to hit and deals +1d4 Piercing (+2d6 with Twin Strike, never both); a different target gets neither. Return Fire triggers only when an enemy within 13.5 m hits you, spends a reaction and a main-hand bullet, and is unavailable with a Broken main-hand gun. Duelist's Precision crits on a natural 19, and a crit refunds one bullet to the hand that fired, once per turn; the refund persists after unequipping and re-equipping.
- [x] Bulwark: +1 AC appears while wielded. Bloodletter Shot keeps the normal Blunderbuss range, grants temporary hit points equal to proficiency bonus on a hit, and is once per short rest. Soulbound: a lethal hit leaves you at 1 HP once, then not again until a long rest, even after re-equipping; check the +1d6 within 3 m and none beyond. Hellplate: ranged Piercing damage is halved but melee Piercing is not; crits on 19 within 3 m; Scattershot grants temporary hit points equal to twice proficiency bonus.
- [x] Sniper: +2 to hit only beyond 9 m. Mark Quarry is a bonus action, once per short rest, needs no Concentration, lasts 10 turns and adds +1d6 Piercing to your shots against that target only. Paralyzing Shot is once per short rest and paralyzes the target, not the shooter, on a failed Constitution save. Deadeye crits on 18 against the Quarry only, and Piercing resistance is ignored.

## Native Ranged Attacks

- [x] **Empty gun disables vanilla ranged actions:** empty the main-hand gun; Sneak Attack (Ranged), Battle Master maneuvers and other vanilla ranged actions are greyed out, while Reload and the gun's own abilities stay available. Reload and they return. Empty the off-hand Flintlock and the vanilla off-hand ranged attack is greyed out. Unequip an empty gun and equip it on another character: it is not stuck disabled.
- [x] **Sneak Attack action:** the Sneak Attack (Ranged) action, not the on-hit reaction, spends one bullet from the main-hand gun. With 0 ammo the action is unavailable. The Sneak Attack reaction on an ordinary shot still spends only that shot's bullet.
- [x] **Battle Master ranged maneuvers:** Disarming, Distracting, Goading, Maneuvering, Menacing, Pushing and Trip Attack each spend one bullet when used with a gun and are unavailable at 0 ammo. Precision Attack does not spend an extra bullet.
- [ ] **Ranged smites and Ensnaring Strike:** ranged Branding Smite, Banishing Smite and Ensnaring Strike spend one bullet. *Check that Branding Smite does not spend more than one bullet.*
- [x] **Basic ranged attack with each gun:** the native ranged attack and Extra Attack shots spend one bullet from the main-hand Flintlock, Blunderbuss or Musket, and are unavailable when that gun is empty even if an off-hand Flintlock is loaded.
- [x] **Off-hand Flintlock:** a native off-hand ranged attack spends only the off-hand Flintlock's bullet and leaves the main-hand gun's ammo unchanged.
- [ ] **Hail of Thorns and Conjure Barrage:** each spends exactly one bullet per cast, even when Conjure Barrage hits several targets.
- [ ] **Volley and Slashing Flourish:** note how many bullets Volley (Hunter) and Slashing Flourish (College of Swords) spend. Expected is one per target attacked; report if this feels wrong.
- [x] **Special arrows:** Arrows of Slaying, Arrow of Fire, Ice, Lightning, Acid, Darkness, Detonation, Piercing, Antimagic, Wraith's Embrace, Barbed Arrow and Arrow of Many Targets (including its ricochets) fired from a gun do not spend a bullet and deal damage, **including from an empty gun**. With both Flintlocks empty, and again with an empty Blunderbuss or Musket: fire an arrow from the inventory and through Shared Actions, and check for an attack roll and damage. Sneak Attack, the basic ranged attack and Battle Master maneuvers stay greyed out on the empty gun. A broken gun still cannot fire arrows. With a bow or crossbow equipped, arrows still work.
- [x] **Broken gun:** with the main-hand gun broken, Sneak Attack, Battle Master maneuvers and other native ranged attacks are unavailable, while a working off-hand Flintlock can still make off-hand shots.
- [x] **Bows unaffected:** with a bow or crossbow equipped instead of a gun, all of the above work normally and are not blocked by Gunslinger ammo.

## Thorn Blade (main mod)

- [x] **Assembly:** a vanilla Thorn Blade, an Assembly Kit and a Flintlock make the Thorn Blade Flintlock, with no other mods loaded. Disassembly returns the Flintlock and the original Thorn Blade.
- [x] **Poison rider:** shots deal +1d4 Poison only while you are concentrating, and not otherwise.
- [x] **Ensnaring Shot:** spends one bullet and is unavailable at 0 ammo. On a hit with a failed Strength save it Ensnares the target and starts concentration, and the Ensnare ends when concentration breaks. Once used, it stays unavailable until a long rest. It plays a gunshot sound.

## Restored firearm effects (main mod)

- [ ] **Blightbringer Flintlock:** shots gain +1d4 to attack and damage against Gnomes, Dwarves and Duergar, and not against other targets. It shows as Very Rare.
- [ ] **Cruel Sting Musket:** shots deal +1d4 Poison to Restrained targets. Ensnaring Shot spends one bullet, Webs the target on a failed Strength save, and recharges on a short rest.
- [ ] **New Blunderbuss actions:** Soulbreaker Shot (Soulbreaker Greatsword), Moonlight Butterflies (Moonlight Glaive), Dawnburst Scattershot (The Sacred Star), Blood Money (Twist of Fortune) and Profane Scourge (The Undead Bane) each spend one bullet, are unavailable at 0 ammo, recharge on a short rest, and apply their save effect only on a failed save.
- [ ] **Sacred Munitions (Gandrel's Aspiration):** after using it, Blunderbuss shots that damage Undead Turn them, until the end of the turn.
- [ ] **Sethan Blunderbuss:** can summon the spiritual greataxe and cast Reduce while held.
- [ ] **Returning Rounds:** a Returning Pike Blunderbuss holds 3 bullets, a Dwarven Thrower Musket 2, and the Act Two Expansion's Trickster Dagger and Axe of Storms Flintlocks 4. One Tinkerer capacity modification doubles that (Flintlock 8) and Tinker Master Ammo triples it (Flintlock 12). Existing saves pick up the extra round when the gun is next equipped; a normal gun's capacity is unchanged.
- [ ] **Rarity:** Kurwin's Cauterizer, Loviatar's Scourge, Returning Pike and Vision of the Absolute show as Uncommon; Least Expected, Thermodynamo Axe and both Vicious firearms show as Rare.

## Weapon Compatibility Add-ons

Load each add-on after GunslingerClass and its source mod. For every item below, also check that the firearm shows the expected name, description, rarity and enchantment.

### Encounters Overhaul copies

- [x] **Hobgoblin's Render of Mind and Body:** the copy carried by Encounters Overhaul hobgoblins (`EO_Blindside_Shortsword`) combines into the Render of Mind and Body Flintlock, and disassembly returns the Encounters Overhaul shortsword.
- [x] **Other new copies:** Blightbringer, Thermodynamo Axe and Thorn Blade from Encounters Overhaul each assemble into their existing firearm and disassemble back to the Encounters Overhaul item.

### Encounters Overhaul originals

- [ ] **Nightwalker's Claw Flintlock:** a hit can reduce the target's maximum HP (Life Drain, DC 10 Constitution).
- [ ] **Ebonbone Scepter Musket:** grants Cone of Cold once per long rest, and Elemental Affinity boosts Cold spell damage.
- [ ] **Woe (Skull Lord variant) Musket:** shots deal +1d10 Necrotic damage and apply Decompose for 4 turns. *Decompose comes from Utut's Core Library; check it is applied rather than silently missing.*

### JWL Encounters Compat add-on

- [ ] **Encounters Overhaul tiers:** an upgraded Sickle of BOOOAL (+1 to +3), Revitalizing Warpick (+2, +3) and Ebonbone Scepter (+2, +3) each assemble into the matching firearm, and disassembly returns the same upgraded weapon.
- [ ] **Hoppy Blunderbuss:** the +2 and +3 versions show their own enchantment in the description.
- [ ] **Act Two Expansion tiers:** an upgraded Trickster Dagger Flintlock is Legendary +3, keeps Mirror Image and its extra round, and disassembles to the upgraded dagger.
- [ ] **Vanilla copies:** an Encounters Overhaul Slicing Shortsword upgraded into JWL's weapon assembles through the JWL Soul Smithing add-on.

### Act Two Expansion add-on

- [ ] **Assembly round trip:** at least one Flintlock, one Musket and one Blunderbuss conversion assembles and disassembles back to the exact Act Two Expansion weapon.
- [ ] **New firearm shots:** Ricochet Shot (Gnomish Tinkerer Crossbow), Mindcrush Shot (Silver Sword of the Comet), Hail of Thorns Shot (Ironvine Shortbow), Menacing Shot (Phasmid Longbow) and Scorching Shot (Ancient Warhammer) each:
  - spend one bullet of the right type and are unavailable at 0 ammo
  - can be used once per short rest
  - play a gunshot sound (the Blunderbuss sound for Mindcrush)
  - apply their save effect only on a failed save
- [ ] **Ricochet Shot:** the bullet ricochets to nearby creatures like an Arrow of Ricochet.
- [ ] **Rebuild Firearm (level 8):** a level 8 Gunslinger has the Rebuild Firearm class action. Each hand's option is greyed out unless that gun is misfired or broken. Using it costs an action and a Gunsmithing Charge, needs no check, and clears a misfire or restores a broken gun (including a Double Load break) so it fires again. It is unavailable with no Gunsmithing Charges left.
- [ ] **Ricochet misfires:** a critical miss with Ricochet Shot (the grit ability) or with an Arrow of Ricochet fired from a working gun only misfires the gun; the ricochets that follow do not break it. A critical miss with a gun that had already misfired still breaks it.
- [ ] **Assassin's Riposte (Gish Shortsword):** when an enemy misses you with a melee attack, you are offered a reaction shot that spends one bullet. It is not offered when the Flintlock is empty or broken, and it recharges on a short rest.
- [ ] **Firearm passives:**
  - Death Knight's Longsword grants Life Essence when a shot kills an enemy.
  - Sickle of Slicing deals +1d4 Piercing against Bleeding targets.
  - Silver Sword of the Comet and Gish Shortsword shots deal +1d4 Psychic.
  - Kara-Turan Katana shots ignore Piercing resistance and inflict Bleeding when made with Advantage.
- [ ] **Passives kept from the source weapons:** these still trigger from shots:
  - Faerie Fire (Firbolg Greataxe)
  - Phantasmal Force (Phasmid Longbow)
  - Ray of Enfeeblement (Enfeebling Rapier)
  - the critical-hit Cold damage (Hoarfrost Blade)
  - the shockwave (Gnomish War Pick)
  - Poison (Ironvine Shortbow)
  - the spell slot restored on a critical hit (Silver Sword of the Comet)
- [ ] **Spell unlocks still work while a gun is held:**
  - Zephyr Flash and Zephyr Break (Lance Pike)
  - Heroic Throw (The Breacher)
  - Lightning Whirlwind (Axe of Storms)
  - Gushing Air (Bow of the Thunder Lord)
  - the staff spells (Firefly Keeper, Still Wind and Sun Crystal staffs)
  - Mass Healing Word and Create Water (Trident of Healing Waters)
  - Razor Gale (Scimitar of Flowing Waters)
- [x] **Out of scope:** Dawnblade (Legendary) has no recipe and shows Invalid Combination.
