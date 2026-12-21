# Indicators and crime types

Generated automatically by `python -m police_reports docs` from the database — do not edit by hand.

Every crime type found in the reports, grouped, with the period in which it occurs and the number of reports that give a value for it. A type with a *parent* is a narrower wording of the parent type: use the parent (`v_crime_series`) for long series. Names follow the official English versions of the reports where they exist.

## Measures

| measure | name | description |
|---|---|---|
| registered | Registered | Cases registered in the period (stated only for some types, mostly in 2013-2017: "N cases registered, of which M solved") |
| solved | Solved (detected) | Cases solved (detected) in the period, excluding crimes committed earlier (Armenian "բացահայտվել է"; English versions of the reports say "solved" or "detected") |
| solved_prev | Solved, committed earlier | Crimes committed before the period that were solved in the period |
| count | Count | Number of persons, accidents or casualties |

## Totals, persons and road traffic accidents

| indicator_code | name | unit | first | last | reports |
|---|---|---|---|---|---|
| `total.all.solved` | All crimes: solved (detected) | cases | 2015-03-31 | 2026-07-20 | 2011 |
| `total.all.solved_prev` | All crimes: solved, committed earlier | cases | 2019-03-28 | 2026-07-20 | 1707 |
| `persons.wanted_found.count` | Wanted persons found | persons | 2015-05-01 | 2026-07-20 | 1862 |
| `persons.wanted_surrendered.count` | Wanted persons who surrendered voluntarily | persons | 2018-08-07 | 2026-07-20 | 1218 |
| `persons.missing_found.count` | Missing persons found | persons | 2018-08-10 | 2026-07-20 | 1057 |
| `rta.accidents.count` | Road traffic accidents | accidents | 2013-06-04 | 2026-07-20 | 3146 |
| `rta.killed.count` | Persons killed in road traffic accidents | persons | 2013-06-05 | 2026-07-20 | 1654 |
| `rta.injured.count` | Persons injured in road traffic accidents | persons | 2013-06-04 | 2026-07-20 | 3143 |

## Crimes against life and health

| code | name | parent | first | last | reports | wordings |
|---|---|---|---|---|---|---|
| `murder_attempt` | Attempted murder |  | 2013-07-12 | 2026-07-17 | 322 | 1 |
| `murder_preparation` | Preparation of murder |  | 2019-03-14 | 2026-07-01 | 21 | 2 |
| `murder_threat` | Threat of murder | `threat` | 2018-08-01 | 2023-02-06 | 575 | 1 |
| `murder` | Murder |  | 2013-06-10 | 2026-03-10 | 468 | 1 |
| `negligent_homicide` | Causing death by negligence |  | 2018-11-29 | 2025-01-14 | 15 | 2 |
| `bodily_injury_fatal` | Bodily injury resulting in death | `bodily_injury` | 2013-07-31 | 2025-01-15 | 60 | 3 |
| `negligent_injury` | Bodily injury by negligence |  | 2019-11-28 | 2024-10-03 | 22 | 6 |
| `bodily_injury` | Infliction of bodily injury |  | 2013-06-04 | 2026-07-20 | 3120 | 8 |
| `beating` | Battery (beating) | `physical_violence` | 2018-08-01 | 2023-01-09 | 651 | 1 |
| `physical_violence` | Physical violence (physical abuse) |  | 2022-07-08 | 2026-07-20 | 890 | 2 |
| `psychological_violence` | Psychological violence (mental abuse) |  | 2022-07-15 | 2026-07-20 | 835 | 3 |
| `torture` | Torture (causing severe pain or suffering) |  | 2018-12-14 | 2026-07-15 | 256 | 12 |
| `threat` | Threat (to health or property) |  | 2018-07-31 | 2023-11-08 | 123 | 9 |
| `kidnapping` | Kidnapping (abduction) |  | 2014-04-25 | 2026-06-22 | 826 | 5 |
| `unlawful_detention` | Unlawful deprivation of liberty |  | 2018-08-01 | 2026-07-20 | 198 | 6 |
| `incitement_to_suicide` | Driving to suicide |  | 2018-12-12 | 2026-06-15 | 82 | 2 |
| `stalking` | Stalking |  | 2024-08-21 | 2026-07-20 | 93 | 2 |
| `grave_insult` | Grave insult |  | 2021-09-13 | 2022-07-01 | 172 | 2 |
| `forced_abortion` | Coercion to abortion |  | 2022-08-29 | 2025-04-08 | 3 | 1 |
| `std_infection` | Infecting with a sexually transmitted disease or HIV |  | 2022-07-20 | 2024-05-08 | 4 | 2 |
| `leaving_in_danger` | Leaving in danger, failure to assist |  | 2020-11-19 | 2025-01-14 | 6 | 1 |

