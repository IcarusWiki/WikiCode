-- Auto-generated from game data by tables/biolab.py
-- Do not edit manually. Re-run the script to update.
return {
    ["currencies"] = {
        ["Licence"] = { ["name"] = "Legendary Licence", ["icon"] = "T_ICON_Licence", ["color"] = "#00f3ff" },
        ["Biomass"] = { ["name"] = "Legendary Biomass", ["icon"] = "T_ICON_Biomass", ["color"] = "#00a565" },
        ["Credits"] = { ["name"] = "Ren", ["icon"] = "Icon_RenCurrency", ["color"] = "#f8c944" },
    },
    ["effects"] = {
        ["BaseFirearmLoudness_+%"] = { ["plus"] = "+{0}% Firearm Loudness", ["minus"] = "-{0}% Firearm Loudness" },
        ["BaseStealthDamage_+%"] = { ["plus"] = "+{0}% Stealth Damage", ["minus"] = "-{0}% Stealth Damage" },
        ["BaseProjectileDamage_+%"] = { ["plus"] = "+{0}% Projectile Damage", ["minus"] = "-{0}% Projectile Damage" },
        ["BaseProjectileAccuracy_+%"] = { ["plus"] = "+{0}% Accuracy with Ranged Weapons", ["minus"] = "-{0}% Accuracy with Ranged Weapons" },
        ["BaseChanceToNotConsumeAmmo_%"] = { ["plus"] = "{0}% chance to not consume Ammo when Firing a Projectile Weapon", ["minus"] = "" },
        ["BaseAimDownSightsSpeed_+%"] = { ["plus"] = "+{0}% Aim Speed", ["minus"] = "-{0}% Aim Speed" },
        ["HighlightSmallAnimalsWhenADS_?"] = { ["plus"] = "Small Creatures are Highlighted when Aiming", ["minus"] = "" },
        ["HighlightMediumAnimalsWhenADS_?"] = { ["plus"] = "Medium Creatures are Highlighted when Aiming", ["minus"] = "" },
        ["HighlightLargeAnimalsWhenADS_?"] = { ["plus"] = "Large Creatures are Highlighted when Aiming", ["minus"] = "" },
        ["BaseAnimalHighlightDistance_+"] = { ["plus"] = "+{0}m Animal Highlight Distance", ["minus"] = "-{0}m Animal Highlight Distance", ["factor"] = 0.01 },
        ["BaseCriticalDamage_+%"] = { ["plus"] = "+{0}% Critical Damage", ["minus"] = "-{0}% Critical Damage" },
        ["BaseAttacksCauseImmobilise_%"] = { ["plus"] = "{0}% chance to Immobilize on Hit with Attacks", ["minus"] = "" },
        ["BaseMovementSpeed_+%"] = { ["plus"] = "+{0}% Movement Speed", ["minus"] = "-{0}% Movement Speed" },
        ["BaseAimingMovementSpeed_+%"] = { ["plus"] = "+{0}% Movement Speed while Aiming Down Sights", ["minus"] = "-{0}% Movement Speed while Aiming Down Sights" },
        ["BaseHardenedPointPenetration_%"] = { ["plus"] = "{0}% Hardened Point Penetration", ["minus"] = "-{0}% Hardened Point Penetration", ["max"] = 100 },
        ["BaseHardenedPointDamage_+%"] = { ["plus"] = "+{0}% Over Penetration Damage", ["minus"] = "-{0}% Over Penetration Damage" },
        ["BaseElementalDamage_+%"] = { ["plus"] = "+{0}% Elemental Damage (Fire, Frost, Electric, Poison)", ["minus"] = "-{0}% Elemental Damage (Fire, Frost, Electric, Poison)" },
        ["BaseAmmoCapacity_+"] = { ["plus"] = "+{0} Ammo Capacity", ["minus"] = "-{0} Ammo Capacity" },
        ["BaseReloadSpeed_+%"] = { ["plus"] = "+{0}% Reload Speed", ["minus"] = "-{0}% Reload Speed" },
        ["WeaponDamage"] = { ["plus"] = "+{0}% Projectile Damage", ["minus"] = "-{0}% Projectile Damage" },
        ["BaseBowItemWear_+%"] = { ["plus"] = "+{0}% Wear Rate of Bows/Crossbows", ["minus"] = "-{0}% Wear Rate of Bows/Crossbows" },
        ["BaseBowProjectileAccuracy_+%"] = { ["plus"] = "+{0}% Accuracy with Bows/Crossbows", ["minus"] = "-{0}% Accuracy with Bows/Crossbows" },
        ["IceSledgeHammerBlock_?"] = { ["plus"] = "Alternate Fire Blocks Attacks", ["minus"] = "" },
        ["BaseShieldBlockRadiusDegrees_+"] = { ["plus"] = "{0} Degree Blocking Angle", ["minus"] = "This should not be a negative value." },
        ["BaseShieldBlock_%"] = { ["plus"] = "{0}% of Damage Blocked by Shield", ["minus"] = "This should not be a negative value." },
        ["BaseBowStaminaActionCost_+%"] = { ["plus"] = "+{0}% Stamina Consumed by Bow Actions", ["minus"] = "-{0}% Stamina Consumed by Bow Actions" },
        ["BaseRateOfFirePerMinute_+%"] = { ["plus"] = "+{0}% Rate of Fire", ["minus"] = "-{0}% Rate of Fire" },
        ["BaseArrowProjectileSpeed_+%"] = { ["plus"] = "+{0}% Arrow Speed", ["minus"] = "-{0}% Arrow Speed" },
        ["BaseChanceProjectilesBreak_%"] = { ["plus"] = "{0}% Projectile Break Chance", ["minus"] = "-{0}% Projectile Break Chance" },
        ["BasePhysicalDamageResistance_+%"] = { ["plus"] = "+{0}% Physical Resistance", ["minus"] = "-{0}% Physical Resistance" },
        ["BaseBowAimDownSightsSpeed_+%"] = { ["plus"] = "+{0}% Aim Speed with Bows/Crossbows", ["minus"] = "-{0}% Aim Speed with Bows/Crossbows" },
        ["BaseBiofuelConsumedOnUse_+"] = { ["plus"] = "+{0} Biofuel Consumed per Use", ["minus"] = "-{0} Biofuel Consumed per Use" },
        ["BaseArmorDamageModifier_+%"] = { ["plus"] = "+{0}% Damage To Armor", ["minus"] = "-{0}% Damage To Armor" },
        ["BaseMiningRewards_+%"] = { ["plus"] = "+{0}% Yield from Mining", ["minus"] = "-{0}% Yield from Mining" },
        ["BaseMiningRadius_+%"] = { ["plus"] = "+{0}% Mining Radius", ["minus"] = "-{0}% Mining Radius" },
        ["BasePoisonDamageResistance_+%"] = { ["plus"] = "+{0}% Poison Resistance", ["minus"] = "-{0}% Poison Resistance" },
        ["BasePoisonModifierDuration_+%"] = { ["plus"] = "+{0}% Poison Afflictions Duration", ["minus"] = "-{0}% Poison Afflictions Duration" },
        ["BaseFlamethrowerFuelUse_+%"] = { ["plus"] = "+{0}% Biofuel Consumption", ["minus"] = "-{0}% Biofuel Consumption" },
        ["BaseStaminaActionCost_+%"] = { ["plus"] = "+{0}% Stamina Consumed by Actions", ["minus"] = "-{0}% Stamina Consumed by Actions" },
        ["BaseItemWear_+%"] = { ["plus"] = "+{0}% Wear Rate of Items", ["minus"] = "-{0}% Wear Rate of Items" },
        ["BaseStaminaRegen_+%"] = { ["plus"] = "+{0}% Stamina Regeneration", ["minus"] = "-{0}% Stamina Regeneration" },
        ["BaseAttackSpeed_+%"] = { ["plus"] = "+{0}% Melee Attack Speed", ["minus"] = "-{0}% Melee Attack Speed" },
        ["BaseMiningSmeltChance_%"] = { ["plus"] = "+{0}% chance to Smelt When Mining", ["minus"] = "-{0}% chance to Smelt When Mining" },
        ["BaseChanceToMineVoxelInstantly_+%"] = { ["plus"] = "+{0}% to Instantly Break Mineral or Ore Deposits while Mining", ["minus"] = "" },
        ["BasePneumoniaResistance_%"] = { ["plus"] = "+{0}% chance to Resist Cave Sickness", ["minus"] = "-{0}% chance to Resist Cave Sickness" },
        ["BaseAttacksCauseBleed_%"] = { ["plus"] = "+{0}% chance to cause Bleed on Hit with Attacks", ["minus"] = "-{0}% chance to cause Bleed on Hit with Attacks" },
        ["BaseAttacksCauseWound_%"] = { ["plus"] = "{0}% chance to Wound on Hit with Attacks", ["minus"] = "" },
        ["BaseAttacksCauseSlow_%"] = { ["plus"] = "{0}% chance to Slow on Hit with Attacks", ["minus"] = "" },
        ["BaseAttacksCauseVulnerable_%"] = { ["plus"] = "{0}% chance to inflict Vulnerable on Hit with Attacks", ["minus"] = "" },
        ["BaseAttacksCauseBurn_%"] = { ["plus"] = "+{0}% chance to cause Burn on Hit with Attacks", ["minus"] = "-{0}% chance to cause Burn on Hit with Attacks" },
        ["BaseRageChance_%"] = { ["plus"] = "{0}% Chance on Attack to Add a Rage Modifier to the Player", ["minus"] = "" },
        ["BaseAdrenalineChance_%"] = { ["plus"] = "{0}% Chance on Attack to Add an Adrenaline Modifier to the Player", ["minus"] = "" },
        ["BaseAnimalThreatModifier_+%"] = { ["plus"] = "+{0}% Perceived Threat", ["minus"] = "-{0}% Perceived Threat" },
        ["BaseAttacksCauseMarkedTarget_%"] = { ["plus"] = "{0}% Chance to Inflict 'Marked Target'", ["minus"] = "" },
        ["BaseProjectileRicochetCount_+"] = { ["plus"] = "+{0} Projectile Ricochets", ["minus"] = "-{0} Projectile Ricochets" },
        ["BaseBulletHomingBehaviourEnabled_?"] = { ["plus"] = "Fired Bullets will lock on to Targets", ["minus"] = "" },
        ["BasePoisonDamage_+"] = { ["plus"] = "+{0} Poison Damage", ["minus"] = "-{0} Poison Damage" },
        ["BaseAttacksCauseMiasma_%"] = { ["plus"] = "+{0}% chance to cause Miasma on Hit with Attacks", ["minus"] = "-{0}% chance to cause Miasma on Hit with Attacks" },
        ["BaseFireDamage_+"] = { ["plus"] = "+{0} Fire Damage", ["minus"] = "-{0} Fire Damage" },
        ["BaseFrostDamage_+"] = { ["plus"] = "+{0} Frost Damage", ["minus"] = "-{0} Frost Damage" },
        ["BaseAttacksCauseFreeze_%"] = { ["plus"] = "+{0}% chance to cause Freeze on Hit with Attacks", ["minus"] = "-{0}% chance to cause Freeze on Hit with Attacks" },
        ["BaseMovementSpeedWhileReloading_+%"] = { ["plus"] = "+{0}% Movement Speed While Reloading", ["minus"] = "-{0}% Movement Speed While Reloading" },
        ["BaseAttacksCausePoison_%"] = { ["plus"] = "+{0}% chance to Poison on Hit with Attacks", ["minus"] = "-{0}% chance to Poison on Hit with Attacks" },
        ["BasePoisonDamage_+%"] = { ["plus"] = "+{0}% Poison Damage", ["minus"] = "-{0}% Poison Damage" },
        ["BaseChanceSandwormCrossbowSpawnsToxicGas_%"] = { ["plus"] = "{0}% Chance to Cause Toxic Cloud on Hit", ["minus"] = "" },
        ["BaseProjectileSpeed_+%"] = { ["plus"] = "+{0}% Projectile Speed", ["minus"] = "-{0}% Projectile Speed" },
        ["BaseAimDownSightsZoom_+%"] = { ["plus"] = "+{0}% Zoom while Aiming", ["minus"] = "-{0}% Zoom while Aiming" },
        ["BaseProjectileAimingSpreadHorizontal_+"] = { ["plus"] = "+{0} Horizontal Projectile Spread While Aiming", ["minus"] = "-{0} Horizontal Projectile Spread While Aiming" },
        ["BaseProjectileAimingSpreadVertical_+"] = { ["plus"] = "+{0} Vertical Projectile Spread While Aiming", ["minus"] = "-{0} Vertical Projectile Spread While Aiming" },
        ["MapCanSeeWorldBosses_?"] = { ["plus"] = "Can see World Bosses on the Map", ["minus"] = "" },
        ["HighlightShotProjectile_?"] = { ["plus"] = "Fired Projectiles are highlighted", ["minus"] = "" },
        ["BaseFlamethrowerFuelUse_+"] = { ["plus"] = "+{0} Biofuel consumed per second", ["minus"] = "-{0} Biofuel consumed per second", ["factor"] = 10 },
        ["BaseFlamethrowerFlameDamageRadius_+"] = { ["plus"] = "{0} cm Flame Damage Radius", ["minus"] = "" },
        ["BaseFireDamageResistance_+%"] = { ["plus"] = "+{0}% Fire Resistance", ["minus"] = "-{0}% Fire Resistance" },
        ["BaseWeight_+"] = { ["plus"] = "+{0}g Item Weight", ["minus"] = "-{0}g Item Weight" },
        ["BaseFireDamage_+%"] = { ["plus"] = "+{0}% Fire Damage", ["minus"] = "-{0}% Fire Damage" },
        ["CanUseAlternateFireFlamethrowerFireball_?"] = { ["plus"] = "Alternate Fire: Shoots Flaming Balls", ["minus"] = "" },
        ["BaseAlternateFlameThrowerFuelUse_+"] = { ["plus"] = "+{0} Biofuel used when alt firing", ["minus"] = "-{0} Biofuel used when alt firing" },
        ["BaseExplosiveDamage_+"] = { ["plus"] = "+{0} Explosive Damage", ["minus"] = "-{0} Explosive Damage" },
        ["BaseExplosiveDamageRadius_+"] = { ["plus"] = "{0}m Explosive Damage Radius", ["minus"] = "-{0}m Explosive Damage Radius", ["factor"] = 0.01 },
        ["BaseChanceFlamethrowerSpawnsLavaPuddle_%"] = { ["plus"] = "{0}% Chance Flamethrowers will Cause a Fire on Impact when Shot at the Ground", ["minus"] = "" },
        ["CanUseAlternateFireFlamethrowerBurst_?"] = { ["plus"] = "Alternate Fire: Radial Fire Burst", ["minus"] = "" },
        ["BaseAttacksCausePyrophobia_%"] = { ["plus"] = "{0}% Chance to Inflict Pyrophobia on Hit with Attacks", ["minus"] = "" },
        ["BaseFlamethrowerRange_+%"] = { ["plus"] = "+{0}% Flamethrower Range", ["minus"] = "-{0}% Flamethrower Range" },
        ["FlamethrowerHasSplitter_?"] = { ["plus"] = "Flamethrower will Split the Fired Stream in two, Resulting in 35% Increased hit Area", ["minus"] = "" },
        ["BaseFlamethrowerFlameDamageRadius_+%"] = { ["plus"] = "+{0}% Flame Damage Radius", ["minus"] = "-{0}% Flame Damage Radius" },
        ["IceSledgeHammerSweep_?"] = { ["plus"] = "Attacks Sweep to Hit Multiple Targets", ["minus"] = "" },
        ["ApeClubSlamAttack_?"] = { ["plus"] = "Alternate Fire: Heavy Slam", ["minus"] = "" },
        ["BaseStaminaConsumed_+%"] = { ["plus"] = "+{0}% Stamina Consumed", ["minus"] = "-{0}% Stamina Consumed" },
        ["BaseMeleeDamage_+"] = { ["plus"] = "+{0} Melee Damage", ["minus"] = "-{0} Melee Damage" },
        ["BaseAttacksCauseBluntTrauma_%"] = { ["plus"] = "{0}% Chance to Inflict Blunt Trauma", ["minus"] = "" },
        ["BaseEnduranceChance_%"] = { ["plus"] = "{0}% Chance on Attack to Add an Endurance Modifier to the Player", ["minus"] = "" },
        ["BaseChanceToDealDoubleDamage_%"] = { ["plus"] = "{0}% Chance to Deal Double Damage", ["minus"] = "" },
        ["BaseMeleeDamage_+%"] = { ["plus"] = "+{0}% Melee Damage", ["minus"] = "-{0}% Melee Damage" },
        ["BaseWoundResistance_%"] = { ["plus"] = "+{0}% chance to Resist Basic Wound", ["minus"] = "-{0}% chance to Resist Basic Wound" },
        ["BaseDeepWoundResistance_%"] = { ["plus"] = "+{0}% chance to Resist Deep Wound", ["minus"] = "-{0}% chance to Resist Deep Wound" },
        ["BaseHemorrhageResistance_%"] = { ["plus"] = "+{0}% chance to Resist Hemorrhage", ["minus"] = "-{0}% chance to Resist Hemorrhage" },
        ["BaseBleedResistance_%"] = { ["plus"] = "+{0}% chance to Resist Bleed", ["minus"] = "-{0}% chance to Resist Bleed" },
        ["BaseRefinedOilConsumedPerSecond_+"] = { ["plus"] = "+{0}mL Refined Oil Consumed per Second", ["minus"] = "-{0}mL Refined Oil Consumed per Second" },
        ["BaseIndustrialToolActionsPerMinute_+"] = { ["plus"] = "+{0} Industrial Tool Actions per Minute", ["minus"] = "-{0} Industrial Tool Actions per Minute" },
        ["BaseChainsawDurabilityUseAlternateFire_+"] = { ["plus"] = "+{0} Durability Used for Alt Attack", ["minus"] = "-{0} Durability Used for Alt Attack" },
        ["BaseChainsawFuelUseAlternateFire_+"] = { ["plus"] = "+{0}mL Fuel Used for Alt Attack", ["minus"] = "-{0}mL Fuel Used for Alt Attack" },
        ["BaseScreenshakeMultiplier_+"] = { ["plus"] = "{0}% Screenshake Multiplier", ["minus"] = "{0}% Screenshake Multiplier" },
        ["IsWeakPointHitDisabled_?"] = { ["plus"] = "Unable to Deal Weak Point Hit Damage", ["minus"] = "Weak Point Hit Damage Enabled" },
        ["BaseFellingRefinedWoodChance_%"] = { ["plus"] = "{0}% Chance to Grant Refined Wood", ["minus"] = "" },
        ["BaseFellingRefinedWoodConversion_%"] = { ["plus"] = "+{0}% Conversion Rate of Refined Wood from Chopping", ["minus"] = "-{0}% Conversion Rate of Refined Wood from Chopping" },
        ["FellingHighlightsWoodPieces_?"] = { ["plus"] = "Felled Wood is Highlighted", ["minus"] = "" },
        ["BaseCollisionDamageResistance_+%"] = { ["plus"] = "+{0}% Collision Resistance", ["minus"] = "-{0}% Collision Resistance" },
        ["BaseFillableResource_+"] = { ["plus"] = "+{0} Fillable Resource", ["minus"] = "-{0} Fillable Resource" },
        ["BaseMaximumHealth_+%"] = { ["plus"] = "+{0}% Maximum Health", ["minus"] = "-{0}% Maximum Health" },
        ["BaseSkinningRewards_%"] = { ["plus"] = "{0}% Yield from Skinning", ["minus"] = "-{0}% Yield from Skinning" },
        ["BaseSkinningSpeed_+%"] = { ["plus"] = "+{0}% Skinning Speed", ["minus"] = "-{0}% Skinning Speed" },
        ["AutomaticWoodCollectionOnHarvest_?"] = { ["plus"] = "Wood is automatically gathered from chopping trees", ["minus"] = "" },
        ["BaseFellingRewards_+%"] = { ["plus"] = "+{0}% Yield from Felling Trees", ["minus"] = "-{0}% Yield from Felling Trees" },
        ["BaseProjectilePierceCount_+"] = { ["plus"] = "+{0} Projectile Pierce", ["minus"] = "-{0} Projectile Pierce" },
        ["BaseFellingDamage_+"] = { ["plus"] = "+{0} Felling Damage", ["minus"] = "-{0} Felling Damage" },
        ["BasePhysicalDamage_+"] = { ["plus"] = "+{0} Physical (Melee + Projectile) Damage", ["minus"] = "-{0} Physical (Melee + Projectile) Damage" },
    },
    ["licence"] = { ["amount"] = 15000, ["currency"] = "Credits", ["received"] = 1, ["received_currency"] = "Licence" },
    ["store"] = {
        { 1, 2, 3 },
        { 4, 5, 6, 7, 8 },
        { 9 },
    },
    ["weapons"] = {
        {
            ["id"] = "Legendary_Sniper",
            ["name"] = "Anti-materiel Rifle",
            ["description"] = "A Prototype Upgradeable Sniper created via studying of the Garganutan.",
            ["flavor"] = "What the UDA should have Armed Prospectors with.",
            ["picture"] = "T_GHBIOLAB_UI_WPN_SNIPER",
            ["background"] = "T_MonkWepScreen",
            ["shop_background"] = "T_UI_BIOLAB_SHOP_GARGANUTAN",
            ["cost"] = {
                { "Licence", 1 },
            },
            ["stats"] = {
                { ["label"] = "Health", ["kind"] = "number", ["base"] = 7500 },
                { ["label"] = "Fire Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BaseFireDamage_+", ["percent"] = "BaseFireDamage_+%" },
                { ["label"] = "Frost Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BaseFrostDamage_+", ["percent"] = "BaseFrostDamage_+%" },
                { ["label"] = "Poison Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BasePoisonDamage_+", ["percent"] = "BasePoisonDamage_+%" },
                { ["label"] = "Ammo Capacity", ["kind"] = "number", ["base"] = 1, ["flat"] = "BaseAmmoCapacity_+" },
                { ["label"] = "Rate of Fire", ["kind"] = "per minute", ["base"] = 60, ["percent"] = "BaseRateOfFirePerMinute_+%" },
                { ["label"] = "Reload Speed", ["kind"] = "seconds", ["base"] = 5, ["divide"] = "BaseReloadSpeed_+%" },
                { ["label"] = "Item Weight", ["kind"] = "weight", ["base"] = 10000, ["flat"] = "BaseWeight_+" },
                { ["label"] = "Launch Force", ["kind"] = "number", ["base"] = 600 },
            },
            ["effects"] = {},
            ["slots"] = {
                {
                    ["at"] = { 600, 0 },
                    ["bend"] = { 462, 0 },
                    ["pin"] = { 462, -300 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Silenced Barrel",
                            ["description"] = "Draws Far Less Animal Threat when Firing and Deals additional Stealth Damage.",
                            ["icon"] = "T_S_BB",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseFirearmLoudness_+%", -90 },
                                { "BaseStealthDamage_+%", 25 },
                            },
                        },
                        {
                            ["name"] = "Match Grade Barrel",
                            ["description"] = "Raw Damage Increase And Increased Accuracy",
                            ["icon"] = "T_S_BC",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseProjectileDamage_+%", 35 },
                                { "BaseProjectileAccuracy_+%", 60 },
                            },
                        },
                        {
                            ["name"] = "Stabilized Barrel",
                            ["description"] = "Sometimes Prevents Consumption of Ammo",
                            ["icon"] = "T_S_BD",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseChanceToNotConsumeAmmo_%", 25 },
                                { "BaseAimDownSightsSpeed_+%", 15 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { 0, -600 },
                    ["bend"] = { -121, -600 },
                    ["pin"] = { -121, -239 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Spotter Scope",
                            ["description"] = "Highlights Creatures when Aiming and Deals Extra Damage",
                            ["icon"] = "T_S_SC",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "HighlightSmallAnimalsWhenADS_?", 1 },
                                { "HighlightMediumAnimalsWhenADS_?", 1 },
                                { "HighlightLargeAnimalsWhenADS_?", 1 },
                                { "BaseProjectileDamage_+%", 15 },
                                { "BaseAnimalHighlightDistance_+", 17500 },
                            },
                        },
                        {
                            ["name"] = "Precision Scope",
                            ["description"] = "Deals more Raw Critical Damage",
                            ["icon"] = "T_S_SB",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseCriticalDamage_+%", 100 },
                            },
                        },
                        {
                            ["name"] = "Pinning Scope",
                            ["description"] = "Chance to Apply Immobilise",
                            ["icon"] = "T_S_SD",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseAttacksCauseImmobilise_%", 33 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { -1300, -450 },
                    ["bend"] = { -1300, 250 },
                    ["pin"] = { -800, 250 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Balanced Stock",
                            ["description"] = "Increased Aim and Movement Speed",
                            ["icon"] = "T_S_KB",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseAimDownSightsSpeed_+%", 20 },
                                { "BaseMovementSpeed_+%", 5 },
                                { "BaseAimingMovementSpeed_+%", 5 },
                            },
                        },
                        {
                            ["name"] = "Impact Stock",
                            ["description"] = "Allows Piercing of Hardened Points",
                            ["icon"] = "T_S_KC",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseHardenedPointPenetration_%", 100 },
                                { "BaseHardenedPointDamage_+%", 50 },
                            },
                        },
                        {
                            ["name"] = "Conductive Stock",
                            ["description"] = "Increases the Usefulness for Fire, Ice, Poison and Electric Damage.",
                            ["icon"] = "T_S_KD",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseElementalDamage_+%", 25 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { 0, 300 },
                    ["bend"] = { 0, 0 },
                    ["pin"] = { -300, 0 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Storage Module",
                            ["description"] = "Allows for the Chambering of an Additional Round.",
                            ["icon"] = "T_S_CB",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseAmmoCapacity_+", 1 },
                                { "BaseReloadSpeed_+%", -10 },
                            },
                        },
                        {
                            ["name"] = "Kinetic Module",
                            ["description"] = "Increases Base Projectile Damage and Reload Speed",
                            ["icon"] = "T_S_CC",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseProjectileDamage_+%", 50 },
                                { "BaseReloadSpeed_+%", 10 },
                            },
                        },
                        {
                            ["name"] = "Preservation Module",
                            ["description"] = "Sometimes Prevents Consumption of Ammo",
                            ["icon"] = "T_S_CD",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseChanceToNotConsumeAmmo_%", 30 },
                            },
                        },
                    },
                },
            },
        },
        {
            ["id"] = "Legendary_Bow",
            ["name"] = "Tactical Bow",
            ["description"] = "A Prototype Upgradeable Bow created via studying of the Rimetusk mutated mammoth.",
            ["flavor"] = "A Masterwork Bow - Created by our Friends at Norex.",
            ["picture"] = "T_GHBIOLAB_UI_WPN_BOW",
            ["background"] = "T_MammWepScreen",
            ["shop_background"] = "T_UI_BIOLAB_SHOP_RIMETUSK",
            ["cost"] = {
                { "Licence", 1 },
            },
            ["stats"] = {
                { ["label"] = "Health", ["kind"] = "number", ["base"] = 30000 },
                { ["label"] = "Fire Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BaseFireDamage_+", ["percent"] = "BaseFireDamage_+%" },
                { ["label"] = "Frost Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BaseFrostDamage_+", ["percent"] = "BaseFrostDamage_+%" },
                { ["label"] = "Poison Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BasePoisonDamage_+", ["percent"] = "BasePoisonDamage_+%" },
                { ["label"] = "Ammo Capacity", ["kind"] = "number", ["base"] = 1, ["flat"] = "BaseAmmoCapacity_+" },
                { ["label"] = "Rate of Fire", ["kind"] = "per minute", ["base"] = 300, ["percent"] = "BaseRateOfFirePerMinute_+%" },
                { ["label"] = "Reload Speed", ["kind"] = "seconds", ["base"] = 0.7, ["divide"] = "BaseReloadSpeed_+%" },
                { ["label"] = "Item Weight", ["kind"] = "weight", ["base"] = 3000, ["flat"] = "BaseWeight_+" },
                { ["label"] = "Launch Force", ["kind"] = "number", ["base"] = 700 },
            },
            ["effects"] = {
                { "WeaponDamage", 100 },
            },
            ["slots"] = {
                {
                    ["at"] = { 500, -400 },
                    ["bend"] = { 500, 100 },
                    ["pin"] = { -100, 100 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Masterwork Grip",
                            ["description"] = "Deals More Consistent Damage and Lasts Longer.",
                            ["icon"] = "T_B_GB",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseProjectileDamage_+%", 15 },
                                { "BaseBowItemWear_+%", -25 },
                                { "BaseBowProjectileAccuracy_+%", 15 },
                            },
                        },
                        {
                            ["name"] = "Fortified Grip",
                            ["description"] = "Block Incoming Damage While Aiming",
                            ["icon"] = "T_B_GC",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "IceSledgeHammerBlock_?", 1 },
                                { "BaseShieldBlockRadiusDegrees_+", 85 },
                                { "BaseShieldBlock_%", 85 },
                            },
                        },
                        {
                            ["name"] = "Braced Grip",
                            ["description"] = "Fire Slower and Hit Harder",
                            ["icon"] = "T_B_GD",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseBowStaminaActionCost_+%", 150 },
                                { "BaseProjectileDamage_+%", 40 },
                                { "BaseRateOfFirePerMinute_+%", -50 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { -1200, -200 },
                    ["bend"] = { -1200, 171 },
                    ["pin"] = { -750, 171 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Low-Profile Limb",
                            ["description"] = "Deal More Damage while Stealthed",
                            ["icon"] = "T_B_HB",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseStealthDamage_+%", 50 },
                                { "BaseAimingMovementSpeed_+%", 10 },
                            },
                        },
                        {
                            ["name"] = "Flexible Limb",
                            ["description"] = "Fired Arrows Move Faster Towards their Target",
                            ["icon"] = "T_B_HC",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseArrowProjectileSpeed_+%", 75 },
                                { "BaseProjectileDamage_+%", 10 },
                            },
                        },
                        {
                            ["name"] = "Agile Limb",
                            ["description"] = "Increased Rate of Fire and Reload Speed",
                            ["icon"] = "T_B_HD",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseRateOfFirePerMinute_+%", 30 },
                                { "BaseReloadSpeed_+%", 25 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { -800, -400 },
                    ["bend"] = { 0, -400 },
                    ["pin"] = { 0, 60 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Hardened Point Rest",
                            ["description"] = "Allows Piercing of Hardened Points",
                            ["icon"] = "T_B_RB",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseHardenedPointPenetration_%", 100 },
                                { "BaseHardenedPointDamage_+%", 50 },
                            },
                        },
                        {
                            ["name"] = "Anchored Rest",
                            ["description"] = "Immobilise Chance",
                            ["icon"] = "T_B_RC",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseAttacksCauseImmobilise_%", 15 },
                            },
                        },
                        {
                            ["name"] = "Aligned Rest",
                            ["description"] = "Fire with More Accuracy and Chance to Reuse Ammo",
                            ["icon"] = "T_B_RC",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseChanceProjectilesBreak_%", -5 },
                                { "BaseProjectileAccuracy_+%", 20 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { 100, 600 },
                    ["bend"] = { -200, 600 },
                    ["pin"] = { -200, 200 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Defence Module",
                            ["description"] = "Provides more Physical Resistance",
                            ["icon"] = "T_B_CB",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BasePhysicalDamageResistance_+%", 8 },
                            },
                        },
                        {
                            ["name"] = "Tracking Module",
                            ["description"] = "Improved Target Acquisition",
                            ["icon"] = "T_B_CC",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseBowAimDownSightsSpeed_+%", 15 },
                                { "BaseBowStaminaActionCost_+%", -10 },
                            },
                        },
                        {
                            ["name"] = "Lightweight Module",
                            ["description"] = "Allows for Faster Movement Speed",
                            ["icon"] = "T_B_CD",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseMovementSpeed_+%", 5 },
                            },
                        },
                    },
                },
            },
        },
        {
            ["id"] = "Rock_Golem",
            ["name"] = "Mining Armature",
            ["description"] = "A Prototype Upgradeable Gauntlet created via studying of the Quarrite. Primarily used for mining.",
            ["flavor"] = "The first step in Norex's efforts towards an Exoskeleton.",
            ["picture"] = "T_LWEAPON_RG",
            ["background"] = "T_GolemWepScreen",
            ["shop_background"] = "T_UI_BIOLAB_SHOP_QUARRITE",
            ["cost"] = {
                { "Licence", 1 },
            },
            ["stats"] = {
                { ["label"] = "Health", ["kind"] = "number", ["base"] = 140000 },
                { ["label"] = "Melee Damage", ["kind"] = "number", ["base"] = 60, ["flat"] = "BaseMeleeDamage_+", ["percent"] = "BaseMeleeDamage_+%" },
                { ["label"] = "Felling Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BaseFellingDamage_+", ["percent"] = "BaseFellingDamage_+%" },
                { ["label"] = "Fire Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BaseFireDamage_+", ["percent"] = "BaseFireDamage_+%" },
                { ["label"] = "Frost Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BaseFrostDamage_+", ["percent"] = "BaseFrostDamage_+%" },
                { ["label"] = "Poison Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BasePoisonDamage_+", ["percent"] = "BasePoisonDamage_+%" },
                { ["label"] = "Item Weight", ["kind"] = "weight", ["base"] = 8000, ["flat"] = "BaseWeight_+" },
            },
            ["effects"] = {
                { "BaseBiofuelConsumedOnUse_+", 25 },
                { "BaseArmorDamageModifier_+%", 500 },
            },
            ["slots"] = {
                {
                    ["at"] = { 600, -500 },
                    ["bend"] = { 260, -500 },
                    ["pin"] = { 260, -150 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Breaking Fist",
                            ["description"] = "Increased Mining Yield",
                            ["icon"] = "T_RG_F2",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseMiningRewards_+%", 20 },
                            },
                        },
                        {
                            ["name"] = "Wide Fist",
                            ["description"] = "Increased Mining Radius",
                            ["icon"] = "T_RG_F3",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseMiningRadius_+%", 15 },
                            },
                        },
                        {
                            ["name"] = "Defender's Fist",
                            ["description"] = "Reduces Physical and Poison Damage",
                            ["icon"] = "T_RG_F4",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BasePoisonDamageResistance_+%", 50 },
                                { "BasePoisonModifierDuration_+%", -60 },
                                { "BasePhysicalDamageResistance_+%", 15 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { 240, 400 },
                    ["bend"] = { -90, 400 },
                    ["pin"] = { -90, 205 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Efficient Handle",
                            ["description"] = "Reduced Biofuel Usage",
                            ["icon"] = "T_RG_C2",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseFlamethrowerFuelUse_+%", -20 },
                            },
                        },
                        {
                            ["name"] = "Light Handle",
                            ["description"] = "Significantly Reduced Stamina Cost",
                            ["icon"] = "T_RG_C3",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseStaminaActionCost_+%", -70 },
                            },
                        },
                        {
                            ["name"] = "Sturdy Handle",
                            ["description"] = "Reduced Item Wear",
                            ["icon"] = "T_RG_C4",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseItemWear_+%", -50 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { -600, -600 },
                    ["bend"] = { -50, -600 },
                    ["pin"] = { -50, -100 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Injector Core",
                            ["description"] = "Increased Stamina Regeneration and Movement Speed",
                            ["icon"] = "T_RG_K2",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseStaminaRegen_+%", 50 },
                                { "BaseMovementSpeed_+%", 5 },
                            },
                        },
                        {
                            ["name"] = "Broadened Core",
                            ["description"] = "Increased Mining Yield",
                            ["icon"] = "T_RG_K3",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseMiningRewards_+%", 25 },
                            },
                        },
                        {
                            ["name"] = "Streamlined Core",
                            ["description"] = "Increases Attack Speed",
                            ["icon"] = "T_RG_K4",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseAttackSpeed_+%", 15 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { -1200, 400 },
                    ["bend"] = { -700, 400 },
                    ["pin"] = { -700, 0 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Smelting Gadget",
                            ["description"] = "Chance to Automatically Smelt Mined Ore",
                            ["icon"] = "T_RG_B2",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseMiningSmeltChance_%", 50 },
                            },
                        },
                        {
                            ["name"] = "Lucky Gadget",
                            ["description"] = "Chance to Fully Mine a Voxel",
                            ["icon"] = "T_RG_B3",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseChanceToMineVoxelInstantly_+%", 1 },
                            },
                        },
                        {
                            ["name"] = "Delving Gadget",
                            ["description"] = "Immune to Cave Sickness",
                            ["icon"] = "T_RG_B4",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BasePneumoniaResistance_%", 100 },
                            },
                        },
                    },
                },
            },
        },
        {
            ["id"] = "Black_Wolf",
            ["name"] = "Frontier Revolver",
            ["description"] = "A Prototype Upgradeable Revolver created via studying of the Black Wolf.",
            ["flavor"] = "Someone at Norex was a fan of old westerns.",
            ["picture"] = "T_WEAPON_INFO_BR",
            ["background"] = "T_NorexBasic",
            ["shop_background"] = "T_NorexBasic",
            ["cost"] = {
                { "Licence", 1 },
            },
            ["stats"] = {
                { ["label"] = "Health", ["kind"] = "number", ["base"] = 35000 },
                { ["label"] = "Fire Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BaseFireDamage_+", ["percent"] = "BaseFireDamage_+%" },
                { ["label"] = "Frost Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BaseFrostDamage_+", ["percent"] = "BaseFrostDamage_+%" },
                { ["label"] = "Poison Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BasePoisonDamage_+", ["percent"] = "BasePoisonDamage_+%" },
                { ["label"] = "Ammo Capacity", ["kind"] = "number", ["base"] = 6, ["flat"] = "BaseAmmoCapacity_+" },
                { ["label"] = "Rate of Fire", ["kind"] = "per minute", ["base"] = 80, ["percent"] = "BaseRateOfFirePerMinute_+%" },
                { ["label"] = "Reload Speed", ["kind"] = "seconds", ["base"] = 3.75, ["divide"] = "BaseReloadSpeed_+%" },
                { ["label"] = "Item Weight", ["kind"] = "weight", ["base"] = 2500, ["flat"] = "BaseWeight_+" },
                { ["label"] = "Launch Force", ["kind"] = "number", ["base"] = 600 },
            },
            ["effects"] = {
                { "WeaponDamage", 50 },
                { "BaseCriticalDamage_+%", 25 },
            },
            ["slots"] = {
                {
                    ["at"] = { 420, -560 },
                    ["bend"] = { 140, -560 },
                    ["pin"] = { 140, -250 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Optimized Barrel",
                            ["description"] = "Chance to Not Consume Ammo",
                            ["icon"] = "T_BW_BB",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseChanceToNotConsumeAmmo_%", 20 },
                            },
                        },
                        {
                            ["name"] = "Serrated Barrel",
                            ["description"] = "Cause Bleed and Wound on Hit",
                            ["icon"] = "T_BW_BC",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseAttacksCauseBleed_%", 33 },
                                { "BaseAttacksCauseWound_%", 33 },
                            },
                        },
                        {
                            ["name"] = "Binding Barrel",
                            ["description"] = "Cause Immobilise on Hit",
                            ["icon"] = "T_BW_BD",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseAttacksCauseImmobilise_%", 15 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { -400, -600 },
                    ["bend"] = { -400, -200 },
                    ["pin"] = { -200, -200 },
                    ["upgrades"] = {
                        {
                            ["name"] = "High-impact Chamber",
                            ["description"] = "Fewer Rounds but Greatly Increased Damage and Chance to Slow",
                            ["icon"] = "T_BW_CB",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseAmmoCapacity_+", -3 },
                                { "BaseAttacksCauseSlow_%", 75 },
                                { "BaseProjectileDamage_+%", 50 },
                                { "BaseCriticalDamage_+%", 50 },
                            },
                        },
                        {
                            ["name"] = "Accelerated Chamber",
                            ["description"] = "Fewer Rounds but Increased Fire Rate, Damage and Chance to Reduce Physical Resistance",
                            ["icon"] = "T_BW_CC",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseAmmoCapacity_+", -2 },
                                { "BaseRateOfFirePerMinute_+%", 20 },
                                { "BaseAttacksCauseVulnerable_%", 25 },
                                { "BaseProjectileDamage_+%", 20 },
                            },
                        },
                        {
                            ["name"] = "Combustive chamber",
                            ["description"] = "Increased Fire Rate and a Chance to Cause Burn",
                            ["icon"] = "T_BW_CD",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseRateOfFirePerMinute_+%", 33 },
                                { "BaseAttacksCauseBurn_%", 10 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { 200, 200 },
                    ["bend"] = { -167, 200 },
                    ["pin"] = { -167, 78 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Amplifying Trigger",
                            ["description"] = "Increases all Fire, Electric, Cold and Poison Damage",
                            ["icon"] = "T_BW_TB",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseElementalDamage_+%", 25 },
                            },
                        },
                        {
                            ["name"] = "Impact Trigger",
                            ["description"] = "Buff yourself with Rage on Hit. A Stacking Physical Damage Buff.",
                            ["icon"] = "T_BW_TC",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseRageChance_%", 100 },
                            },
                        },
                        {
                            ["name"] = "Reflex Trigger",
                            ["description"] = "Buff yourself with Adrenaline on Hit. A Movement Speed and Stamina Buff.",
                            ["icon"] = "T_BW_TD",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseAdrenalineChance_%", 100 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { -800, 500 },
                    ["bend"] = { -800, 101 },
                    ["pin"] = { -368, 101 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Lightweight Grip",
                            ["description"] = "Run Faster and Resist Physical Damage",
                            ["icon"] = "T_BW_HB",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseMovementSpeed_+%", 10 },
                                { "BasePhysicalDamageResistance_+%", 15 },
                            },
                        },
                        {
                            ["name"] = "Tactical Grip",
                            ["description"] = "Less Threat and Increased Damage",
                            ["icon"] = "T_BW_HC",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseAnimalThreatModifier_+%", -20 },
                                { "BaseStealthDamage_+%", 30 },
                            },
                        },
                        {
                            ["name"] = "Reinforced Grip",
                            ["description"] = "Increase Projectile Damage",
                            ["icon"] = "T_BW_HD",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseProjectileDamage_+%", 25 },
                            },
                        },
                    },
                },
            },
        },
        {
            ["id"] = "Scorpion",
            ["name"] = "Kinetic Rifle",
            ["description"] = "A Prototype Upgradeable Rifle created via studying of the Giant Scorpion.",
            ["flavor"] = "How did Norex turn a Scorpion into a Rifle? You know what, I don't wanna know.",
            ["picture"] = "T_WEAPON_INFO_SR",
            ["background"] = "T_NorexBasic",
            ["shop_background"] = "T_NorexBasic",
            ["cost"] = {
                { "Licence", 1 },
            },
            ["stats"] = {
                { ["label"] = "Health", ["kind"] = "number", ["base"] = 35000 },
                { ["label"] = "Fire Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BaseFireDamage_+", ["percent"] = "BaseFireDamage_+%" },
                { ["label"] = "Frost Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BaseFrostDamage_+", ["percent"] = "BaseFrostDamage_+%" },
                { ["label"] = "Poison Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BasePoisonDamage_+", ["percent"] = "BasePoisonDamage_+%" },
                { ["label"] = "Ammo Capacity", ["kind"] = "number", ["base"] = 6, ["flat"] = "BaseAmmoCapacity_+" },
                { ["label"] = "Rate of Fire", ["kind"] = "per minute", ["base"] = 85, ["percent"] = "BaseRateOfFirePerMinute_+%" },
                { ["label"] = "Reload Speed", ["kind"] = "seconds", ["base"] = 3, ["divide"] = "BaseReloadSpeed_+%" },
                { ["label"] = "Item Weight", ["kind"] = "weight", ["base"] = 5000, ["flat"] = "BaseWeight_+" },
                { ["label"] = "Launch Force", ["kind"] = "number", ["base"] = 600 },
            },
            ["effects"] = {},
            ["slots"] = {
                {
                    ["at"] = { 420, -720 },
                    ["bend"] = { 369, -720 },
                    ["pin"] = { 369, -272 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Focusing Barrel",
                            ["description"] = "Shots have a Chance to Mark the Target, Increasing Damage from the next hit",
                            ["icon"] = "T_SR_BB",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseAttacksCauseMarkedTarget_%", 50 },
                            },
                        },
                        {
                            ["name"] = "Bounce Barrel",
                            ["description"] = "Bullets Ricochet off Surfaces and Targets",
                            ["icon"] = "T_SR_BC",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseProjectileRicochetCount_+", 3 },
                            },
                        },
                        {
                            ["name"] = "Homing Barrel",
                            ["description"] = "Smart Targeting Allows Projectiles to Home in on Targets",
                            ["icon"] = "T_SR_BD",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseBulletHomingBehaviourEnabled_?", 1 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { 300, 300 },
                    ["bend"] = { 300, -29 },
                    ["pin"] = { 136, -29 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Miasma Infuser",
                            ["description"] = "Adds Poison Damage and a Chance to Inflict Miasma",
                            ["icon"] = "T_SR_CB",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BasePoisonDamage_+", 50 },
                                { "BaseAttacksCauseMiasma_%", 5 },
                            },
                        },
                        {
                            ["name"] = "Fire Infuser",
                            ["description"] = "Adds Fire Damage and a Chance to Inflict Burn",
                            ["icon"] = "T_SR_CC",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseFireDamage_+", 50 },
                                { "BaseAttacksCauseBurn_%", 5 },
                            },
                        },
                        {
                            ["name"] = "Frost Infuser",
                            ["description"] = "Adds Frost Damage and a Chance to Inflict Freeze",
                            ["icon"] = "T_SR_CD",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseFrostDamage_+", 50 },
                                { "BaseAttacksCauseFreeze_%", 5 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { -100, 500 },
                    ["bend"] = { -4, 500 },
                    ["pin"] = { -4, -188 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Heavy Magazine",
                            ["description"] = "Lower Capacity but Hits Harder",
                            ["icon"] = "T_SR_MB",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseAmmoCapacity_+", -3 },
                                { "BaseProjectileDamage_+%", 25 },
                                { "BaseCriticalDamage_+%", 50 },
                                { "BaseHardenedPointDamage_+%", 50 },
                            },
                        },
                        {
                            ["name"] = "Agile Magazine",
                            ["description"] = "Increase to Reload Speed and Damage",
                            ["icon"] = "T_SR_MC",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseReloadSpeed_+%", 25 },
                                { "BaseProjectileDamage_+%", 10 },
                            },
                        },
                        {
                            ["name"] = "Loaded Magazine",
                            ["description"] = "More Capacity but Less Reload Speed",
                            ["icon"] = "T_SR_MD",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseAmmoCapacity_+", 6 },
                                { "BaseReloadSpeed_+%", -25 },
                                { "BaseRateOfFirePerMinute_+%", 10 },
                                { "BaseProjectileDamage_+%", -10 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { -800, -400 },
                    ["bend"] = { -800, 125 },
                    ["pin"] = { -634, 125 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Stacking Stock",
                            ["description"] = "Chance to Inflict a Vulnerable Debuff, Increasing Damage Taken on Targets",
                            ["icon"] = "T_SR_SB",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseAttacksCauseVulnerable_%", 25 },
                            },
                        },
                        {
                            ["name"] = "Lucky Stock",
                            ["description"] = "Chance to Not Consume Ammo",
                            ["icon"] = "T_SR_SC",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseChanceToNotConsumeAmmo_%", 25 },
                            },
                        },
                        {
                            ["name"] = "Precision Stock",
                            ["description"] = "Hit Weak and Strong Points Harder",
                            ["icon"] = "T_SR_SD",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseCriticalDamage_+%", 25 },
                                { "BaseHardenedPointDamage_+%", 25 },
                            },
                        },
                    },
                },
            },
        },
        {
            ["id"] = "Sandworm",
            ["name"] = "Javelin Launcher",
            ["description"] = "A Prototype Upgradeable Javelin Launcher created via studying of the Sandworm.",
            ["flavor"] = "Norex knows we need to carry these things, right?",
            ["picture"] = "T_WEAPON_INFO_SC",
            ["background"] = "T_NorexBasic",
            ["shop_background"] = "T_NorexBasic",
            ["cost"] = {
                { "Licence", 1 },
            },
            ["stats"] = {
                { ["label"] = "Health", ["kind"] = "number", ["base"] = 20000 },
                { ["label"] = "Fire Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BaseFireDamage_+", ["percent"] = "BaseFireDamage_+%" },
                { ["label"] = "Frost Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BaseFrostDamage_+", ["percent"] = "BaseFrostDamage_+%" },
                { ["label"] = "Poison Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BasePoisonDamage_+", ["percent"] = "BasePoisonDamage_+%" },
                { ["label"] = "Ammo Capacity", ["kind"] = "number", ["base"] = 1, ["flat"] = "BaseAmmoCapacity_+" },
                { ["label"] = "Rate of Fire", ["kind"] = "per minute", ["base"] = 120, ["percent"] = "BaseRateOfFirePerMinute_+%" },
                { ["label"] = "Reload Speed", ["kind"] = "seconds", ["base"] = 4.5, ["divide"] = "BaseReloadSpeed_+%" },
                { ["label"] = "Item Weight", ["kind"] = "weight", ["base"] = 15000, ["flat"] = "BaseWeight_+" },
                { ["label"] = "Launch Force", ["kind"] = "number", ["base"] = 5000 },
            },
            ["effects"] = {
                { "WeaponDamage", 25 },
                { "BaseHardenedPointPenetration_%", 50 },
                { "BaseMovementSpeedWhileReloading_+%", -50 },
                { "BaseMovementSpeed_+%", -10 },
            },
            ["slots"] = {
                {
                    ["at"] = { 660, 300 },
                    ["bend"] = { 485, 300 },
                    ["pin"] = { 485, -225 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Rending Rail",
                            ["description"] = "Increased Damage and Reload Speed, and Causes Bleed",
                            ["icon"] = "T_SW_BB",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseAttacksCauseBleed_%", 100 },
                                { "BaseProjectileDamage_+%", 25 },
                                { "BaseReloadSpeed_+%", 25 },
                            },
                        },
                        {
                            ["name"] = "Corrosive Rail",
                            ["description"] = "Infuses Projectiles to Poison Damage and Chance to Inflict a Poison Debuff",
                            ["icon"] = "T_SW_BC",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BasePoisonDamage_+", 100 },
                                { "BaseAttacksCausePoison_%", 100 },
                                { "BasePoisonDamage_+%", 50 },
                            },
                        },
                        {
                            ["name"] = "Miasmic Rail",
                            ["description"] = "Creates a Toxic Cloud at Hit Location, Weakening and Damaging Enemies over time.",
                            ["icon"] = "T_SW_BD",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseChanceSandwormCrossbowSpawnsToxicGas_%", 100 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { 0, 200 },
                    ["bend"] = { 150, 200 },
                    ["pin"] = { 150, -180 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Reinforced Attachment",
                            ["description"] = "Increases Projectile Damage",
                            ["icon"] = "T_SW_AD",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseProjectileDamage_+%", 25 },
                            },
                        },
                        {
                            ["name"] = "Piercing Attachment",
                            ["description"] = "Hardened Point Penetration and Extra Damage",
                            ["icon"] = "T_SW_AB",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseHardenedPointPenetration_%", 100 },
                                { "BaseHardenedPointDamage_+%", 50 },
                            },
                        },
                        {
                            ["name"] = "Streamlined Attachment",
                            ["description"] = "Increases Reload Speed",
                            ["icon"] = "T_SW_AC",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseReloadSpeed_+%", 33 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { -500, 600 },
                    ["bend"] = { -300, 600 },
                    ["pin"] = { -300, -50 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Impaling Launcher",
                            ["description"] = "Pin Enemies to the Spot",
                            ["icon"] = "T_SW_LA",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseAttacksCauseImmobilise_%", 100 },
                            },
                        },
                        {
                            ["name"] = "Precise Launcher",
                            ["description"] = "Critical Damage Boost",
                            ["icon"] = "T_SW_LC",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseCriticalDamage_+%", 100 },
                            },
                        },
                        {
                            ["name"] = "Heavy Launcher",
                            ["description"] = "Increase the Raw Damage of the Launcher",
                            ["icon"] = "T_SW_LD",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseProjectileDamage_+%", 50 },
                                { "BaseProjectileSpeed_+%", 10 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { -960, -400 },
                    ["bend"] = { -700, -400 },
                    ["pin"] = { -700, 80 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Farsight Stock",
                            ["description"] = "Increased Zoom and Accuracy when Aiming",
                            ["icon"] = "T_SW_SB",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseAimDownSightsZoom_+%", 20 },
                                { "BaseAimDownSightsSpeed_+%", -10 },
                                { "BaseProjectileAimingSpreadHorizontal_+", -15 },
                                { "BaseProjectileAimingSpreadVertical_+", -15 },
                            },
                        },
                        {
                            ["name"] = "Lightweight Stock",
                            ["description"] = "Reduced Movement Penalties",
                            ["icon"] = "T_SW_SC",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseMovementSpeed_+%", 5 },
                                { "BaseMovementSpeedWhileReloading_+%", 30 },
                            },
                        },
                        {
                            ["name"] = "Signal Stock",
                            ["description"] = "Shows Bosses on Map and Highlights Shot Javelins",
                            ["icon"] = "T_SW_SD",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "MapCanSeeWorldBosses_?", 1 },
                                { "HighlightShotProjectile_?", 1 },
                                { "BaseChanceProjectilesBreak_%", -5 },
                            },
                        },
                    },
                },
            },
        },
        {
            ["id"] = "Lava_Hunter",
            ["name"] = "Heavy Flamethrower",
            ["description"] = "A Prototype Upgradeable Flamethrower created via studying of the Lava Hunter.",
            ["flavor"] = "Norex just wants to watch the world burn.",
            ["picture"] = "T_WEAPON_INFO_LF",
            ["background"] = "T_NorexBasic",
            ["shop_background"] = "T_NorexBasic",
            ["cost"] = {
                { "Licence", 1 },
            },
            ["stats"] = {
                { ["label"] = "Health", ["kind"] = "number", ["base"] = 10000 },
                { ["label"] = "Fire Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BaseFireDamage_+", ["percent"] = "BaseFireDamage_+%" },
                { ["label"] = "Frost Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BaseFrostDamage_+", ["percent"] = "BaseFrostDamage_+%" },
                { ["label"] = "Poison Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BasePoisonDamage_+", ["percent"] = "BasePoisonDamage_+%" },
                { ["label"] = "Ammo Capacity", ["kind"] = "number", ["base"] = 1, ["flat"] = "BaseAmmoCapacity_+" },
                { ["label"] = "Rate of Fire", ["kind"] = "per minute", ["base"] = 60, ["percent"] = "BaseRateOfFirePerMinute_+%" },
                { ["label"] = "Reload Speed", ["kind"] = "seconds", ["base"] = 0.9, ["divide"] = "BaseReloadSpeed_+%" },
                { ["label"] = "Item Weight", ["kind"] = "weight", ["base"] = 10000, ["flat"] = "BaseWeight_+" },
                { ["label"] = "Launch Force", ["kind"] = "number", ["base"] = 600 },
            },
            ["effects"] = {
                { "BaseFireDamage_+", 25 },
                { "BaseFlamethrowerFuelUse_+", 10 },
                { "BaseFlamethrowerFlameDamageRadius_+", 44 },
            },
            ["slots"] = {
                {
                    ["at"] = { -1200, -450 },
                    ["bend"] = { -300, -450 },
                    ["pin"] = { -300, 0 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Safety Frame",
                            ["description"] = "Adds Fire Damage Resistance",
                            ["icon"] = "T_LH_CB",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseFireDamageResistance_+%", 50 },
                            },
                        },
                        {
                            ["name"] = "Lightweight Frame",
                            ["description"] = "Removes Safeguards for a Lighter Weapon",
                            ["icon"] = "T_LH_CC",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseWeight_+", -5000 },
                                { "BaseMovementSpeed_+%", 5 },
                            },
                        },
                        {
                            ["name"] = "Sturdy Frame",
                            ["description"] = "Sturdy Material that Reduces Degradation when Firing",
                            ["icon"] = "T_LH_CD",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseItemWear_+%", -25 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { 300, 350 },
                    ["bend"] = { -125, 350 },
                    ["pin"] = { -125, 111 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Searing Tank",
                            ["description"] = "Modified Biofuel Creates Searing Heat",
                            ["icon"] = "T_LH_FB",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseFireDamage_+%", 20 },
                            },
                        },
                        {
                            ["name"] = "Flaring Tank",
                            ["description"] = "Superheated Biofuel Causes Lingering Burn Effects",
                            ["icon"] = "T_LH_FC",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseAttacksCauseBurn_%", 25 },
                            },
                        },
                        {
                            ["name"] = "Efficient Tank",
                            ["description"] = "Consumes Biofuel in Parallel to Increase Efficiency",
                            ["icon"] = "T_LH_FD",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseFlamethrowerFuelUse_+%", -25 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { 700, 0 },
                    ["bend"] = { 416, 0 },
                    ["pin"] = { 416, 69 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Charged Injector",
                            ["description"] = "Adds Alternate Fire to Shoot Fireballs.",
                            ["icon"] = "T_LH_IB",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "CanUseAlternateFireFlamethrowerFireball_?", 1 },
                                { "BaseAlternateFlameThrowerFuelUse_+", 350 },
                                { "BaseExplosiveDamage_+", 350 },
                                { "BaseExplosiveDamageRadius_+", 300 },
                            },
                        },
                        {
                            ["name"] = "Persistent Injector",
                            ["description"] = "A Compression Injector which Leaves Persistent Pools of Fire on the Ground",
                            ["icon"] = "T_LH_IC",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseChanceFlamethrowerSpawnsLavaPuddle_%", 20 },
                            },
                        },
                        {
                            ["name"] = "Burst Injector",
                            ["description"] = "Adds Alternate Fire which Triggers a Fire Burst Around the user",
                            ["icon"] = "T_LH_ID",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "CanUseAlternateFireFlamethrowerBurst_?", 1 },
                                { "BaseAlternateFlameThrowerFuelUse_+", 450 },
                                { "BaseExplosiveDamage_+", 350 },
                                { "BaseExplosiveDamageRadius_+", 500 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { 400, -800 },
                    ["bend"] = { 346, -800 },
                    ["pin"] = { 346, -85 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Ignition Nozzle",
                            ["description"] = "A more Intense Flame that can Burn through Resistances",
                            ["icon"] = "T_LH_NB",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseAttacksCausePyrophobia_%", 10 },
                                { "BaseFlamethrowerRange_+%", -10 },
                            },
                        },
                        {
                            ["name"] = "Splitting Nozzle",
                            ["description"] = "Shoots an additional stream of Flame",
                            ["icon"] = "T_LH_NC",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "FlamethrowerHasSplitter_?", 1 },
                                { "BaseFlamethrowerFlameDamageRadius_+%", 25 },
                            },
                        },
                        {
                            ["name"] = "Lengthened Nozzle",
                            ["description"] = "Streamlined Nozzle which Increases Range",
                            ["icon"] = "T_LH_ND",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseFlamethrowerRange_+%", 25 },
                            },
                        },
                    },
                },
            },
        },
        {
            ["id"] = "Ape",
            ["name"] = "Biotech Maul",
            ["description"] = "A Prototype Upgradeable Club created via studying of the Garganutan.",
            ["flavor"] = "An Ape Club? Real original, Norex",
            ["picture"] = "T_GH_UI_WPN_GARGANUTAN",
            ["background"] = "T_NorexBasic",
            ["shop_background"] = "T_NorexBasic",
            ["cost"] = {
                { "Licence", 1 },
            },
            ["stats"] = {
                { ["label"] = "Health", ["kind"] = "number", ["base"] = 25000 },
                { ["label"] = "Melee Damage", ["kind"] = "number", ["base"] = 130, ["flat"] = "BaseMeleeDamage_+", ["percent"] = "BaseMeleeDamage_+%" },
                { ["label"] = "Felling Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BaseFellingDamage_+", ["percent"] = "BaseFellingDamage_+%" },
                { ["label"] = "Fire Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BaseFireDamage_+", ["percent"] = "BaseFireDamage_+%" },
                { ["label"] = "Frost Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BaseFrostDamage_+", ["percent"] = "BaseFrostDamage_+%" },
                { ["label"] = "Poison Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BasePoisonDamage_+", ["percent"] = "BasePoisonDamage_+%" },
                { ["label"] = "Item Weight", ["kind"] = "weight", ["base"] = 12000, ["flat"] = "BaseWeight_+" },
            },
            ["effects"] = {
                { "IceSledgeHammerSweep_?", 1 },
                { "ApeClubSlamAttack_?", 1 },
            },
            ["slots"] = {
                {
                    ["at"] = { 640, -720 },
                    ["bend"] = { 557, -720 },
                    ["pin"] = { 557, -375 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Balanced Plates",
                            ["description"] = "Stamina Regeneration and Swing Cost Reduction",
                            ["icon"] = "T_AC_P2",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseStaminaRegen_+%", 100 },
                                { "BaseStaminaConsumed_+%", -25 },
                                { "BaseMovementSpeed_+%", 5 },
                            },
                        },
                        {
                            ["name"] = "Lightweight Plates",
                            ["description"] = "A Lighter Head which reduces attack but drastically increases swing speed.",
                            ["icon"] = "T_AC_P3",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseAttackSpeed_+%", 45 },
                                { "BaseMeleeDamage_+", -30 },
                                { "BaseItemWear_+%", -30 },
                            },
                        },
                        {
                            ["name"] = "Weighted Plates",
                            ["description"] = "A Heavier Head which Deals more Damage, but is slower to swing.",
                            ["icon"] = "T_AC_P4",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseAttackSpeed_+%", -25 },
                                { "BaseMeleeDamage_+", 50 },
                                { "BaseAttacksCauseBluntTrauma_%", 20 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { 560, 420 },
                    ["bend"] = { 400, 420 },
                    ["pin"] = { 400, -320 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Sustaining Core",
                            ["description"] = "Increase Health Regen on Attacks",
                            ["icon"] = "T_AC_M2",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseEnduranceChance_%", 100 },
                            },
                        },
                        {
                            ["name"] = "Breaching Core",
                            ["description"] = "Additional Damage to Armor",
                            ["icon"] = "T_AC_M3",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseArmorDamageModifier_+%", 200 },
                            },
                        },
                        {
                            ["name"] = "Tactical Core",
                            ["description"] = "Chance to Deal Double Damage on Hit",
                            ["icon"] = "T_AC_M4",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseChanceToDealDoubleDamage_%", 25 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { -600, -100 },
                    ["bend"] = { -600, -240 },
                    ["pin"] = { 230, -240 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Crushing Reinforcement",
                            ["description"] = "Attacks Cause Vulnerable and Bleed",
                            ["icon"] = "T_AC_A2",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseAttacksCauseVulnerable_%", 100 },
                                { "BaseAttacksCauseBleed_%", 50 },
                            },
                        },
                        {
                            ["name"] = "Restraining Reinforcement",
                            ["description"] = "Chance to Immobilize the Target",
                            ["icon"] = "T_AC_A3",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseAttacksCauseImmobilise_%", 30 },
                            },
                        },
                        {
                            ["name"] = "Forceful Reinforcement",
                            ["description"] = "Raw Damage and Critical Hit Increase",
                            ["icon"] = "T_AC_A4",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseCriticalDamage_+%", 50 },
                                { "BaseMeleeDamage_+%", 35 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { -1200, -400 },
                    ["bend"] = { -788, -400 },
                    ["pin"] = { -788, 317 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Fortified Injector",
                            ["description"] = "Increased Physical Damage Resistance",
                            ["icon"] = "T_AC_I2",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BasePhysicalDamageResistance_+%", 15 },
                            },
                        },
                        {
                            ["name"] = "Resolute Injector",
                            ["description"] = "Chance to Resist Wounds, Deep Wounds and Hemorrhage",
                            ["icon"] = "T_AC_I3",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseWoundResistance_%", 75 },
                                { "BaseDeepWoundResistance_%", 75 },
                                { "BaseHemorrhageResistance_%", 75 },
                                { "BaseBleedResistance_%", 75 },
                            },
                        },
                        {
                            ["name"] = "Crippling Injector",
                            ["description"] = "Chance to Slow Target on Hit",
                            ["icon"] = "T_AC_I4",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseAttacksCauseSlow_%", 100 },
                            },
                        },
                    },
                },
            },
        },
        {
            ["id"] = "Sandwyrm_Chainsaw",
            ["name"] = "Timber Extraction Unit",
            ["description"] = "A Prototype Upgradeable Saw created via studying of the Sandwyrm Queen. Requires Sawblades to operate.",
            ["flavor"] = "Engineered for sustained high-RPM operation.",
            ["picture"] = "T_GHBIOLAB_UI_WPN_CHAINSAW",
            ["background"] = "T_NorexBasic",
            ["shop_background"] = "T_NorexBasic",
            ["cost"] = {
                { "Licence", 1 },
            },
            ["stats"] = {
                { ["label"] = "Health", ["kind"] = "number", ["base"] = 50000 },
                { ["label"] = "Melee Damage", ["kind"] = "number", ["base"] = 40, ["flat"] = "BaseMeleeDamage_+", ["percent"] = "BaseMeleeDamage_+%" },
                { ["label"] = "Felling Damage", ["kind"] = "number", ["base"] = 75, ["flat"] = "BaseFellingDamage_+", ["percent"] = "BaseFellingDamage_+%" },
                { ["label"] = "Fire Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BaseFireDamage_+", ["percent"] = "BaseFireDamage_+%" },
                { ["label"] = "Frost Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BaseFrostDamage_+", ["percent"] = "BaseFrostDamage_+%" },
                { ["label"] = "Poison Damage", ["kind"] = "number", ["base"] = 0, ["flat"] = "BasePoisonDamage_+", ["percent"] = "BasePoisonDamage_+%" },
                { ["label"] = "Ammo Capacity", ["kind"] = "number", ["base"] = 1, ["flat"] = "BaseAmmoCapacity_+" },
                { ["label"] = "Rate of Fire", ["kind"] = "per minute", ["base"] = 60, ["percent"] = "BaseRateOfFirePerMinute_+%" },
                { ["label"] = "Reload Speed", ["kind"] = "seconds", ["base"] = 1.88, ["divide"] = "BaseReloadSpeed_+%" },
                { ["label"] = "Item Weight", ["kind"] = "weight", ["base"] = 12000, ["flat"] = "BaseWeight_+" },
                { ["label"] = "Launch Force", ["kind"] = "number", ["base"] = 3000 },
            },
            ["effects"] = {
                { "BaseRefinedOilConsumedPerSecond_+", 30 },
                { "BaseIndustrialToolActionsPerMinute_+", 540 },
                { "BaseChainsawDurabilityUseAlternateFire_+", 750 },
                { "BaseChainsawFuelUseAlternateFire_+", 75 },
                { "BaseScreenshakeMultiplier_+", 100 },
                { "IsWeakPointHitDisabled_?", 1 },
            },
            ["slots"] = {
                {
                    ["at"] = { 300, 500 },
                    ["bend"] = { 30, 500 },
                    ["pin"] = { 30, 120 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Refined Drive",
                            ["description"] = "Chance to Gather Refined Wood",
                            ["icon"] = "T_ITEM_LegendaryChainsaw_Drive_A",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseFellingRefinedWoodChance_%", 75 },
                                { "BaseFellingRefinedWoodConversion_%", 50 },
                            },
                        },
                        {
                            ["name"] = "Optic Drive",
                            ["description"] = "Highlight Tree Pieces",
                            ["icon"] = "T_ITEM_LegendaryChainsaw_Drive_B",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "FellingHighlightsWoodPieces_?", 1 },
                            },
                        },
                        {
                            ["name"] = "Lightened Drive",
                            ["description"] = "Reduced Weight and Increased Movement Speed",
                            ["icon"] = "T_ITEM_LegendaryChainsaw_Drive_C",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseWeight_+", -5000 },
                                { "BaseMovementSpeed_+%", 10 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { 400, -800 },
                    ["bend"] = { 19, -800 },
                    ["pin"] = { 19, -375 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Stabilization Handle",
                            ["description"] = "Reduced Wear and Vibration. Increased Critical Damage.",
                            ["icon"] = "T_ITEM_LegendaryChainsaw_Handle_A",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseItemWear_+%", -25 },
                                { "BaseCriticalDamage_+%", 25 },
                                { "BaseScreenshakeMultiplier_+", -75 },
                            },
                        },
                        {
                            ["name"] = "Protective Handle",
                            ["description"] = "Increased Collision and Physical Damage Resistance",
                            ["icon"] = "T_ITEM_LegendaryChainsaw_Handle_B",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseCollisionDamageResistance_+%", 50 },
                                { "BasePhysicalDamageResistance_+%", 25 },
                            },
                        },
                        {
                            ["name"] = "Hollow Handle",
                            ["description"] = "Increased Fuel Capacity and Durability",
                            ["icon"] = "T_ITEM_LegendaryChainsaw_Handle_C",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseFillableResource_+", 1000 },
                                { "BaseMaximumHealth_+%", 25 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { -1000, 250 },
                    ["bend"] = { -1000, -180 },
                    ["pin"] = { -300, -180 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Skinning Motor",
                            ["description"] = "Allows Skinning of All Creatures",
                            ["icon"] = "T_ITEM_LegendaryChainsaw_Motor_A",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseSkinningRewards_%", 100 },
                                { "BaseSkinningSpeed_+%", 50 },
                            },
                        },
                        {
                            ["name"] = "Expanded Motor",
                            ["description"] = "Automatically Pickup Chopped Wood",
                            ["icon"] = "T_ITEM_LegendaryChainsaw_Motor_B",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "AutomaticWoodCollectionOnHarvest_?", 1 },
                            },
                        },
                        {
                            ["name"] = "Refined Motor",
                            ["description"] = "Increases Wood Yield",
                            ["icon"] = "T_ITEM_LegendaryChainsaw_Motor_C",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseFellingRewards_+%", 25 },
                            },
                        },
                    },
                },
                {
                    ["at"] = { 900, -600 },
                    ["bend"] = { 900, -85 },
                    ["pin"] = { 509, -85 },
                    ["upgrades"] = {
                        {
                            ["name"] = "Piercing Blade",
                            ["description"] = "Blades will now Pierce when Fired",
                            ["icon"] = "T_ITEM_LegendaryChainsaw_Blade_A_Combined",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseProjectilePierceCount_+", 1 },
                            },
                        },
                        {
                            ["name"] = "Diamond Blade",
                            ["description"] = "Felling and Physical Damage Increase",
                            ["icon"] = "T_ITEM_LegendaryChainsaw_Blade_B_Combined",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseFellingDamage_+", 25 },
                                { "BasePhysicalDamage_+", 50 },
                            },
                        },
                        {
                            ["name"] = "Serrated Blade",
                            ["description"] = "Increased Hardpoint Damage and Bleed Chance",
                            ["icon"] = "T_ITEM_LegendaryChainsaw_Blade_C_Combined",
                            ["cost"] = {
                                { "Biomass", 20 },
                            },
                            ["effects"] = {
                                { "BaseHardenedPointDamage_+%", 50 },
                                { "BaseAttacksCauseBleed_%", 10 },
                            },
                        },
                    },
                },
            },
        },
    },
}
