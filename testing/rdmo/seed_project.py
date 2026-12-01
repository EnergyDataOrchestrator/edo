#!/usr/bin/env python
"""Instantiate an RDMO seed project in a running instance — if absent.

Run with the RDMO instance's Python, from anywhere:

    infrastructure/Servers/rdmo-app/env/bin/python \
        testing/rdmo/seed_project.py \
        [--xml testing/rdmo/project-measurement-02/Measurement_02.project.xml] \
        [--title "<seed title>"] [--owner admin]

Behaviour:
* Locates the project **by title** (never by hard-coded pk) — idempotent.
* If a project with that title exists: prints it and exits 0.
* If absent: imports the project XML headlessly, replicating
  `ProjectImportMixin.import_file()` for a *new* project without HTTP
  (same procedure as the proven CF1-008 walkthrough import), assigns the
  owner membership, prints the new pk and exits 0.

Exit codes: 0 ok, 1 import failed (details on stderr).
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def setup_django(rdmo_app: Path) -> None:
    os.chdir(rdmo_app)  # db.sqlite3 path is relative to the rdmo-app dir
    sys.path.insert(0, str(rdmo_app))
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    import django
    django.setup()


def import_project(xml_path: Path, title: str, owner) -> int:
    from django.contrib.sites.models import Site
    from django.test import RequestFactory
    from rdmo.projects.imports import RDMOXMLImport
    from rdmo.projects.models import Membership
    from rdmo.projects.utils import save_import_snapshot_values, save_import_values
    from rdmo.questions.models import Question

    xml = str(xml_path.resolve())
    rf = RequestFactory()
    request = rf.get("/projects/import/")
    request.user = owner  # type: ignore[attr-defined]  # RequestFactory requests don't carry a user until assigned

    plugin = RDMOXMLImport(key="xml", label="RDMO XML",
                           class_name="rdmo.projects.imports.RDMOXMLImport")
    plugin.request = request  # type: ignore[attr-defined]
    plugin.current_project = None
    plugin.file_name = xml  # type: ignore[assignment]  # import mixin attributes are set by the view layer
    plugin.source_title = "headless seed import"  # type: ignore[assignment]

    if not plugin.check():
        print(f"ERROR: check() failed for {xml}", file=sys.stderr)
        return 1

    plugin.process()
    print(f"parsed values: {len(plugin.values)}, snapshots: {len(plugin.snapshots)}, "
          f"catalog: {plugin.catalog.uri}")

    # attach questions (replicates ProjectImportMixin.update_values for a new project)
    questions = {}
    for question in Question.objects.filter_by_catalog(plugin.catalog).select_related("attribute"):
        if question.attribute and question.attribute.uri not in questions:
            questions[question.attribute.uri] = question
    for value in plugin.values:
        if value.attribute:
            value.pk = None
            value.question = questions.get(value.attribute.uri)
            value.current = None
    for snapshot in plugin.snapshots:
        snapshot.pk = None
        for value in snapshot.snapshot_values:
            if value.attribute:
                value.pk = None
                value.question = questions.get(value.attribute.uri)
                value.current = None

    # create project + membership (replicates import_file() for current_project=None)
    plugin.project.site = Site.objects.get_current()
    plugin.project.save()
    Membership.objects.create(project=plugin.project, user=owner, role="owner")

    checked = [
        f"{value.attribute.uri}[{value.set_prefix}][{value.set_index}][{value.collection_index}]"
        for value in plugin.values if value.attribute
    ]
    save_import_values(plugin.project, plugin.values, checked)
    save_import_snapshot_values(plugin.project, plugin.snapshots, checked)

    print(f"created project id: {plugin.project.pk} | {plugin.project.title}")
    return 0


def ensure_project(title: str, xml_path: Path | None = None,
                   owner_username: str = "admin"):
    """Locate the project by title; import the seed XML if absent.

    Django must already be set up. Returns ``(project, created)``.
    """
    from rdmo.projects.models import Membership, Project

    existing = Project.objects.filter(title=title).first()
    if existing is not None:
        return existing, False

    xml_path = xml_path or HERE / "project-measurement-02" / "Measurement_02.project.xml"

    owner = None
    if owner_username:
        from django.contrib.auth import get_user_model
        owner = get_user_model().objects.filter(username=owner_username).first()
    if owner is None:
        # fall back to an existing owner (same procedure as the walkthrough import)
        membership = Membership.objects.filter(role="owner").select_related("user").first()
        owner = membership.user if membership else None
    if owner is None:
        raise RuntimeError("no owner available (no --owner match, no existing membership)")

    import_project(xml_path, title, owner)
    return Project.objects.get(title=title), True


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(__doc__ or "seed_project").splitlines()[0])
    default_xml = HERE / "project-measurement-02" / "Measurement_02.project.xml"
    parser.add_argument("--xml", type=Path, default=default_xml,
                        help=f"project XML seed (default: {default_xml})")
    parser.add_argument("--title", default="Active power generation through a "
                        "photovoltaic installation in February 2023",
                        help="project title to locate (and keep after import)")
    parser.add_argument("--owner", default="admin",
                        help="username receiving the owner membership")
    parser.add_argument("--rdmo-app", type=Path,
                        default=HERE.parent.parent / "infrastructure" / "Servers" / "rdmo-app",
                        help="RDMO installation directory")
    args = parser.parse_args()

    if not args.rdmo_app.exists():
        print(f"ERROR: no RDMO instance at {args.rdmo_app}", file=sys.stderr)
        return 1
    if not args.xml.exists():
        print(f"ERROR: no seed XML at {args.xml}", file=sys.stderr)
        return 1

    setup_django(args.rdmo_app)

    try:
        project, created = ensure_project(args.title, args.xml, args.owner)
    except Exception as exc:  # noqa: BLE001 — CLI boundary, report and fail
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(("IMPORTED" if created else "EXISTS"),
          f"project {project.pk}: {project.title}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