## Sexual crimes and exploitation

| code | name | parent | first | last | reports | wordings |
|---|---|---|---|---|---|---|
| `rape` | Rape |  | 2014-04-26 | 2023-01-19 | 224 | 3 |
| `sex_with_minor` | Sexual intercourse or sexual acts with a person under 16 |  | 2018-09-10 | 2026-06-08 | 191 | 16 |
| `debauchery` | Lewd acts (with a minor) |  | 2018-07-31 | 2026-07-20 | 117 | 9 |
| `sexual_violence` | Violent acts of a sexual nature |  | 2018-08-02 | 2026-04-22 | 247 | 6 |
| `sexual_coercion` | Coercion into sexual acts |  | 2018-09-24 | 2026-04-30 | 53 | 7 |
| `pimping` | Pimping (facilitation of prostitution) |  | 2014-10-31 | 2026-07-03 | 57 | 3 |
| `pornography` | Production or distribution of pornographic materials |  | 2018-08-06 | 2026-04-28 | 49 | 9 |
| `trafficking` | Human trafficking or exploitation |  | 2015-07-29 | 2026-07-20 | 117 | 6 |
| `sexual_other` | Other sexual crimes (not classified) |  | 2018-04-13 | 2025-01-27 | 71 | 55 |

## Crimes against the family and children

| code | name | parent | first | last | reports | wordings |
|---|---|---|---|---|---|---|
| `domestic_violence` | Domestic violence |  | 2018-10-08 | 2024-08-07 | 692 | 3 |
| `alimony_evasion` | Evasion of alimony (child support) |  | 2019-04-15 | 2026-07-08 | 103 | 7 |
| `obstructing_child_contact` | Obstructing contact between a child and a parent or relative |  | 2018-11-20 | 2026-07-17 | 108 | 7 |
| `child_separation` | Unlawful separation of a child from parents |  | 2018-09-07 | 2025-04-03 | 34 | 3 |
| `child_neglect` | Failure to fulfil duties of care for a child |  | 2019-05-02 | 2026-07-20 | 162 | 32 |
| `involving_minor` | Involving a minor in crime or antisocial acts |  | 2019-10-25 | 2026-06-24 | 16 | 7 |
| `child_sale` | Purchase or sale of a child |  | 2018-09-28 | 2024-03-26 | 20 | 7 |
| `protective_order_violation` | Non-compliance with an urgent intervention or protection order |  | 2018-09-20 | 2026-07-20 | 313 | 38 |
| `family_other` | Other crimes against the family and children (not classified) |  | 2018-08-22 | 2026-05-18 | 89 | 69 |

## Crimes against property

