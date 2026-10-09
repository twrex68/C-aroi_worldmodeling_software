# Communicating map intent for the Cëaroi physical build

**2026-09-19 — proposed workflow, not a replacement for existing rulings or annotation colors.**

You do not need to redraw the world, learn GIS, label every stamp or choose numerical model coefficients. The most useful additions identify meaning and priority at a few important places. Existing R3–R13 interpretations remain in force.

## 1. Use three levels of instruction

| Label | Meaning | Example |
|---|---|---|
| **Fixed** | The model must preserve this; report a conflict before changing it | “This lake drains through this valley to Carrand.” |
| **Preferred** | Seek a defensible result; show the tradeoff if it does not work | “I would like this coast to have mild winters.” |
| **Discover** | Let the physical model determine the result | “Place the smaller tributaries from the terrain.” |

“Fixed” can describe a relationship without specifying a number. “This pass is substantially lower than the surrounding ridges” is useful. “The temperature must be exactly 7.3°C” is rarely necessary unless that precision serves a real goal.

For each fixed requirement, it helps to say which nearby things may move. For example: “Keep the river's source and destination; the exact valley alignment may change within this marked corridor.”

## 2. Mark on a known frame

Best option: annotate a copy of the supplied source or review image without resizing, rotating or cropping it, or use a transparent overlay of the same dimensions. Keep an untouched original.

Cropped screenshots and verbal descriptions are still welcome. If using a crop, include recognizable landmarks and say which image it came from. I will register it and return the interpreted feature before using it; I should not infer alignment merely from proportional position inside a bounding box when reliable anchors are available.

I will prepare feature IDs and numbered review plates. You can reply “LP-W03 is a lake; LP-W04 is an open fjord” without measuring coordinates. IDs stay attached to the geographic feature across versions.

## 3. Separate different meanings

Use separate annotation images/layers for water, terrain magnitude and story requirements when marks would overlap. Include a short legend. Labels and arrowheads carry meaning; color alone is insufficient.

Existing red range circles already mean **range membership under R7**. Do not turn them into literal ridge lines or exact terrain boundaries. Existing red freshwater and yellow drainage marks retain their original meanings on their own source sheets.

For new annotations, the following words/symbols are enough; no new global color scheme is required:

| Feature | Useful annotation | What it tells the model |
|---|---|---|
| Lake | Outline/label plus “fresh”, “salt”, or “unknown” | Body identity and water type |
| Fjord/bay/strait | “Open sea”; mark the opening if narrow | Marine connectivity must survive downsampling |
| River/channel | Arrow from named source to named destination | Flow direction and required connection |
| Waterfall | Short cross-line labeled “falls”; downstream arrow | Location of the drop and downstream side |
| Brackish reach | Labeled segment between falls/river and sea | Transition rather than another freshwater lake |
| Ridge/divide | Line explicitly labeled “ridge” or “divide” | Crest alignment or catchment boundary |
| Pass | Marked corridor with an arrow across the range | Where passage exists; broad saddle versus narrow notch |
| Valley | Labeled enclosed/open area and any known exit | Low interior terrain, distinct from a through-pass |
| Height comparison | “A higher than B”; “major / ordinary / modest” | Monotone relative calibration |
| Plain/plateau | Boundary with “flat lowland” or “high plateau” | Flatness does not imply low elevation |
| Rough country | “Gentle rolling / broken / very rugged”, relative examples | Degree of roughness inside the existing approved footprint |
| Uncertain area | Question mark with a short note | A deliberate open question, not permission to guess |

If a feature is below the drawing's scale, say so. “The broad river is real but too narrow to show on the base map” is exactly the information needed to preserve it as a subgrid connection.

## 4. Mountain calibration: a small reference set

I would prepare six or seven examples from your maps, with source crops, proposed terrain profiles and a common vertical scale. You could describe them without heights:

- The largest/most imposing range and one ordinary major range.
- A substantially smaller range.
- A dramatic lone mountain and a modest isolated one.
- Typical rough country and a representative pass.

