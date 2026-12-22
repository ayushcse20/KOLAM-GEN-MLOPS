"""One-click, two-input Kolam generation.

Only the Kolam family and complexity are public controls.  Rendering appearance,
random seed, geometry density and output size are chosen internally.
Four principal types use extracted real Kolam structures; other types retain
procedural rendering. No classifier is used to generate the images.
"""
from secrets import randbelow

from learned_generator import generate as generate_from_learned_structures

from seven_styles import generate as generate_reference_style
from traditional_kolam import generate as generate_traditional

TYPE_OPTIONS = (
    "Padi", "Pulli", "Sikku", "Lotus",
    "Peacock Floral", "Circular Ornamental", "Interwoven Floral",
    "Hexagon and Star", "Floral Rangoli",
)
COMPLEXITY_OPTIONS = ("Simple", "Medium", "Complex")
DETAIL = {"Simple": 1, "Medium": 3, "Complex": 5}
GRID = {"Simple": 5, "Medium": 7, "Complex": 9}
REFERENCE_TYPE = {
    "Lotus": "Lotus floral",
    "Peacock Floral": "Peacock floral",
    "Circular Ornamental": "Circular ornamental",
    "Interwoven Floral": "Interwoven floral",
    "Hexagon and Star": "Hexagon and star",
    "Floral Rangoli": "Floral rangoli",
}
TRADITIONAL_TYPE = {
    "Padi": "Padi Kolam",
    "Pulli": "Pulli Lotus",
    "Sikku": "Sikku Dot Weave",
}


def generate_for_user(kolam_type: str, complexity: str):
    if kolam_type not in TYPE_OPTIONS:
        raise ValueError(f"Unknown Kolam type: {kolam_type}")
    if complexity not in COMPLEXITY_OPTIONS:
        raise ValueError(f"Unknown complexity: {complexity}")
    if kolam_type in ("Padi", "Pulli", "Sikku", "Lotus"):
        return generate_from_learned_structures(kolam_type, complexity)
    detail = DETAIL[complexity]
    seed = randbelow(1_000_000_000)
    if kolam_type in TRADITIONAL_TYPE:
        family = TRADITIONAL_TYPE[kolam_type]
        # Prefer retaining every dot; never silently display an incomplete
        # Pulli arrangement as a fully preserved dot-based design.
        for attempt in range(5):
            generated = generate_traditional(
                family=family, grid=GRID[complexity], detail=detail,
                seed=seed + attempt, style="Rice flour on dark stone", scale=2,
            )
            if generated.get("validation", {}).get("all_dots_preserved", True):
                break
        retained = generated.get("validation", {}).get("all_dots_preserved", True)
        note = ("Kolam-inspired geometric composition."
                if retained else "Some dots could not be retained without touching curves; consider another generation.")
    else:
        generated = generate_reference_style(
            REFERENCE_TYPE[kolam_type], seed=seed, detail=detail,
            appearance="Rice flour on stone", size=1200,
        )
        note = generated.get("note", "Reference-inspired illustration.")
    return {"image": generated["image"], "type": kolam_type,
            "complexity": complexity, "note": note}