| code | name | parent | first | last | reports | wordings |
|---|---|---|---|---|---|---|
| `theft_personal` | Theft of personal property | `theft` | 2018-03-19 | 2026-07-20 | 2001 | 4 |
| `theft_residential` | Residential theft (burglary) | `theft` | 2018-03-20 | 2026-07-20 | 1343 | 7 |
| `theft_state` | Theft of state or public property | `theft` | 2018-03-23 | 2026-07-10 | 520 | 6 |
| `theft_car` | Car theft | `theft` | 2023-03-30 | 2026-07-06 | 117 | 2 |
| `theft` | Theft |  | 2013-06-04 | 2025-08-25 | 1134 | 1 |
| `car_hijacking` | Unlawful taking of a vehicle (joyriding) |  | 2015-07-20 | 2023-12-05 | 304 | 3 |
| `robbery` | Robbery (open theft) |  | 2013-06-07 | 2026-07-20 | 1229 | 2 |
| `armed_robbery` | Armed robbery (brigandage) |  | 2013-06-04 | 2026-06-30 | 496 | 3 |
| `fraud` | Fraud |  | 2013-06-04 | 2026-07-20 | 3098 | 2 |
| `deception_damage` | Causing property damage by deception or abuse of trust |  | 2018-08-15 | 2026-06-29 | 62 | 12 |
| `extortion` | Extortion |  | 2013-07-10 | 2026-07-20 | 965 | 5 |
| `embezzlement` | Misappropriation or embezzlement |  | 2013-06-21 | 2026-07-20 | 2083 | 12 |
| `computer_theft` | Computer-related theft |  | 2023-03-13 | 2026-07-20 | 269 | 2 |
| `computer_crime` | Computer crime (cybercrime) |  | 2014-11-20 | 2026-02-13 | 293 | 1 |
| `negligent_property_damage` | Damage to property by negligence |  | 2018-09-17 | 2023-03-01 | 62 | 9 |
| `property_damage` | Deliberate destruction or damage of property |  | 2013-07-04 | 2026-07-20 | 1487 | 20 |
| `appropriation_of_lost_property` | Appropriation of property that left the owner's possession |  | 2022-07-26 | 2026-07-20 | 242 | 3 |
| `receiving_stolen` | Acquiring or selling property obtained by crime |  | 2018-09-20 | 2025-11-20 | 32 | 11 |
| `unlawful_use_of_property` | Unlawful use of another's property |  | 2024-03-14 | 2026-05-05 | 15 | 1 |
| `pledge_damage` | Causing damage to a pledgee |  | 2018-11-23 | 2026-06-16 | 31 | 1 |
| `illegal_utility_connection` | Illegal connection to electricity or gas networks |  | 2023-02-13 | 2024-11-21 | 5 | 4 |
| `usury` | Usury |  | 2018-09-06 | 2021-11-22 | 4 | 1 |
| `property_other` | Other crimes against property (not classified) |  | 2013-06-20 | 2026-06-24 | 155 | 113 |

## Drug-related crimes

| code | name | parent | first | last | reports | wordings |
|---|---|---|---|---|---|---|
| `drug_detection` | Detection of drugs |  | 2016-09-23 | 2026-07-20 | 2168 | 3 |
| `drug_sale` | Sale of drugs |  | 2018-07-31 | 2026-07-20 | 800 | 11 |
| `drug_possession` | Illegal circulation of drugs without intent to sell |  | 2018-11-15 | 2024-07-31 | 24 | 11 |
| `drug_smuggling` | Drug smuggling |  | 2018-09-04 | 2026-07-16 | 407 | 26 |
| `drug_cultivation` | Cultivation of plants containing drugs |  | 2018-08-07 | 2026-07-20 | 421 | 63 |
| `drug_rules_violation` | Violation of drug circulation rules |  | 2018-08-14 | 2026-06-08 | 40 | 17 |
| `drug_theft` | Theft or extortion of drugs |  | 2018-08-21 | 2026-07-07 | 11 | 6 |
| `drug_other` | Other drug-related crimes (not classified) |  | 2014-01-28 | 2026-03-16 | 135 | 100 |

## Weapons and ammunition

| code | name | parent | first | last | reports | wordings |
|---|---|---|---|---|---|---|
| `weapons_voluntary_surrender` | Voluntary surrender of weapons and ammunition |  | 2014-01-28 | 2026-07-20 | 1607 | 19 |
| `weapons_seizure` | Seizure of weapons and ammunition |  | 2015-06-19 | 2026-07-20 | 1473 | 5 |
| `weapons_detection` | Detection of weapons and ammunition |  | 2014-01-28 | 2024-09-19 | 22 | 1 |
| `cold_weapon_detection` | Detection of cold weapons (knives etc.) |  | 2018-08-06 | 2026-07-13 | 520 | 3 |
| `cold_weapon_carrying` | Carrying cold or throwing weapons |  | 2018-10-16 | 2026-07-20 | 212 | 3 |
| `weapons_theft` | Theft of weapons |  | 2018-09-19 | 2021-03-23 | 9 | 3 |
| `illegal_arms` | Illegal acquisition, possession or carrying of weapons, ammunition or explosives |  | 2016-12-23 | 2026-07-17 | 294 | 135 |

## Economic crimes