Earth landscape comparisons can communicate appearance, but should specify the property: “Alpine steepness, broader valleys, lower summits” is clearer than “like the Alps.” The final heights remain calibrated to Cëaroi's gravity, existing relief bands and your drawn ordering.

Useful distinctions include ridge height, total range width, valley width and mountain prominence above nearby ground. You do not need to translate them into a formula; I will show the resulting terrain and report whether the drawing supports that reading.

## 5. Regional and story requirements

A short list of important places is more valuable than trying to specify every climate zone in advance. For each, say which observable outcome matters:

- A port remains free of sea ice, or can be used in a specified part of the year.
- A valley has reliable water, rather than merely a high annual rainfall total.
- A pass is traversable in a season, subject to the later travel/technology assumptions.
- A coast is cool and wet; an inland basin is dry but not a true desert.
- A river is perennial, snowmelt-fed, strongly seasonal or navigable by a stated class of vessel.

Separate the physical condition from downstream interpretation. “Long growing season and dependable summer water” is a physical request. “This exact crop grows here” also needs the later biological/agricultural model. “This harbor is ice-free” does not by itself guarantee safe storm conditions or sufficient channel depth.

For requirements that conflict, rank them. For example: coastline fixed; freshwater connection fixed; exact lake level flexible; nearby hills may adjust. This lets the model propose a small, relevant change instead of repeatedly asking how to resolve the same conflict.

Your current requirements already give us a useful initial set: Libera's warm shallow nursery environment, a deeper productive Kunis with open connections, the Jenti relationship, cold productive fjordlands, jungle/plains in the connecting peninsula and the altered Riftlands. These need geographic feature IDs and measurable review questions; they do not need to be restated from scratch.

For the marine nursery, biological details can wait until they are needed: approximate adult/juvenile sizes, whether animals breathe air or extract oxygen from water, feeding needs and breeding/migration season. I should ask before deriving channel clearance or food-web capacity from imagined species dimensions.

For the Riftlands, describe observable effects and their extent before explaining the magical mechanism: “dim light throughout this basin,” “water disappears into these cracks,” or “this area is colder than its surroundings.” These are illustrative possibilities, not assumed features. I can then identify which physical fields would need an explicit regional exception.

## 5a. Using older World Anvil prose

You can identify an article and say “keep its central idea, update the numbers and exact location from the model,” or “this one particular relationship is fixed.” That is more useful than assuming every old climate, distance and calendar statement must remain true.

I will keep a claim-by-claim crosswalk to the current maps and rulings. An article's political or cultural content will not become an automatic physical constraint, and a climate result will not dictate a society's identity. Proposed prose updates should show what changed and why before publication.

## 6. Verbal form you can use

> **Place / image / feature ID:**
>
> **What I mean:**
>
> **Fixed:**
>
> **Preferred:**
>
> **May vary / let the model discover:**
>
> **Comparison or reason, if useful:**

Short replies are equally valid. These are illustrative examples, not additional canon:

> “On plate LP-02, water W07 is freshwater. It drains northeast through C03. Keep those endpoints; choose the exact channel inside the marked valley. The lake should sit just below the surrounding country.”

> “Range R05 should be smaller than R02, but its lone western summit is more dramatic because it rises from flat country. I do not mean that it is higher above sea level.”

> “The coast around pin M04 should be a preferred mild, wet region. Keep the coastline fixed. Show me the seasonal outcome and any plausible changes needed upstream.”

## 7. What I should return to you

Every interpretation review should include:

1. A numbered image showing the affected place on your source.
2. A plain-language interpretation and its governing ruling.
3. A profile/connection diagram when elevation or water direction matters.
4. The important consequence for later layers.
5. Only unresolved choices, with a recommendation and the cost of changing them.

After your reply, I record the exact statement, the affected stable feature IDs and the accepted interpretation. A numerical implementation detail must not be promoted into “the author said” merely because it appeared in the same report.

The aim is a small number of well-prepared decisions that apply consistently across the world, followed by targeted questions only where the drawings or physics expose a consequential exception.
