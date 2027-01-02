# Gaia DR4 fading and brightening stars

**We searched the 403 million stars with variability summaries in Gaia DR4 for steady stars that suddenly fade or brighten. After removing known variables and Gaia alerts, 222 fading and 61 brightening stars remain. Among them: a lens-like brightening that we did not find in any list, and a pair of stars that eclipse each other every few years.**

**[Open the interactive sky atlas](https://liss-zy00.github.io/gaia-fading-stars/)**: all 283 stars on a map, each with its light curve. [Em português](https://liss-zy00.github.io/gaia-fading-stars/pt/).

![Four lens-like events, a weighed lens and a rare eclipse](figures/events.png)

## Findings

Seen on 30 December 2026.

**1. Four lens-like brightenings, one of them not found in other lists.** Each one brightens once, returns to normal and keeps its colour, as when an unseen object passes in front of a star.

| Gaia DR4 source | RA, Dec (deg) | G | Peak | Largest change seen (mag) | Gaia's own classifier |
|---|---|---|---|---|---|
| **4485000361691546880** | 274.3018, +12.8874 | 18.6 | Nov 2017 | 2.8 | no class given |
| 5822053608267884416 | 239.4164, −67.4419 | 18.4 | Jul 2015 | 1.3 | microlensing (99.9%) |
| 6029158060858058240 | 256.9125, −29.0505 | 16.4 | mid 2017 | 1.1, seen on two visits only | microlensing (99.9%) |
| 4097904476963000576 | 276.8629, −15.6587 | 18.6 | early 2015 | 1.4 | microlensing (99.9%) |

None is in the Gaia DR4 lensing table (`vari_microlensing`), the Gaia alerts, or the KMTNet lists of 2015 to 2019. But the Gaia DR4 classifier (`vari_classifier_result`) already labels three of them as microlensing, and [an earlier note on Zenodo](https://doi.org/10.5281/zenodo.25235054) examined the last one. For 4485000361691546880 we found no earlier report. A large rise with few visits can also be a nova-like outburst, so it needs checking. The OGLE server was offline.

> **Correction, 31 December 2026.** An earlier version of this page said that all four were missing from other lists.

**2. A lens weighed again, independently.** Gaia DR4 5347192265877799168 brightened 4.7 times in 2018. Its light curve and its tiny shift on the sky (Einstein radius 1.51 ± 0.13 mas, 11σ) give a lens of **0.69 ± 0.07 solar masses** that adds little or no light, probably a white dwarf. The same test on 25 neighbouring stars gives nothing above 2.6σ. This event was [already reported on SkyDex](https://skydex.org/gaia-dr4-5347192265877799168) with 0.73 (0.60 to 0.88) solar masses. We found it separately, and the two results agree.

**3. A rare eclipse.** Gaia DR4 1853788978241961088 (320.6399, +32.6063, G = 17.6) faded by 0.56 mag for 3.3 days on 24 August 2017. ZTF shows a second one, 0.35 mag deep, on 29 September 2022. The gap is 1,862 days, so the period is that, half of it, or a value for which the two eclipses are different (about 1,241 or 3,724 days). **An eclipse is expected near 5 November 2027** if the period is 1,862 or 931 days.

**4. Two stars with new hot dust** have their own page: [planet-collision-candidate](https://github.com/liss-zy00/planet-collision-candidate). One of them, J2309+5610, was first published by [L. Flink](https://doi.org/10.5281/zenodo.25562509).

**5. Three small stars that dimmed for days, cause unknown.** We studied the 20 fading stars that had no explanation. These three are the ones an ordinary pair of eclipsing stars does not explain well.

| Gaia DR4 source | RA, Dec (deg) | G | What happened |
|---|---|---|---|
| **1856772223875333120** | 308.4466, +26.9163 | 18.5 | Irregular dips for at least 2.75 days (30 July to 2 August 2015), down to 51% of its light |
| **4322876440167293696** | 290.8962, +17.8197 | 18.1 | Lost 61% of its light in 1.2 days (23 and 24 June 2017) and was still falling at the last visit |
| **1860610825113737600** | 308.1583, +29.4445 | 18.6 | Lost 70% in February 2015, was still 10% low 12 days later, and dipped 32% in July 2015 |

![The three stars: all Gaia visits and a close-up of the fading](figures/three_candidates.png)

17 neighbouring stars seen in the same Gaia passes stayed steady, and each star dimmed in all three Gaia bands. ZTF shows no new fading of the first star in 697 nights or of the third in 762; it covers the second star poorly. Dust or a disc passing in front is our best guess, not a proven one. A similar case is known: EPIC 204376071, a young M dwarf that lost 80% of its light for a day ([Rappaport et al. 2019](https://arxiv.org/abs/1902.08152)). We found no earlier work on these three. **What would settle it:** a spectrum (H-alpha and lithium), a sharp image to look for a companion, and an alert for the next fading.

Against us: each main fading was seen by one telescope only, and we never saw a whole one from start to end.

## Compare with other searches

- **Fading stars:** the [catalogue by Frostbyrne](https://github.com/Frostbyrne/gaia-dr4-fading-stars) came first, with 76 checked stars and tests of how many it misses. 148 of our 222 are on its automatic list. Use it as the main reference. Of the other 74, four are in other public lists: two as supernovae, one as a transient and one as an eclipsing pair. The column `other_lists` marks them. We found no earlier list for the remaining 70. We checked them on 1 January 2027 with ZTF and Gaia's own classifier, and four of them also with NEOWISE (column `explanation`): 34 are eclipsing pairs or probably so, 10 with a known period; 10 are young stars or probably so; 5 are slow variables; 8 are misreadings or probably so, most of them close pairs of stars whose light was mixed up; 6 have only a guess; and 3 are the candidates of finding 5. An automatic sorting that we tried on known stars got only 16 of 30 right, so none of these labels rests on it.

> **Correction, 1 January 2027.** Four of the 70 did not fade. Most of their visits fell in a bright spell in 2017 and 2018, so their usual level was taken as a fading. They are 4039657642364916608, 4049816266517692928, 4050677669617616000 and 4039276489883131392. They stay in the table and in the atlas with this note. Six more of them did not fade either: Gaia had mixed up their light with another object (`misread` in the column `explanation`). They do not fit a simple lens, and we do not know the cause.
- **Brightening stars:** 18 of our 61 are in other public lists, mainly [SkyDex](https://github.com/dexes-org/skydex), the [Peyton survey](https://github.com/ogienet/peyton-survey) and lists of known lensing events. They are marked too. We searched GitHub for all 283 stars by their Gaia number. Zenodo was searched only for the stars named in the findings.

## Find what you need

| You want | Go to |
|---|---|
| The 222 fading stars | [`results/dimmings.csv`](results/dimmings.csv) |
| The 61 brightening stars, with a lens fit for each | [`results/brightenings.csv`](results/brightenings.csv) |
| Light and position data of the weighed lens | [`lens_photometry.csv`](results/lens_photometry.csv), [`lens_astrometry.csv`](results/lens_astrometry.csv) |
| The scripts | [`code/`](code) |

## Reproduce

The scripts run in this order: `ceu.py` (whole sky), `curvas.py` (light curves), `triar.py` (sorting), `ajlente.py` (lens fits), then `massa.py` and `controle.py` (the weighed lens and its control stars). Comments are in Portuguese. They read Gaia files over the network, only the parts they need. Some steps use position lists made along the way, so this is a record of the method, not a single command.

## Limits

- Independent work, not peer reviewed.
- Most of the 283 stars were sorted by numbers, not studied one by one. Some are ordinary variables, crowded fields or bad measurements.
- We did not measure how many events the search misses, so these counts are not a rate.
- A lens-like shape is not proof. A few eruptive stars can imitate it.

## Cite and reuse

See [`CITATION.cff`](CITATION.cff). Code under the [MIT licence](LICENSE). Data from ESA Gaia DR4 and ZTF (IRSA).