| code | name | parent | first | last | reports | wordings |
|---|---|---|---|---|---|---|
| `tax_evasion` | Tax evasion (non-payment of taxes, duties, mandatory payments) |  | 2015-04-09 | 2026-07-08 | 706 | 26 |
| `illegal_entrepreneurship` | Illegal or fictitious entrepreneurship |  | 2016-08-12 | 2026-07-20 | 408 | 7 |
| `strategic_goods_smuggling` | Smuggling of explosives, weapons or strategic goods | `smuggling` | 2019-04-08 | 2026-07-16 | 10 | 2 |
| `cash_smuggling` | Cash smuggling | `smuggling` | 2019-10-08 | 2026-07-08 | 21 | 5 |
| `smuggling` | Smuggling |  | 2013-07-12 | 2026-07-15 | 230 | 13 |
| `counterfeiting` | Counterfeiting of money |  | 2013-06-19 | 2026-07-14 | 578 | 1 |
| `money_laundering` | Money laundering |  | 2020-07-17 | 2026-07-03 | 45 | 4 |
| `deliberate_bankruptcy` | Deliberate or fictitious bankruptcy |  | 2019-02-27 | 2026-07-20 | 73 | 1 |
| `commercial_bribery` | Commercial bribery (bribery in the private sector) |  | 2018-09-03 | 2026-01-13 | 24 | 2 |
| `private_sector_abuse` | Abuse of authority by employees of commercial or other organisations |  | 2018-08-07 | 2026-06-29 | 88 | 5 |
| `unsafe_goods` | Circulation of goods or services not meeting safety requirements |  | 2019-01-16 | 2026-07-08 | 136 | 38 |
| `intellectual_property` | Infringement of intellectual property rights |  | 2018-10-04 | 2025-07-25 | 34 | 8 |
| `anticompetitive` | Anti-competitive activity |  | 2019-01-11 | 2020-12-08 | 3 | 1 |
| `financial_pyramid` | Creating or running a financial pyramid |  | 2021-03-24 | 2026-02-18 | 7 | 3 |
| `bankruptcy_misconduct` | Unlawful actions in bankruptcy |  | 2019-01-22 | 2026-06-08 | 8 | 3 |
| `procurement_abuse` | Abuses in public tenders or procurement |  | 2020-05-13 | 2026-05-07 | 12 | 7 |
| `fake_invoices` | Issuing false documents without a supply of goods or services (fictitious invoices, false documents on expenses or income) |  | 2024-02-07 | 2026-05-25 | 6 | 1 |
| `commercial_secret` | Illegal collection, use or disclosure of commercial, insurance or banking secrets |  | 2021-10-01 | 2026-07-08 | 4 | 4 |
| `consumer_deception` | Deceiving consumers |  | 2018-08-23 | 2022-03-28 | 8 | 2 |
| `excise_stamps` | Counterfeit excise stamps |  | 2022-08-29 | 2026-06-30 | 16 | 9 |

## Official misconduct and corruption

| code | name | parent | first | last | reports | wordings |
|---|---|---|---|---|---|---|
| `abuse_of_office` | Abuse of office |  | 2013-06-20 | 2026-07-20 | 1409 | 10 |
| `exceeding_authority` | Exceeding official authority |  | 2018-08-02 | 2022-12-09 | 42 | 2 |
| `official_forgery_negligence` | Official forgery or negligence |  | 2014-11-05 | 2026-07-20 | 825 | 5 |
| `bribe_taking` | Taking a bribe | `bribery` | 2018-12-05 | 2021-12-06 | 20 | 1 |
| `bribe_giving` | Giving a bribe | `bribery` | 2018-08-20 | 2026-07-16 | 35 | 2 |
| `bribe_mediation` | Mediation in bribery | `bribery` | 2018-08-13 | 2026-07-16 | 30 | 4 |
| `bribery` | Bribery |  | 2013-06-28 | 2026-02-18 | 770 | 11 |
| `illegal_remuneration` | Illegal remuneration of a public servant |  | 2018-08-01 | 2025-06-16 | 93 | 17 |
| `interference_with_official` | Interference with the activity of an official |  | 2022-07-04 | 2026-07-17 | 253 | 10 |
| `violence_against_authority` | Violence against a representative of authority |  | 2015-12-09 | 2024-05-20 | 288 | 5 |
| `official_other` | Other official misconduct (not classified) |  | 2015-11-23 | 2026-03-24 | 58 | 42 |

## Crimes against justice

