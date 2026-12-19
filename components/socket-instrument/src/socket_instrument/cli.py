"""``socket-instrument`` command line interface — run the reaction loop.

``socket-instrument consume`` subscribes to ``edo.pid.request.v1`` and reacts
to every request by resolving the handle and publishing the resolved
knowledge on ``edo.pid.v1`` (the same reactive half every socket uses, driven
by the generic :func:`regimo_core.consume.run_consuming_loop`).
"""

from __future__ import annotations

import logging
import os

import click

from regimo_core.consume import run_consuming_loop
from regimo_core.lib.bus import BusClient
from regimo_core.registry import communication_model

from socket_instrument.resolver import PIDINST_METHODS, PIDINSTResolver
from socket_instrument.socket_wiring import (
    PID_REQUEST_TOPIC,
    instrument_socket,
)


def _env(name: str, default: str = "") -> str:
    return os.environ.get(name, default).strip()


@click.group(context_settings={"help_option_names": ["-h", "--help"]})
def main() -> None:
    """socket-instrument — the PIDINST (SMS/B2INST) enrichment socket."""


@main.command("consume")
@click.option("--kafka", "kafka_servers", default=None, metavar="SERVERS",
              help="Kafka bootstrap servers [env: KAFKA_BOOTSTRAP_SERVERS].")
@click.option("--group-id", "group_id", default="socket-instrument",
              show_default=True, metavar="GROUP",
              help="Consumer group of the reaction loop.")
@click.option("--max-events", "max_events", default=None, type=int, metavar="N",
              help="Exit after N handled requests (default: run until Ctrl-C).")
@click.option("--method", "pidinst_method",
              type=click.Choice(PIDINST_METHODS), default=None,
              help=("PIDINST → regimo mapping method (bespoke or linkml-map); "
                    "default derived from schema/transformations."))
@click.option("-v", "--verbose", is_flag=True, help="Log at INFO instead of WARNING.")
def consume(kafka_servers, group_id, max_events, pidinst_method, verbose):
    """React to PID requests: resolve the handle, publish the knowledge."""
    logging.basicConfig(level=logging.INFO if verbose else logging.WARNING,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    kafka_servers = kafka_servers if kafka_servers is not None \
        else _env("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
    socket = instrument_socket(
        bus_client=BusClient(bootstrap_servers=kafka_servers,
                             group_id="socket-instrument"),
        resolver=PIDINSTResolver(method=pidinst_method),
        pidinst_method=pidinst_method,
    ).register(communication_model())
    click.echo(f"socket-instrument consume: kafka={kafka_servers} "
               f"group={group_id}")
    click.echo(f"reacting to: {PID_REQUEST_TOPIC}")
    client = BusClient(bootstrap_servers=kafka_servers, group_id=group_id)
    try:
        # a standing socket must survive a poisoned event: an unresolvable
        # handle (loud ResolverError) is logged, the loop stays alive —
        # knowledge is never fabricated (CF1-013), the offset moves on.
        handled = run_consuming_loop(socket, client, max_events=max_events,
                                     on_error=lambda exc: logging.error(
                                         "socket-instrument: %s", exc))
    except KeyboardInterrupt:
        handled = None
    finally:
        client.close()
    if handled is not None:
        click.echo(f"handled {handled} request(s)")


if __name__ == "__main__":  # pragma: no cover
    main()
