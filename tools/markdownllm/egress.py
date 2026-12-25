"""What of a record crosses to another workspace: decided field by field.

A shared record carries its body and the frontmatter that describes it, never
the producer's own facts about it — its links and pins (ids in the producer's
id-space), its face, its reckoning, its provenance, its attestations. The
question for any field is *whose fact is this?*
(`a-crossing-thing-carries-its-producers-private-graph`).

The face used to drop a list of producer fields and send the rest, so a field
nobody had listed crossed until someone noticed — three times (c29f3293,
927693f5 with e72b7afc) and three records still at cb31e3cc. So the default is
reversed: a field crosses only when it is classified to.

* The tool's own fields (``CORE_FIELDS``) are classified here, one entry
  each; a test fails while any is missing. Structural references are the
  producer's by construction and are not listed.
* A workspace's own fields cross when its ``_schema.yaml`` names them in
  ``crossing_fields``. It cannot mark a tool field to cross: the table wins.
* Anything else is withheld. The deliverable says how many fields it
  withheld, never their names: a name can itself be the producer's fact.
* Only flat values cross from the tool's fields. A nested value (stages,
  metadata, computed) can carry producer ids at any depth, and a key-level
  split cannot see inside it, so such fields are the producer's.
"""

from __future__ import annotations

from .model import CORE_FIELDS
from .structural_refs import structural_field_names

CROSSES, PRODUCER = "crosses", "producer"

#: Every non-structural ``CORE_FIELDS`` member, on one side.
CORE_FIELD_EGRESS: dict[str, str] = {
    # what the record is: flat descriptions, no nested structure that could
    # carry the producer's ids
    "id": CROSSES, "type": CROSSES, "status": CROSSES, "created": CROSSES,
    "due_date": CROSSES, "tags": CROSSES, "confidence": CROSSES,
    "version": CROSSES, "carrier": CROSSES,
    "name": CROSSES, "description": CROSSES, "license": CROSSES,
    "compatibility": CROSSES, "allowed-tools": CROSSES,
    # the producer's own triage and look-again date
    "priority": PRODUCER, "review_date": PRODUCER,
    # nested values that name the producer's skills, things, fields or ids:
    # stage skills and edges, a prompt's inputs, free-form metadata, and
    # derivations over fields that may themselves be withheld
    "stages": PRODUCER, "inputs": PRODUCER, "outputs": PRODUCER,
    "metadata": PRODUCER, "computed": PRODUCER,
    # the producer's run state and its claims on the record
    "current_stage": PRODUCER, "definition_commit": PRODUCER,
    "held_by": PRODUCER, "held_until": PRODUCER,
    # the producer's reckoning of the record
    "settles_when": PRODUCER, "disposition": PRODUCER,
    "disposition_reason": PRODUCER,
    # the producer's provenance and attestation: the consumer stamps its own
    "origin": PRODUCER, "verified": PRODUCER, "verified_by": PRODUCER,
    "source_domain": PRODUCER, "source_id": PRODUCER,
    "source_commit": PRODUCER, "source_system": PRODUCER,
    "source_ref": PRODUCER, "source_checked": PRODUCER,
    "source_hash": PRODUCER,
    # the producer's cue receipt
    "raised_at": PRODUCER, "raised_by": PRODUCER, "verdict": PRODUCER,
    "verdict_reason": PRODUCER,
    # membership of the producer's own face: crossing, it re-exported by copy
    "exposed": PRODUCER,
    # generated-artifact stamps of the producer's own build
    "index_of": PRODUCER, "generated": PRODUCER, "generated_from": PRODUCER,
    "coverage": PRODUCER, "framework_version": PRODUCER,
    # the producer's hook points and the skills it used
    "bound_to": PRODUCER, "skills_used": PRODUCER,
}


def core_crosses(name: str) -> bool:
    """Whether a tool field may cross. Unclassified means no."""
    if name in structural_field_names():
        return False
    return CORE_FIELD_EGRESS.get(name) == CROSSES


def crossing_field_names(schema: dict | None) -> set[str]:
    """The workspace's own fields its schema marks to cross.

    Only a list of strings counts; any other shape marks nothing. A tool
    field named here is ignored: the table above decides it.
    """
    if not isinstance(schema, dict):
        return set()
    declared = schema.get("crossing_fields")
    if not isinstance(declared, list):
        return set()
    names = {n for n in declared if isinstance(n, str)}
    return {n for n in names if n not in CORE_FIELDS}


def split(meta: dict, schema: dict | None) -> tuple[dict, list[str]]:
    """(what crosses, the names withheld), in the record's own order."""
    own = crossing_field_names(schema)
    sent: dict = {}
    withheld: list[str] = []
    for key, value in meta.items():
        if core_crosses(key) or key in own:
            sent[key] = value
        else:
            withheld.append(str(key))
    return sent, withheld