| code | name | parent | first | last | reports | wordings |
|---|---|---|---|---|---|---|
| `false_terror_report` | False report of terrorism | `false_report` | 2018-08-16 | 2026-06-24 | 64 | 5 |
| `false_report` | False report of a crime |  | 2018-09-10 | 2026-07-20 | 150 | 1 |
| `court_act_nonexecution` | Non-execution of a judicial act |  | 2018-10-23 | 2026-07-20 | 202 | 13 |
| `escape` | Escape from custody or a place of detention |  | 2018-08-15 | 2026-03-02 | 41 | 30 |
| `evidence_forgery` | Falsification of evidence |  | 2018-09-20 | 2026-07-13 | 38 | 13 |
| `coercion_to_testify` | Coercion to testify |  | 2020-11-09 | 2022-06-09 | 4 | 4 |
| `false_testimony` | False testimony or false expert opinion |  | 2019-01-25 | 2026-07-13 | 26 | 2 |
| `refusal_to_testify` | Refusal to testify |  | 2020-11-09 | 2026-04-22 | 6 | 1 |
| `justice_other` | Other crimes against justice (not classified) |  | 2018-08-23 | 2026-07-16 | 154 | 73 |
| `seized_property_misconduct` | Unlawful acts in respect of property under arrest or subject to confiscation |  | 2019-04-26 | 2026-06-22 | 14 | 6 |
| `prohibited_items_in_custody` | Detainees making, acquiring or keeping prohibited items |  | 2022-08-12 | 2026-05-20 | 22 | 15 |

## Crimes against public order and security

| code | name | parent | first | last | reports | wordings |
|---|---|---|---|---|---|---|
| `hooliganism` | Hooliganism |  | 2013-06-04 | 2026-07-20 | 2024 | 3 |
| `vandalism` | Vandalism |  | 2019-02-14 | 2024-10-23 | 7 | 1 |
| `self_rule` | Arbitrariness (self-rule) |  | 2018-07-31 | 2026-07-20 | 524 | 2 |
| `public_calls_to_violence` | Public calls to violence |  | 2020-10-01 | 2026-07-01 | 161 | 9 |
| `hate_incitement` | Incitement of hatred, discrimination or hostility |  | 2018-12-06 | 2026-06-16 | 28 | 8 |
| `aggression` | Aggression (crimes against peace) |  | 2022-09-16 | 2023-07-17 | 3 | 1 |
| `illegal_border_crossing` | Illegal crossing of the state border |  | 2018-08-08 | 2026-07-17 | 278 | 10 |
| `illegal_migration` | Organisation of illegal migration |  | 2018-08-30 | 2026-01-14 | 50 | 3 |
| `criminal_subculture` | Criminal subculture (creating, leading or joining groups) |  | 2020-04-06 | 2026-04-30 | 46 | 14 |
| `terrorism` | Terrorism or banditry |  | 2018-05-18 | 2025-07-21 | 32 | 2 |
| `grave_desecration` | Desecration of graves |  | 2019-08-02 | 2025-05-19 | 34 | 3 |
| `monuments_damage` | Destruction or damage of historical and cultural monuments |  | 2018-08-01 | 2026-07-20 | 108 | 29 |
| `unlawful_assembly` | Violation of the procedure for organising assemblies |  | 2019-03-27 | 2020-12-29 | 10 | 3 |
| `hindering_movement` | Obstructing the movement of people |  | 2018-08-13 | 2018-08-13 | 1 | 1 |

## Crimes against rights and freedoms of the person

| code | name | parent | first | last | reports | wordings |
|---|---|---|---|---|---|---|
| `privacy_violation` | Violation of privacy of personal or family life |  | 2018-10-22 | 2026-07-02 | 207 | 28 |
| `home_inviolability` | Violation of the inviolability of the home |  | 2018-09-20 | 2026-07-20 | 187 | 3 |
| `journalist_obstruction` | Obstruction of a journalist's professional activity |  | 2018-08-03 | 2026-06-09 | 28 | 3 |
| `assembly_obstruction` | Obstructing an assembly or participation in it, coercion or bribery to take part in an assembly |  | 2022-04-25 | 2026-06-09 | 23 | 9 |
| `freedom_of_conscience` | Obstruction of freedom of conscience or religion |  | 2019-06-03 | 2026-06-22 | 13 | 3 |

## Traffic crimes

