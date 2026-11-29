"""DOMAIN layer: business rules.

Nothing here imports Django models. Functions take plain values (or objects
handed in by a repository) and return plain values, so the rules can be
tested without a database. That is why the layers are separate: the
sequence diagrams can be drawn exactly as the code runs.
"""
