"""Read an independently verified native source tile in the installed support line.

REUSE CHECK: searched code_inventory.csv, l3_source_support_v1-v3, the full
native rollout/group controls and cearoi_world_stitch_lib_v1.read_tile. The
stitch reader handles its own _meta format and does not verify this rollout's
root/group/tile identities or native bbox. Extend installed support v3 with a
bounded read; keep the pilot exporter and all retained tiles unchanged. See
ChatGPT/world_model/CODE_INTEGRATION_RECORD_2026-10-19.md.
"""
from hashlib import sha256
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "l3_source_support_v3.py"
TARGET = SCRIPTS / "l3_source_support_v4.py"
EXPECTED = "9a42a113211b85e7947c41020f5eb2b42acbc11acb8cfdaeadccb5c99797ad3c"

APPEND = r'''

class VerifiedNativeSource:
    """Read selected fields from a hash-bound, independently checked tile set.

    The caller supplies the project root and expected rollout digest. Only one
    compressed tile's requested fields are materialized at a time. This does
    not adopt or publish a terrain generation.
    """
    def __init__(self, project_root, rollout_path, rollout_sha256):
        self.root = Path(project_root).resolve()
        self.rollout_path = Path(rollout_path).resolve()
        if not self.rollout_path.is_relative_to(self.root):
            raise ValueError("Native source rollout outside project")
        if _identity(self.rollout_path) != rollout_sha256:
            raise ValueError("Native source rollout identity mismatch")
        self.rollout = json.loads(self.rollout_path.read_text(encoding="utf-8"))
        if self.rollout.get("passed") is not True or self.rollout.get("full_native_source_tiles_complete") is not True:
            raise ValueError("Native source rollout not verified complete")
        self.groups = self.rollout["groups"]
        if (len(self.groups) == 0 or
                [g["group_number"] for g in self.groups] != list(range(1, len(self.groups) + 1))):
            raise ValueError("Native source group numbering")
        self._group_cache = {}

    def _checked(self, ref):
        path = (self.root / ref["path"]).resolve()
        if not path.is_relative_to(self.root) or not path.is_file():
            raise ValueError("Native source input outside project or missing")
        if path.stat().st_size != ref["bytes"] or _identity(path) != ref["sha256"]:
            raise ValueError("Native source input identity mismatch")
        return path

    def read(self, group_number, tile_id, required_fields):
        """Return selected arrays and the native bounding box, refusing drift."""
        if not isinstance(group_number, int) or group_number < 1 or group_number > len(self.groups):
            raise ValueError("Native source group number")
        if not required_fields or len(set(required_fields)) != len(required_fields) or "native_bbox" in required_fields:
            raise ValueError("Explicit unique native source field selection required")
        if group_number not in self._group_cache:
            row = self.groups[group_number - 1]
            verifier = json.loads(self._checked(row["verifier_control"]).read_text(encoding="utf-8"))
            group = json.loads(self._checked(row["producer_control"]).read_text(encoding="utf-8"))
            if (verifier.get("passed") is not True or group.get("passed") is not True
                    or verifier["group_number"] != group_number
                    or group["group_number"] != group_number
                    or verifier["inputs"]["group_control"]["sha256"] != row["producer_control"]["sha256"]):
                raise ValueError("Native source group verification mismatch")
            tiles = {item["tile_id"]: item for item in group["tiles"]}
            if len(tiles) != len(group["tiles"]):
                raise ValueError("Duplicate native source tile ID")
            self._group_cache[group_number] = tiles
        try:
            row = self._group_cache[group_number][tile_id]
        except KeyError as exc:
            raise ValueError("Native source tile not in verified group") from exc
        box = tuple(map(int, row["bbox"]))
        if box[0] < 0 or box[2] < 0 or box[1] <= box[0] or box[3] <= box[2]:
            raise ValueError("Invalid native source tile bounds")
        shape = (box[1] - box[0], box[3] - box[2])
        if row["cells"] != shape[0] * shape[1]:
            raise ValueError("Native source tile area mismatch")
        path = self._checked(row["payload"])
        with np.load(path, allow_pickle=False) as archive:
            if len(archive.files) != row["field_count"] + 1 or not set(required_fields).issubset(archive.files):
                raise ValueError("Native source tile field inventory mismatch")
            if tuple(map(int, archive["native_bbox"])) != box:
                raise ValueError("Native source tile registration mismatch")
            fields = {name: archive[name] for name in required_fields}
        if any(value.shape != shape or value.dtype == object for value in fields.values()):
            raise ValueError("Native source tile field shape or dtype mismatch")
        return fields, box
'''


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: support v3 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n") + APPEND
    if TARGET.exists() and TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: support v4 exists with different content")
    TARGET.write_text(body, encoding="utf-8", newline="\n")
    print("support v4 sha256", sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
