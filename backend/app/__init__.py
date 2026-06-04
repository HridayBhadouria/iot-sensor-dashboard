"""IoT Sensor Monitoring Dashboard - backend package.

A FastAPI service that ingests sensor readings, stores them in SQLite, streams
them live over WebSocket, raises threshold alerts and exposes simple stats.
"""

__version__ = "1.0.0"
