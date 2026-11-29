"""DATA ACCESS layer: the only place that touches the ORM.

models.py declares the tables; repositories.py holds the data access objects
drawn in the sequence diagrams with data access; gateways.py holds the
payment and notification simulators. Views and domain code never call
MenuItem.objects.filter(...) themselves; they go through a repository here.
"""