| code | name | parent | first | last | reports | wordings |
|---|---|---|---|---|---|---|
| `driving_without_license` | Driving a vehicle by a person deprived of, suspended from or without the right to drive |  | 2020-04-09 | 2026-07-20 | 590 | 11 |
| `drunk_driving` | Driving under the influence |  |  |  | 0 | 0 |
| `hit_pedestrian` | Running down a pedestrian (hit) |  | 2018-08-16 | 2026-04-06 | 116 | 1 |
| `traffic_rules_violation` | Road traffic accident (violation of traffic rules) |  | 2018-08-22 | 2025-09-30 | 95 | 4 |
| `plate_forgery` | Forgery of registration plates or vehicle identification numbers |  | 2018-08-09 | 2026-07-07 | 52 | 19 |

## Environmental crimes

| code | name | parent | first | last | reports | wordings |
|---|---|---|---|---|---|---|
| `illegal_logging` | Illegal felling of trees |  | 2013-10-29 | 2026-07-17 | 1304 | 4 |
| `illegal_fishing` | Illegal catching of aquatic animals | `poaching` | 2019-01-15 | 2026-04-13 | 39 | 4 |
| `negligent_forest_damage` | Destruction or damage of trees, shrubs or vegetation by negligence |  | 2023-08-17 | 2026-05-22 | 7 | 4 |
| `poaching` | Poaching (illegal hunting) |  | 2014-04-22 | 2026-05-29 | 157 | 2 |
| `subsoil_violation` | Violation of subsoil protection or use requirements |  | 2018-10-04 | 2026-07-20 | 151 | 12 |
| `land_damage` | Damaging land |  | 2018-11-02 | 2026-07-16 | 74 | 1 |
| `land_seizure` | Unauthorised seizure of land or construction |  | 2018-08-27 | 2026-07-20 | 108 | 51 |
| `water_pollution` | Water pollution |  | 2018-09-07 | 2025-08-05 | 15 | 1 |
| `animal_cruelty` | Cruelty to animals |  | 2019-12-02 | 2026-07-15 | 171 | 2 |

## Forgery of documents

| code | name | parent | first | last | reports | wordings |
|---|---|---|---|---|---|---|
| `document_theft` | Theft of documents |  | 2018-10-02 | 2026-07-17 | 49 | 14 |
| `document_forgery` | Forgery of documents, stamps, seals or forms |  | 2018-07-31 | 2026-07-20 | 982 | 108 |
| `false_info_to_registry` | Giving false information to a notary or the civil registry |  | 2021-03-12 | 2026-07-20 | 14 | 6 |

## Evasion of military service

| code | name | parent | first | last | reports | wordings |
|---|---|---|---|---|---|---|
| `training_camp_evasion` | Evasion of military training | `military_service_evasion` | 2020-10-29 | 2026-06-11 | 49 | 3 |
| `military_service_evasion` | Evasion of military service or mobilisation |  | 2022-03-28 | 2026-03-03 | 74 | 16 |

## Electoral crimes

| code | name | parent | first | last | reports | wordings |
|---|---|---|---|---|---|---|
| `vote_buying` | Vote buying (bribing voters) | `election_offence` | 2018-09-17 | 2026-06-08 | 40 | 4 |
| `election_offence` | Electoral offences |  | 2018-09-17 | 2026-06-22 | 119 | 65 |

## Safety rules violations and professional negligence

| code | name | parent | first | last | reports | wordings |
|---|---|---|---|---|---|---|
| `labour_safety` | Violation of labour protection or safety rules |  | 2019-02-01 | 2026-07-20 | 575 | 49 |
| `fire_safety` | Violation of fire safety rules |  | 2019-10-28 | 2026-05-05 | 27 | 5 |
| `medical_negligence` | Failure of a medical worker to perform professional duties |  | 2018-09-06 | 2026-07-20 | 521 | 109 |
| `illegal_medical_practice` | Illegal medical practice |  | 2023-05-26 | 2025-07-31 | 4 | 1 |
| `safety_other` | Other violations of rules (not classified) |  | 2018-10-24 | 2026-06-03 | 87 | 62 |

## Other

| code | name | parent | first | last | reports | wordings |
|---|---|---|---|---|---|---|
| `other_crimes` | Other crimes |  | 2018-10-22 | 2026-06-22 | 48 | 2 |

## Incidents (not crimes)

| code | name | parent | first | last | reports | wordings |
|---|---|---|---|---|---|---|
| `self_harm` | Self-harm |  | 2018-08-03 | 2025-08-06 | 157 | 1 |
| `accident` | Accident |  | 2018-08-15 | 2024-07-10 | 5 | 1 |
