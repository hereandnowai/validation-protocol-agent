"""Equipment information: mandatory fields and one follow-up question at a time."""

FIELDS = [  # key, label, mandatory, question
    ("name", "Equipment name", True, "What is the equipment called?"),
    ("category", "Equipment category", True, "What category of equipment is it (for example, CNC machining center)?"),
    ("manufacturer", "Manufacturer", True, "Who manufactures it?"),
    ("model", "Model number", True, "What is the model number?"),
    ("serial", "Serial number", True, "What is the serial number on the nameplate?"),
    ("asset_id", "Equipment ID", True, "What equipment identification number does your site use for it?"),
    ("location", "Location", True, "Where is it, or will it be, installed?"),
    ("purpose", "Intended purpose", True, "What is the intended purpose of the equipment?"),
    ("process", "Manufacturing process", True, "Which manufacturing process does it perform?"),
    ("material", "Material processed", True, "Which material does it process?"),
    ("installation", "Installation details", False, "Are there installation details to record?"),
    ("parameters", "Operating parameters", True, "Which operating parameters matter for this process?"),
    ("criticality", "Equipment criticality", True,
     "What criticality does your approved risk procedure assign (VPA does not decide this)?"),
]


def missing(equipment: dict) -> list[tuple[str, str]]:
    return [(key, label) for key, label, mandatory, _ in FIELDS
            if mandatory and not str(equipment.get(key, "")).strip()]


def next_question(equipment: dict) -> tuple[str, str] | None:
    """The single next question to ask, or None when all mandatory fields are filled."""
    for key, _, mandatory, question in FIELDS:
        if mandatory and not str(equipment.get(key, "")).strip():
            return key, question
    return None
