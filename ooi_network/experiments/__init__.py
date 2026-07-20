"""
Experiment Plugin Registry — CR LDD-Alpha7-001 · folders CR LDD-Alpha8-005
=========================================================================
Drop-in experiments. The platform discovers them two ways:

  * **Folder (preferred):** `oxexp-<slug>/experiment.py` — a self-contained
    experiment folder (with its own `README.md`, and any future per-experiment
    deps), so an external contributor can keep one in their own git repo and drop
    it in here. Folders are **path-loaded** (`importlib.util.spec_from_file_location`)
    because the `oxexp-` hyphen is not a valid Python module name.
  * **Loose module:** a single `*.py` defining an `ExperimentBase` subclass
    (legacy / quick experiments) — still supported.

Either way, define exactly one `ExperimentBase` subclass with a `slug` and it
registers automatically — no central edit. See `oxexp-stub/` for the template.

Dependency discipline matches `experiment_base`: importing this package pulls in
only the standard library plus the (crypto-free) plugin modules.

Usage
-----
    from experiments import get, slugs, manifest_all
    cls = get("reconstructed_time")     # -> ExperimentBase subclass or None
"""

import importlib
import importlib.util
import logging
import os
import pkgutil
import sys
from typing import Dict, List, Optional, Type

from daemon.experiment_base import ExperimentBase
from daemon.contrib_base import ContribExperimentBase

log = logging.getLogger("experiments")

# slug -> plugin class.  Populated by _discover() at import time.
PLUGINS: Dict[str, Type[ExperimentBase]] = {}

# Folder prefixes the platform discovers.  "oxexp-" = core experiments; "contrib-" =
# CONTRIBUTED experiments (docs/contrib-experiments-design.md) — same contract, plus
# provenance, registered FAIL-CLOSED (see _register_from_module).
_FOLDER_PREFIXES = ("oxexp-", "contrib-")
_ENTRY = "experiment.py"


def _register_from_module(module, contrib_folder: bool = False) -> None:
    """Collect ExperimentBase subclasses defined in `module` into PLUGINS.

    FAIL-CLOSED contrib validation: a plugin from a `contrib-` folder must subclass
    `ContribExperimentBase` AND set a non-empty `contributor`; a contrib subclass
    found in a core folder is refused too — contrib status can be neither forgotten
    nor faked by placement.
    """
    for obj in vars(module).values():
        if (isinstance(obj, type)
                and issubclass(obj, ExperimentBase)
                and obj is not ExperimentBase
                and obj is not ContribExperimentBase
                and getattr(obj, "slug", "")):
            is_contrib_cls = issubclass(obj, ContribExperimentBase)
            if contrib_folder and not is_contrib_cls:
                log.warning("contrib folder plugin '%s' does not subclass "
                            "ContribExperimentBase — refused", obj.slug)
                continue
            if contrib_folder and not getattr(obj, "contributor", ""):
                log.warning("contrib plugin '%s' has no contributor — refused", obj.slug)
                continue
            if is_contrib_cls and not contrib_folder:
                log.warning("contrib plugin '%s' found outside a contrib- folder — refused",
                            obj.slug)
                continue
            if obj.slug in PLUGINS and PLUGINS[obj.slug] is not obj:
                log.warning("duplicate experiment slug '%s' — keeping first", obj.slug)
                continue
            PLUGINS[obj.slug] = obj


def _discover() -> None:
    pkg_dir = __path__[0]

    # 1. <prefix><slug>/experiment.py — path-loaded (hyphen-safe, external-repo-friendly).
    for entry in sorted(os.listdir(pkg_dir)):
        prefix = next((p for p in _FOLDER_PREFIXES if entry.startswith(p)), None)
        if prefix is None:
            continue
        path = os.path.join(pkg_dir, entry, _ENTRY)
        if not os.path.isfile(path):
            continue
        mod_name = f"{__name__}._{prefix[:-1]}_{entry[len(prefix):].replace('-', '_')}"
        try:
            spec = importlib.util.spec_from_file_location(mod_name, path)
            module = importlib.util.module_from_spec(spec)
            sys.modules[mod_name] = module      # so dataclasses / introspection resolve
            spec.loader.exec_module(module)
        except Exception as exc:  # noqa: BLE001 — a broken plugin must not kill the rest
            log.warning("experiment folder '%s' failed to load: %s", entry, exc)
            continue
        _register_from_module(module, contrib_folder=(prefix == "contrib-"))

    # 2. Loose *.py modules (legacy / quick experiments) — still supported.
    for modinfo in pkgutil.iter_modules(__path__):
        if modinfo.name.startswith("_"):
            continue
        try:
            module = importlib.import_module(f"{__name__}.{modinfo.name}")
        except Exception as exc:  # noqa: BLE001
            log.warning("experiment module '%s' failed to import: %s", modinfo.name, exc)
            continue
        _register_from_module(module)


_discover()


def get(slug: str) -> Optional[Type[ExperimentBase]]:
    """Return the plugin class for `slug`, or None if unknown."""
    return PLUGINS.get(slug)


def slugs() -> List[str]:
    """Sorted list of all registered experiment slugs."""
    return sorted(PLUGINS)


def manifest_all() -> List[dict]:
    """Dependency-light manifest for every registered experiment (for the API)."""
    return [PLUGINS[s]().manifest() for s in slugs()]
